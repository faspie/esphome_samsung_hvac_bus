# Samsung communication and control architecture

## Reconstructed system

```mermaid
flowchart LR
  ODU["Outdoor MCU"] <-->|"COM1 / F1-F2\nNASA or NonNASA family-dependent"| IDU["Indoor MCU"]
  ROOM["ROOM TH / return-air thermistor"] --> IDU
  PIPE["EVA / pipe sensors"] --> IDU
  RC["WH00 / WE13\ncontroller sensor"] <-->|"COM2 / F3-F4"| IDU
  EXT["MRW-TAU analog sensor"] -->|"supported ROOM TH adapter path"| IDU
  MOD["NASA Modbus gateway\nexternal temperature register"] -->|"Remote Controller bus"| IDU
  CENTRAL["MIM-H03 / central client"] <-->|"F1-F2"| IDU
  WIFI["Wi-Fi / IP gateway"] <-->|"F1-F2 or product option interface"| IDU
  BMS["Modbus / KNX / BACnet"] <-->|"poll/cache/write"| MOD
```

Solid arrows show documented relationships; the exact physical attachment of each
gateway depends on its model manual.

## Components and ownership

| Component | Evidence-backed role | Evidence |
|---|---|---|
| Indoor MCU | Owns the local room and heat-exchanger inputs, executes source-selection-compatible control, reports errors and accepts local controller commands | WH00 installation manual PDF pp. 7, 11-14; E121/E145/E147 guides PDF p. 1 |
| Outdoor MCU | Owns compressor/inverter and outdoor/condenser/discharge sensors; communicates with IDUs | FJM service manual PDF pp. 38-44, 89-104; IN770 error list PDF pp. 46-48 |
| F1/F2 / COM1 | Indoor-outdoor system bus and attachment point for the H03 central client | WH00 manual PDF pp. 11-14; WE13 manual PDF pp. 8-10; H03 manual PDF pp. 6-9 |
| F3/F4 / COM2 | Local wired-controller domain, separate from V1/V2 power, supporting individual/group and main/sub controllers | WH00 manual PDF pp. 4-14; WE13 manual PDF pp. 6, 8-10 |
| WH00 | Measures local room temperature, can select IDU or controller sensor or their average for IDU control, and exposes service information | WH00 manual PDF pp. 7, 14-29 |
| WE13 | Main/sub wired controller with COM2 topology, IDU status/temperature monitoring and correction/service settings | WE13 installation manual PDF pp. 8-10, 17-19 |
| MIM-H03 | Official central F1/F2 client; discovers/rescans up to 16 IDUs and requires central-control permission | H03 manual PDF pp. 6-9 |
| MIM modules | Option/gateway layer; compatibility and permitted functions are model/firmware gated | Samsung Control System Guide PDF pp. 82-119; MIM-A60UN bulletin PDF pp. 1-2 |
| Wi-Fi module/gateway | Translates system state to IP/app functions; it does not prove that Wi-Fi commands equal raw bus packets | H03 manual PDF pp. 10-14; Control System Guide PDF pp. 184-213 |
| Modbus/KNX/BACnet gateway | Scans or polls Samsung devices, caches objects/registers, translates writes, and reports communication failures | IN770 manual PDF pp. 6-7, 24-43 |
| MRW-TAU | Optional analog remote room sensor on supported IDUs, with adapter/switch/software constraints | MRW-TAU manual PDF pp. 1-2 |

## NASA versus NonNASA

The corpus names NASA explicitly for the two Intesis gateway families and in the
Samsung control guide. It does not provide NASA frame IDs. The project capture corpus
defines NonNASA as fixed 14-byte F1/F2 frames at 9600 8E1. Therefore:

- **CONFIRMS:** both protocol generations serve broadly similar HVAC objects:
  state, mode, fan, vane, target, ambient and errors.
- **REFINES:** identical function names do not establish identical packet encoding.
  NASA gateways expose object/register abstractions; NonNASA commands remain
  capture-defined.
- **CONTRADICTS:** “NASA” on an option connector or product diagram cannot by itself
  classify every attached bus. Samsung independently labels F1/F2 COM1 and F3/F4
  COM2 in both WH00 and WE13 manuals (WH00 PDF pp. 11-14; WE13 PDF pp. 8-10).

## Independent convergence

1. **Two WH00 editions and WE13** all draw F1/F2 as COM1 and F3/F4 as COM2
   (WH00 2020 PDF pp. 11-14; WH00 2009 PDF pp. 10-13; WE13 PDF pp. 8-10).
2. **WH00 and the single-IDU Intesis gateway** independently say the IDU can use a
   remote-controller temperature as its control reference, but only after source
   selection/configuration (WH00 PDF p. 7; INMBSSAM001R100 PDF p. 11).
3. **Cyclogic and IN770** independently expose setpoint, ambient, mode, fan and
   swing as separate gateway variables (Cyclogic Hold/Preset PDF pp. 1-2; IN770 PDF
   pp. 28-29).
4. **At least six service-manual families** independently distinguish ROOM TH,
   indoor heat-exchanger/EVA, outdoor ambient, condenser and compressor-discharge
   sensors (e.g. Smart Whisper PDF pp. 78-91; Cebu PDF pp. 58-63; FJM PDF
   pp. 89-104).

## Timing, polling, addressing, and error behavior

- IN770 scans for devices and continuously polls the AC network, caching signal
  state; missing responses become communication errors (PDF pp. 6-7).
- H03 automatically searches on startup and can manually rescan after topology
  changes; the exact F1/F2 discovery frames and cadence are not stated (PDF
  pp. 6-9).
- WH00 can group up to 16 IDUs and distinguishes main COM1 and COM2/RMC addressing;
  service display chooses a main IDU and reports address/error priority (PDF
  pp. 8-14).
- These facts **confirm inventory and ownership concepts**, but do not map project
  registration `D1`, grant `C6`, broadcast `AD`, or address `D0` to a named Samsung
  mechanism.
