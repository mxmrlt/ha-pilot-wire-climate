"""Preset translations for thermostats configured only through YAML."""

from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.icon import async_get_icons
from homeassistant.helpers.translation import async_get_translations
from homeassistant.setup import async_setup_component

from custom_components.pilot_wire_climate.const import DOMAIN


async def test_yaml_preset_translations_in_frontend_bundle(hass):
    """The frontend requests entity translations without an integration filter."""
    hass.states.async_set(
        "select.heater", "eco", {"options": ["comfort", "eco", "frost_protection", "off"]}
    )
    thermostat = {
        "platform": DOMAIN,
        "name": "Radiateur",
        "unique_id": "heater_yaml",
        "presets": "select.heater",
    }
    assert await async_setup_component(hass, "climate", {"climate": [thermostat]})
    await hass.async_block_till_done()

    entry = er.async_get(hass).async_get("climate.radiateur")
    assert entry is not None
    assert entry.platform == DOMAIN
    assert entry.translation_key == "pilot_wire"
    assert entry.config_entry_id is None
    assert not entry.has_entity_name
    assert hass.states.get(entry.entity_id).attributes["preset_modes"] == [
        "comfort", "eco", "away", "none"
    ]

    prefix = (
        f"component.{entry.platform}.entity.climate.{entry.translation_key}"
        ".state_attributes.preset_mode.state."
    )
    resources = await async_get_translations(hass, "fr", "entity")
    presets = {
        key.removeprefix(prefix): value
        for key, value in resources.items()
        if key.startswith(prefix)
    }
    assert presets == {
        "comfort": "Confort",
        "eco": "Éco",
        "away": "Hors gel",
        "none": "Arrêt",
        "comfort_1": "Confort −1 °C",
        "comfort_2": "Confort −2 °C",
    }


async def test_preset_icons(hass):
    """Expose pilot wire symbols for the climate preset picker."""
    icons = await async_get_icons(hass, "entity", [DOMAIN])
    attributes = icons[DOMAIN]["climate"]["pilot_wire"]["state_attributes"]
    assert attributes["preset_mode"]["state"] == {
        "comfort": "mdi:white-balance-sunny",
        "comfort_1": "mdi:brightness-6",
        "comfort_2": "mdi:weather-sunny",
        "eco": "mdi:moon-waning-crescent",
        "away": "mdi:snowflake",
        "none": "mdi:power",
    }
