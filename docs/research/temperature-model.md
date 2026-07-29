# Reconstructed Samsung temperature model

## Verdict

Samsung does not have one undifferentiated “temperature.” The corpus supports a
layered model containing physical sensors, a selected control reference, user
setpoints, optional externally supplied samples, and diagnostic-only refrigeration
temperatures. The key unresolved point is whether NonNASA Cmd20 byte 5 reports the
physical ROOM TH value or the selected effective control reference.

## Temperature classes

| Temperature | Physical origin / owner | Optional? | Externally exposed? | Writable? | Control or diagnostic role | Evidence |
|---|---|---:|---|---:|---|---|
| ROOM TH / return-path / indoor ambient | IDU room thermistor | No for ordinary IDU control | Yes, read-only in Cyclogic/IN770 | Not in those ordinary maps | Candidate default control reference | E121 guide PDF p. 1; Cyclogic Hold PDF pp. 1-2; IN770 PDF pp. 28-29 |
| Wired-controller temperature | Sensor inside WH00/WE-family controller | Yes | Visible/adjustable through controller service functions | The physical measurement is not a setpoint; correction is configurable | Can become IDU control reference | WH00 PDF pp. 7, 14, 18; WE13 PDF pp. 17-19 |
| Indoor/controller average | Derived from the two room sensors | Yes | No separate gateway object found | Selection/configuration only | Effective control reference | WH00 PDF p. 7 (also earlier WH00 edition PDF p. 7) |
| External Modbus ambient reference | BMS-side sensor supplied by gateway | Yes | Register 22/23 | **Yes** | Sent to RC bus; used only when IDU selects RC reference | INMBSSAM001R100 PDF pp. 9, 11 |
| MRW-TAU remote room temperature | Passive remote thermistor | Yes/model-gated | Appears to IDU as analog room input, not a distinct object | Not digitally writable | Replaces/reroutes room sensing | MRW-TAU PDF pp. 1-2 |
| Requested temperature setpoint | User/controller/gateway | Logical, not sensor | Yes | Yes | Desired target | Cyclogic maps PDF pp. 1-2; IN770 PDF pp. 28-29 |
| “Real” setpoint | IDU effective target after gateway external-reference behavior | Derived | Yes in single-IDU gateway | No | Effective target/display value | INMBSSAM001R100 PDF pp. 9, 11 |
| Supply-air/discharge temperature | Duct outlet air | Unit-type dependent | Yes on duct gateways | Current value read-only in IN770; Cyclogic map marks its duct value writable | Duct control and monitoring | Cyclogic maps PDF pp. 1-2; IN770 PDF pp. 28-29 |
| EVA/heat-exchanger inlet and outlet | IDU pipe thermistors | Common, count varies | Errors broadly exposed; raw values exposed by project Cmd20 | No writable evidence | Refrigerant/control protection and diagnostics | FJM PDF pp. 89-104; IN770 PDF p. 46 |
| Inlet-2 / outlet-2 | Additional IDU heat-exchanger sensors | Optional/model-specific | Error exposed | No | Diagnostic/control input | E145/E147 guides PDF p. 1 |
| Outdoor ambient | ODU thermistor | No | Gateway errors; project C0 value | No | Outdoor control/protection | FJM PDF pp. 89-104; IN770 PDF p. 47 |
| Condenser/coil | ODU pipe thermistor | No | Mainly diagnostics | No | Refrigerant control/protection | Smart Whisper PDF pp. 87-91; IN770 PDF p. 47 |
| Compressor discharge | ODU discharge-pipe thermistor(s) | No; multiple compressors possible | Mainly diagnostics | No | Compressor protection/control | FJM PDF pp. 89-104; IN770 PDF p. 47 |
| Sump/top/suction/intercooler | ODU-specific sensors | Model-specific | Error/diagnostic exposure | No | Protection/diagnostics | IN770 PDF pp. 47-48 |

## Source-selection state machine

```mermaid
flowchart LR
  RT["IDU ROOM TH"] --> SEL["IDU-supported source selection"]
  CT["Wired-controller sensor\n+ correction"] --> SEL
  ET["Gateway external sample\non RC bus"] --> CT
  AVG["Average enabled"] --> SEL
  SEL --> REF["Effective control reference"]
  SP["Requested setpoint"] --> LOOP["IDU control loop"]
  REF --> LOOP
  LOOP --> REAL["Effective / real setpoint and HVAC action"]
```

WH00 SW5 chooses IDU or controller sensing “for the indoor unit control”; SW6 chooses
their average. Unsupported IDUs ignore these functions (WH00 installation manual,
PDF p. 7). The Intesis gateway independently states that its external value goes to
the RC bus and is effective only when the IDU is configured to use RC ambient
temperature (INMBSSAM001R100, PDF p. 11). Together these documents strongly locate
source selection at, or under authority of, the indoor unit.

## What is actually writable?

- Requested setpoint, mode, fan and swing are ordinary writable controls
  (Cyclogic Preset map PDF pp. 1-2; IN770 PDF pp. 28-29).
- A NASA gateway can write a distinct external ambient reference to the RC bus
  (INMBSSAM001R100 PDF pp. 9, 11).
- IN770 KNX likewise lists separate status ambient and control ambient objects
  (IN770 PDF pp. 32-33).
- Ordinary Cyclogic room temperature and IN770 Modbus ambient temperature are
  read-only (Cyclogic Hold/Preset PDF pp. 1-2; IN770 PDF p. 28).
- No document says NonNASA F1/F2 accepts room temperature directly.

## Where could Cmd20 fit?

Project captures show Cmd20 byte 4 as target, byte 5 as a changing room-temperature
candidate, bytes 6 and 11 as EVA-in/EVA-out candidates. The manuals yield four
models:

| Model for Cmd20 byte 5 | Fit to evidence | Status |
|---|---|---|
| Raw physical ROOM TH | Fits the ordinary gateway label “room/ambient temperature” | Plausible |
| Selected effective control reference | Fits WH00/Intesis controller-source behavior | Plausible and most scientifically valuable |
| Raw wired-controller sample | Possible after a controller is attached, but no manual says F1/F2 republishes it | Weak |
| Average only when SW6 is active | A special case of effective reference | Plausible |

Cmd20 bytes 6/11 align semantically with the independently documented EVA-in and
EVA-out sensors, but no manual supplies byte positions. Bytes 9/10 remain unknown;
the new corpus provides possible physical variables but no evidence strong enough to
assign either byte.

## WH00 / MRW-TAU behavior clues

| Question | Documentary clue | Conclusion |
|---|---|---|
| Does controller measure room temperature? | WH00 has its own temperature sensor and correction/service value (PDF pp. 7, 14, 18) | **Yes** |
| Does IDU measure room temperature? | Dedicated E121/C121 ROOM TH error (E121 guide PDF p. 1) | **Yes** |
| Can remote source replace IDU source? | WH00 SW5 selects controller for IDU control; NASA gateway external sample is accepted through RC selection (WH00 PDF p. 7; Intesis PDF p. 11) | **Yes on supported/configured systems** |
| Can sources be averaged? | WH00 SW6 explicitly selects average (PDF p. 7) | **Yes on supported IDUs** |
| Is MRW-TAU a separate digital value? | Installation uses sensor adapter/switch path, not a bus register (PDF pp. 1-2) | **No evidence; analog substitution is the supported reading** |
| Polling, broadcast, or event reporting? | IN770 continuously polls; H03 scans; no WH00 temperature cadence stated (IN770 PDF p. 7; H03 PDF pp. 6-9) | **Unknown for WH00/COM2 and NonNASA** |

## Correlation with current project knowledge

| Classification | Finding | Why |
|---|---|---|
| **CONFIRMS** | Cmd20 contains separate target, room-like, EVA-in and EVA-out quantities | Service and gateway documents repeatedly distinguish these physical/logical variables. |
| **CONFIRMS** | Controller sensor can influence Samsung’s own control loop | WH00 says so directly; Intesis independently describes the same source gate. |
| **REFINES** | “External temperature” is not necessarily a ROOM TH replacement | It may be an RC-bus sample selected as the effective reference; MRW-TAU is the separate analog replacement path. |
| **REFINES** | Average is a first-class derived control reference | WH00 explicitly supports it; it need not equal either raw sensor. |
| **CONTRADICTS** | Any assumption that B0 byte 5 is proven as a general external-temperature write | The only explicit writable ambient mechanism is on a NASA RC gateway and requires source selection; no NonNASA packet mapping exists. |
| **CONTRADICTS** | Treating supply-air “discharge” and compressor discharge as one variable | Different documents locate them at duct outlet versus ODU compressor pipe. |
| **NEW HYPOTHESIS** | Cmd20 byte 5 may expose the selected effective reference, not raw ROOM TH | This best connects WH00 source selection to the read-only ambient value seen by central gateways, but needs an experiment. |
| **NEW HYPOTHESIS** | A COM2/RC capture should contain an explicit periodic controller temperature sample | Required by the documented remote-reference function, but cadence/packet identity is unknown. |
