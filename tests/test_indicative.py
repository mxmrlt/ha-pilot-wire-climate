"""Indicative targets and selector feedback for pilot wire heaters."""
from datetime import timedelta
from unittest.mock import patch

import pytest
import voluptuous as vol
from homeassistant.components.climate import ClimateEntityFeature
from homeassistant.config_entries import SOURCE_USER
from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.helpers.event import async_call_later, async_track_state_change_event
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import async_fire_time_changed_exact

from custom_components.pilot_wire_climate.climate import PLATFORM_SCHEMA_COMMON
from custom_components.pilot_wire_climate.config_flow import CONFIG_SCHEMA, OPTIONS_SCHEMA
from custom_components.pilot_wire_climate.const import DOMAIN
from .test_device_link import climate_entry, helper_entry, setup
from .test_robustness import CLIMATE, SELECT, SIX_ORDERS, call, setup_climate

TIMER = "custom_components.pilot_wire_climate.climate.async_call_later"


async def test_external_presets_and_gauge(hass, caplog):
    """External changes determine the displayed target, even after a gauge edit."""
    hass.states.async_set(SELECT, "comfort", {"options": SIX_ORDERS})
    with patch("custom_components.pilot_wire_climate.climate.PilotWireClimate._async_set_mode_value") as send:
        commands = await setup_climate(hass, comfort_temp=20.5, eco_temp=17, frost_temp=7)
        send.assert_not_called()

    attrs = hass.states.get(CLIMATE).attributes
    assert attrs["supported_features"] & ClimateEntityFeature.TARGET_TEMPERATURE
    assert attrs["comfort_temperature"] == 20.5
    assert attrs["eco_temperature"] == 17
    assert attrs["frost_temperature"] == 7
    assert attrs["temperature"] == 20.5

    for option, preset, target in [
        ("comfort_-1", "comfort_1", 19.5),
        ("comfort_-2", "comfort_2", 18.5),
        ("eco", "eco", 17),
        ("frost_protection", "away", 7),
        ("off", "none", None),
        ("comfort", "comfort", 20.5),
    ]:
        hass.states.async_set(SELECT, option, {"options": SIX_ORDERS})
        await hass.async_block_till_done()
        attrs = hass.states.get(CLIMATE).attributes
        assert attrs["preset_mode"] == preset
        assert attrs["indicative_temperature"] == target
        assert attrs.get("temperature") == target
        await call(hass, "set_temperature", temperature=22)
        assert hass.states.get(CLIMATE).attributes == attrs
    assert not commands
    assert not [record for record in caplog.records if record.levelname == "ERROR"]


async def test_no_targets_by_default(hass):
    hass.states.async_set(SELECT, "comfort")
    await setup_climate(hass)
    attrs = hass.states.get(CLIMATE).attributes
    assert not attrs["supported_features"] & ClimateEntityFeature.TARGET_TEMPERATURE
    assert "temperature" not in attrs
    assert attrs["indicative_temperature"] is None


async def test_partial_targets(hass):
    hass.states.async_set(SELECT, "comfort_-2")
    await setup_climate(hass, eco_temp=16)
    assert hass.states.get(CLIMATE).attributes.get("temperature") is None
    hass.states.async_set(SELECT, "eco")
    await hass.async_block_till_done()
    assert hass.states.get(CLIMATE).attributes["temperature"] == 16


async def test_debounce_and_immediate_commands(hass):
    hass.states.async_set(SELECT, "comfort", {"options": SIX_ORDERS})
    commands = await setup_climate(hass, state_debounce=0.5, comfort_temp=20, eco_temp=16)
    with patch(TIMER, side_effect=async_call_later) as schedule:
        hass.states.async_set(SELECT, "off", {"options": SIX_ORDERS})
        await hass.async_block_till_done()
        assert schedule.call_args.args[1] == 0.5
        assert hass.states.get(CLIMATE).state == "heat"
        await call(hass, "set_preset_mode", preset_mode="eco")
        assert commands[-1].data["option"] == "eco"
        hass.states.async_set(SELECT, "eco", {"options": SIX_ORDERS})
        await hass.async_block_till_done()
        assert schedule.call_count == 2
        assert hass.states.get(CLIMATE).attributes["temperature"] == 20
        async_fire_time_changed_exact(hass, dt_util.utcnow() + timedelta(seconds=0.6))
        await hass.async_block_till_done()
        assert hass.states.get(CLIMATE).attributes["temperature"] == 16
        assert len(commands) == 1


@pytest.mark.parametrize("missing", [STATE_UNAVAILABLE, STATE_UNKNOWN, None])
async def test_unavailable_cancels_pending_update(hass, missing):
    hass.states.async_set(SELECT, "comfort")
    await setup_climate(hass, state_debounce=0.5)
    with patch(TIMER) as schedule:
        hass.states.async_set(SELECT, "off")
        await hass.async_block_till_done()
        if missing is None:
            hass.states.async_remove(SELECT)
        else:
            hass.states.async_set(SELECT, missing)
        await hass.async_block_till_done()
        schedule.return_value.assert_called_once_with()
        assert hass.states.get(CLIMATE).state == STATE_UNAVAILABLE


async def test_entry_unload_and_timer_reset(hass):
    hass.states.async_set(SELECT, "comfort")
    entry = helper_entry(hass, SELECT, state_debounce=0.5, comfort_temp=21)
    await setup(hass, entry)
    with patch(TIMER) as schedule:
        for option in ("eco", "off"):
            hass.states.async_set(SELECT, option)
            await hass.async_block_till_done()
        schedule.return_value.assert_called_once_with()
        assert await hass.config_entries.async_unload(entry.entry_id)
        assert schedule.return_value.call_count == 2


@pytest.mark.parametrize("key", [
    "comfort_temp", "eco_temp", "frost_temp", "state_debounce", "power_threshold"
])
def test_numeric_validation(key):
    for schema, required in [
        (PLATFORM_SCHEMA_COMMON, {"presets": SELECT}),
        (vol.Schema(CONFIG_SCHEMA), {"presets": SELECT}),
        (vol.Schema(OPTIONS_SCHEMA), {}),
    ]:
        assert schema({**required, key: "0.5"})[key] == 0.5
        invalid = [True, float("inf"), "-inf", "NaN", "invalid"]
        if key in ("power_threshold", "state_debounce"):
            invalid.append(-0.1)
        for value in invalid:
            with pytest.raises(vol.Invalid):
                schema({**required, key: value})


async def test_ui_create_and_clear_targets(hass):
    """Existing helpers can return to preset-only operation through options."""
    hass.states.async_set(SELECT, "comfort", {"options": SIX_ORDERS})
    flow = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(
        flow["flow_id"], {"presets": SELECT, "comfort_temp": 21, "state_debounce": 0.5}
    )
    entry = result["result"]
    await hass.async_block_till_done()
    entity_id = climate_entry(hass, entry).entity_id
    assert hass.states.get(entity_id).attributes["temperature"] == 21
    options = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(options["flow_id"], {})
    await hass.async_block_till_done()
    assert entry.options["presets"] == SELECT
    assert "comfort_temp" not in entry.options
    assert "temperature" not in hass.states.get(entity_id).attributes


async def test_debounce_reads_live_selector(hass):
    """The expiry callback must not replay the event that armed it."""
    hass.states.async_set(SELECT, "comfort")
    await setup_climate(hass, state_debounce=0.5, eco_temp=16)
    with patch(TIMER) as schedule:
        hass.states.async_set(SELECT, "off")
        await hass.async_block_till_done()
        expire = schedule.call_args.args[2]
        # The state is already current before its queued event is dispatched.
        hass.states.async_set(SELECT, "eco")
        expire(dt_util.utcnow())
        assert hass.states.get(CLIMATE).attributes["temperature"] == 16
        await hass.async_block_till_done()


async def test_gauge_restores_target_after_service_returns(hass):
    """Send one real state to the frontend after rapid optimistic edits."""
    hass.states.async_set(SELECT, "eco", {"options": SIX_ORDERS})
    commands = await setup_climate(hass, eco_temp=17)
    original = hass.states.get(CLIMATE)
    events = []
    unsubscribe = async_track_state_change_event(hass, [CLIMATE], events.append)
    try:
        for value in (14, 13.5):
            await call(hass, "set_temperature", temperature=value)
        await hass.async_block_till_done()
        assert not events

        async_fire_time_changed_exact(hass, dt_util.utcnow() + timedelta(seconds=1))
        await hass.async_block_till_done()
        assert len(events) == 1
        restored = events[0].data["new_state"]
        assert restored.state == original.state
        assert restored.attributes == original.attributes
        assert restored.attributes["temperature"] == 17
        assert restored.attributes["preset_mode"] == "eco"

        # A selector attribute update with no climate change stays deduplicated.
        hass.states.async_set(SELECT, "eco", {"options": SIX_ORDERS, "extra": 1})
        await hass.async_block_till_done()
        assert len(events) == 1
        assert not commands
    finally:
        unsubscribe()


async def test_gauge_and_selector_timers_are_independent(hass):
    hass.states.async_set(SELECT, "eco", {"options": SIX_ORDERS})
    commands = await setup_climate(hass, eco_temp=17, comfort_temp=20, state_debounce=0.5)
    hass.states.async_set(SELECT, "comfort", {"options": SIX_ORDERS})
    await hass.async_block_till_done()
    await call(hass, "set_temperature", temperature=13.5)
    async_fire_time_changed_exact(hass, dt_util.utcnow() + timedelta(seconds=0.35))
    await hass.async_block_till_done()
    assert hass.states.get(CLIMATE).attributes["temperature"] == 17
    async_fire_time_changed_exact(hass, dt_util.utcnow() + timedelta(seconds=1))
    await hass.async_block_till_done()
    assert hass.states.get(CLIMATE).attributes["temperature"] == 20
    assert not commands


async def test_gauge_timer_cancelled_on_unload(hass):
    hass.states.async_set(SELECT, "eco", {"options": SIX_ORDERS})
    entry = helper_entry(hass, SELECT, eco_temp=17)
    await setup(hass, entry)
    entity_id = climate_entry(hass, entry).entity_id
    with patch(TIMER) as schedule:
        await hass.services.async_call(
            "climate", "set_temperature",
            {"entity_id": entity_id, "temperature": 13.5}, blocking=True,
        )
        assert await hass.config_entries.async_unload(entry.entry_id)
        schedule.return_value.assert_called_once_with()
