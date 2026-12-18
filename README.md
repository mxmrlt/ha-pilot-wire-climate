# README - Pilot Wire Integration for Home Assistant

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://github.com/mxmrlt/ha-pilot-wire-climate/blob/master/README.md)
[![fr](https://img.shields.io/badge/lang-fr-blue.svg)](https://github.com/mxmrlt/ha-pilot-wire-climate/blob/master/README-fr.md)

## Overview
This Home Assistant integration simplifies the setup of pilot wire modules for heating systems, providing seamless conversion of multiple entities (`select` and `power`) into a unified `climate` entity. An optional temperature `sensor` entity can also be added. This integration is ideal for controlling pilot wire heating modules, enabling streamlined control and monitoring of heating states.

### Key Features
- Converts `select` and `power` entities into a single `climate` entity.
- Utilizes the `select` entity to adjust the pilot wire preset modes.
- Uses the `power` entity to detect whether the heating is on or off.
- Configurable power threshold to determine heating state.
- Configurable default power on preset.
- Optional support for temperature and humidity `sensor` entities.

### Compatibility
The integration is compatible with the following devices or any climate manageable with a select entity :
- **Equation**: SIN-4-FP-21_EQU
- **Legrand**: 064882
- **NodOn**: SIN-4-FP-20, SIN-4-FP-21

## Installation

> [!IMPORTANT]
> Requires Home Assistant 2026.8.0 or later.

### Custom repository

This fork of [faizpuru/ha-pilot-wire-climate](https://github.com/faizpuru/ha-pilot-wire-climate) shares the `pilot_wire_climate` domain with the original. If the original is installed, back up Home Assistant before switching sources. Avoid managing the same folder through both repositories.

1. In **Settings → Marketplace**, choose **Add from link** and connect GitHub if prompted. For HACS before Home Assistant 2026.11, open **Custom repositories** and select **Integration**.
2. Enter `https://github.com/mxmrlt/ha-pilot-wire-climate`.
3. For a new installation, download the stable release of the fork and restart Home Assistant.

### Manual Installation
1. Copy the integration files to your Home Assistant custom components directory.
2. Restart Home Assistant.
3. Add the integration through the Home Assistant UI or by modifying the `configuration.yaml` file.

## Configuration
To set up this integration, you can either add it through the Home Assistant UI or configure it manually. Below is a sample `configuration.yaml` setup.

> [!IMPORTANT]  
> This integration is implemented as a **Helper** in Home Assistant and is not a full-fledged custom integration. 
> 
> To initialize this helper, follow this path in your Home Assistant interface:
> 1. Settings
> 2. Devices and Services
> 3. Helpers
> 4. Create Helper
> 5. Pilot Wire Thermostat
>
> Once configured, the climate entity will appear in the Helpers tab. It will be automatically linked to the device of the select entity you chose during setup.


### Indicative targets and selector feedback

In the setup form or helper options, enter only the temperatures you know. With Comfort set to 20.5 °C, Comfort −1 °C displays 19.5 °C and Comfort −2 °C displays 18.5 °C. Eco and Frost protection are independent. Off and presets without a configured value have no target.

Entering any target enables Home Assistant’s native gauge. Moving it republishes the preset target without saving the requested value or operating the relays. The heater’s thermostat handles all temperature regulation. The attributes `indicative_temperature`, `comfort_temperature`, `eco_temperature` and `frost_temperature` report the active target and the three settings in °C, respectively.

For two Matter relays switching in sequence, try a debounce of 0.5 s. Each `select` or `input_select` change restarts the delay before the integration reads the selector again. Commands and unavailability reports remain immediate. External changes, including those from Apple Home, appear once the state settles. Startup only reads the selector.

## YAML configuration

If you prefer to use `yaml`, you can, but it's not recommended as more and more integrations are moved to the UI. All the options are available in the UI.

| Key                | Type    | Required | Description                                                                                                               |
| :----------------- | :------ | :------- | :------------------------------------------------------------------------------------------------------------------------ |
| `platform`         | string  | yes      | pilot_wire_climate                                                                                                        |
| `presets`          | string  | yes      | Select entity id to adjust the pilot wire preset modes                                                                    |
| `power`            | string  | no       | Power sensor to detect whether the heating is on or off                                                                   |
| `temperature`      | string  | no       | Temperature sensor id (for display)                                                                                       |
| `humidity`         | string  | no       | Humidity sensor id (for display)                                                                                          |
| `comfort_temp` | number | no | Indicative Comfort target (°C) |
| `eco_temp` | number | no | Indicative Eco target (°C) |
| `frost_temp` | number | no | Indicative Frost protection target (°C) |
| `state_debounce` | number | no | State debounce in seconds (≥ 0, disabled by default with 0) |
| `additional_modes` | boolean | no       | 6-order support (add Comfort -1 and Comfort -2 preset)                                                                    |
| `power_threshold`  | integer | no       | Power threshold (in watts) above which the heater is considered to be heating                                             |
| `default_preset`   | string  | no       | Default 'power on' preset  from "frost_protection", "eco", "comfort-2", "comfort-1" "comfort"                                                                        |
| `name`             | string  | no       | Name to use in the frontend                                                                                               |
| `unique_id`        | string  | no       | An ID that uniquely identifies this climate. If two climates have the same unique ID, Home Assistant will raise an error  |


The unique id is recommended to allow icon, entity_id or name changes from the UI.

```yaml
climate:
  - platform: pilot_wire_climate
    name: Living Room Heater
    unique_id: living_room_heater_climate
    presets: select.heater_preset
    power: sensor.heater_power
    power_threshold: 10
    temperature: sensor.living_room_temperature
    humidity: sensor.living_room_humidity
    default_preset: eco
    additional_modes: true
    comfort_temp: 20.5
    eco_temp: 17
    frost_temp: 7
    state_debounce: 0.5
```

## 🤝 Contributing

Contributions are welcome! Feel free to:
- 🐛 Report bugs
- 💡 Suggest improvements
- 🔀 Submit pull requests

## 📄 License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---
If you find this integration helpful, please consider giving it a ⭐️ on GitHub!
