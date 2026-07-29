# Modbus and building-gateway analysis

## Evidence boundary

Three sources expose Samsung variables through gateways. None publishes the Samsung
packet/message ID behind a register, so the tables below do **not** equate a Modbus
register with NonNASA Cmd20.

## Cyclogic five-IDU map

The map repeats a 20-register block for IDU0-IDU4. For unit index `n` (0-4), add
`20n` to each IDU0 register. Read evidence is in `Hold_register.pdf`, PDF pp. 1-2;
write evidence is in `Preset_register.pdf`, PDF pp. 1-2.

| Register / formula | Meaning | R/W | Likely Samsung internal variable | Possible relation to Cmd20 | Confidence |
|---|---|---|---|---|---|
| `40001 + 20n` | On/off | R/W | IDU operating state | Cmd20 byte 8 contains current power state | High as functional analogue; no register-to-packet proof |
| `40002 + 20n` | Operation mode | R; combined with on/off on write | IDU mode | Cmd20 byte 8 bits 5:0 | High as functional analogue |
| `40005 + 20n` | Set temperature, value/10 | R/W | User target/setpoint | Cmd20 byte 4 reports target | High as functional analogue |
| `40006 + 20n` | Room temperature, value/10 | **R only** | IDU-exposed room/control-reference temperature, provenance unstated | Cmd20 byte 5 is the only current room-temperature candidate | Medium; same function, identity unproved |
| `40009 + 20n` | Fan speed | R/W | IDU fan command/state | Cmd20 byte 7 bits 2:0 | High as functional analogue |
| `40010 + 20n` | Louver swing | R/W | IDU vane command/state | Cmd20 byte 7 bits 7:3 | High as functional analogue |
| `40011 + 20n` | Supply-air (discharge) temperature, duct only | R/W in the two maps | Duct discharge/control temperature | No Cmd20 field is documented as supply air; pipe temperatures are different physical quantities | Low for Cmd20 |
| `40012 + 20n` | Discharge-temperature-control enable | R/W | Duct control-mode flag | No plausible current Cmd20 field | Low |
| `40013 + 20n` | Cooling supply-air set temperature | R/W | Duct discharge setpoint | No current Cmd20 candidate | Low |
| `40014 + 20n` | Heating supply-air set temperature | R/W | Duct discharge setpoint | No current Cmd20 candidate | Low |

The most important negative result is that ordinary **room temperature is read-only**,
while duct supply-air temperature/control is writable. The map does not expose
sensor-source or controller-selection registers.

## INMBSSAM001R100 single-IDU NASA map

This gateway directly documents four different temperature concepts
(`user-manual-inmbssam001r100.pdf`, PDF pp. 8-12):

| Protocol / PLC address | Meaning | R/W | Likely Samsung internal variable | Possible relation to Cmd20 | Confidence |
|---|---|---|---|---|---|
| 4 / 5 | Temperature setpoint | R/W | Requested target | Cmd20 byte 4 functional analogue | High |
| 5 / 6 | Temperature reference | R | Temperature currently used by the IDU control loop: return-path sensor, Samsung remote-controller sensor, or gateway-provided value depending on configuration | Cmd20 byte 5 could be the NonNASA equivalent, but no cross-protocol proof exists | High for NASA semantics; low-medium for Cmd20 |
| 22 / 23 | Ambient temperature from external Modbus sensor | **R/W** | Remote-controller-bus temperature contribution; `-32768` disables it | No direct NonNASA mapping. B0 byte 5 is only a capture-derived candidate and must not be written experimentally without proof | High for NASA gateway behavior; low for Cmd20/B0 |
| 23 / 24 | Real temperature setpoint | R | Effective setpoint used/displayed after external-reference behavior | No known Cmd20 candidate distinct from target | High for NASA semantics; low for NonNASA |

The manual says a valid external value is sent onto the Samsung Remote Controller
(RC) bus and only affects control when the IDU is configured to use remote-controller
ambient temperature (PDF p. 11). When disabled, the IDU uses its return sensor or a
connected remote controller (PDF p. 11). This **refines** the project model: external
temperature is a controller-domain input gated by IDU source selection, not an
unconditional F1/F2 room-temperature write.

## IN770 multi-unit NASA mappings

The IN770 continuously polls the AC network and caches every tracked signal; a lack
of response becomes a per-signal communication error
(`User-Manual-IN770SAMxxxO000_1.03.pdf`, PDF p. 7). Its Modbus IDU block includes
mode, fan, swing, setpoint, read-only ambient temperature, writable discharge
setpoints, current discharge temperature, error and communication status (PDF
pp. 28-29). Its KNX application additionally exposes a writable
`Control_OXXUXX_KNX ambient Temperature` while status ambient temperature remains a
separate object (PDF pp. 32-33). BACnet exposes room temperature as an analog input
(PDF p. 41).

| Modbus offset from `IU address × 100` | Meaning | R/W | Internal interpretation | Cmd20 relevance |
|---:|---|---|---|---|
| `+0` | On/off | R/W | IDU state | Functional match |
| `+1` | Mode | R/W | IDU state/command | Functional match |
| `+2` | Fan | R/W | IDU state/command | Functional match |
| `+3` | Swing | R/W | IDU state/command | Functional match |
| `+4` | Temperature setpoint | R/W | Target | Cmd20 byte 4 candidate |
| `+5` | Ambient temperature | R | IDU-exposed ambient/reference | Cmd20 byte 5 candidate |
| `+6..+9` | Cooling/heating discharge setpoints, IU/AHU variants | R/W | Discharge-control targets | No known Cmd20 candidate |
| `+10` | Current discharge temperature | R | Supply-air measurement | Must not be conflated with Cmd20 EVA-in/out |
| `+11` | Unit error code | R | Diagnostic state | Cmd20 has no known error field |
| `+16` | Existence/readiness/data-updated/type status | R | Gateway inventory/poll state | Possible architecture clue, not a command map |

## Does the corpus imply multiple internal temperatures?

Yes. It independently distinguishes at least:

1. target/set temperature;
2. IDU ambient/room/control-reference temperature;
3. a remotely supplied ambient sample;
4. effective/real setpoint in the single-IDU gateway;
5. duct supply/discharge current temperature and mode-specific setpoints;
6. EVA-in and EVA-out pipe temperatures;
7. outdoor ambient, condenser, discharge, and sump/top temperatures.

This is a **CONFIRMS** result for Cmd20’s separate target, room, EVA-in and EVA-out
fields, but a **CONTRADICTS** result for any model treating every
“discharge temperature” label as the same sensor. Duct supply-air discharge and
compressor discharge are physically and semantically different.
