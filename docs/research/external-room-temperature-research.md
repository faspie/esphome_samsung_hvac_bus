# External room temperature research

## Test system

- Indoor unit: Samsung AR09MXPDAWKNEU
- Outdoor unit: Samsung AR09MXPDAWKXEU
- Protocol: NonNASA
- Indoor address: 0x00
- Outdoor address: 0xC8
- Adapter: M5Stack Atom Lite with Atomic RS485 Base
- UART: 9600 baud, 8E1
- Bus: F1/F2
- ESPHome communication and climate control are working

## User goal

Use an external Home Assistant temperature sensor as the actual room-temperature
reference used by the Samsung controller.

Samsung must continue controlling its own:

- inverter compressor
- indoor and outdoor fans
- defrosting
- protection logic
- capacity modulation

This must not be implemented as a Home Assistant thermostat or by continuously
manipulating the target temperature.

## Research findings

### Confirmed Samsung functionality

Samsung HVAC systems can use:

- the indoor-unit return-air sensor,
- a wired-controller sensor,
- an external room sensor.

Intesis INMBSSAM001R100 exposes a writable external-temperature-reference register.
The value is sent to the Samsung Remote Controller bus. The indoor unit must first be
configured to use the Remote Controller temperature as its control-loop reference.

### Important limitation

The documented Intesis function operates on the Samsung Remote Controller bus.
It is not yet proven that the same function can be written directly through the F1/F2
bus used by this ESPHome project.

No confirmed documentation has yet been found for external-temperature injection on
the NonNASA F1/F2 bus of AR09MXPDAWKNEU.

### Upstream status

GitHub Discussion #261 tracks external/remote room-temperature control.
The maintainer requested bus captures when changing the Samsung controller option
"Temperature sensor selection".

The feature should therefore be coordinated with the existing upstream discussion,
not developed as an isolated private fork.

## Required research

1. Determine whether AR09MXPDAWKNEU supports a wired controller or remote sensor.
2. Determine whether its installation options contain temperature-sensor selection.
3. Distinguish the F1/F2 bus from the Samsung Remote Controller bus.
4. Search NonNASA protocol code, history, forks, issues, discussions and pull requests.
5. Identify unknown packets related to:
   - room temperature
   - controller temperature
   - temperature-source selection
   - external sensor validity
6. Determine whether an external value must be:
   - written once,
   - written periodically,
   - accompanied by a validity or source-selection flag.
7. Do not implement code until protocol support is demonstrated.

## Desired upstream architecture

The implementation must be generic and not HomeMatic-specific.

Potential ESPHome API:

- accept any ESPHome sensor as external temperature source,
- validate plausible temperature range,
- send at a limited interval,
- detect stale or unavailable source values,
- fall back safely to the internal Samsung sensor,
- remain disabled by default,
- support only confirmed protocols and device classes,
- include protocol tests and documentation.

## Existing exposed entities to examine

Indoor:

- climate
- room_temperature
- target_temperature
- power
- mode
- indoor_eva_in_temperature
- indoor_eva_out_temperature
- swing capabilities
- presets

Outdoor:

- outdoor_temperature
- error_code
- outdoor_operation_odu_mode
- outdoor_operation_heatcool
- outdoor_instantaneous_power
- outdoor_cumulative_energy
- outdoor_current
- outdoor_voltage

Custom sensors can expose additional decoded messages, but currently do not provide a
generic safe write interface.
