"""Indicative targets and selector feedback for pilot wire heaters."""
from unittest.mock import patch

import pytest
import voluptuous as vol
from homeassistant.components.climate import ClimateEntityFeature
from homeassistant.config_entries import SOURCE_USER

from custom_components.pilot_wire_climate.climate import PLATFORM_SCHEMA_COMMON
from custom_components.pilot_wire_climate.config_flow import CONFIG_SCHEMA, OPTIONS_SCHEMA
from custom_components.pilot_wire_climate.const import DOMAIN
from .test_device_link import climate_entry
from .test_robustness import CLIMATE, SELECT, SIX_ORDERS, call, setup_climate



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


@pytest.mark.parametrize("key", [
    "comfort_temp", "eco_temp", "frost_temp", "power_threshold"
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
        flow["flow_id"], {"presets": SELECT, "comfort_temp": 21}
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
