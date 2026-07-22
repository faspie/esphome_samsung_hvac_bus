# Samsung bus architecture from official manuals

## Scope and evidence

This comparative analysis uses the Samsung manuals stored in
`reference/samsung/manuals/`: MWR-WH00 installation and user manuals, MIM-H03
installation/user manual, and the directly relevant MWR-WE13 installation and user
manuals. The two WH00 installation files contain substantially the same content.
No MWR-WE10, MIM-A00, DB93-11412A, or DB93-11405A manual is present.

Labels are deliberately strict:

- **Documented**: stated or drawn in a Samsung manual in this repository.
- **Strong inference**: required by, or the best explanation of, documented facts.
- **Hypothesis**: plausible, but needing a capture or another primary source.

Citations use printed manual pages. H03 is German; English descriptions are
translations, not quotations.

## 1. Communication architecture

```mermaid
flowchart LR
  ODU["Outdoor unit"] <-->|"COM1: F1/F2"| IDU["Indoor unit MCU"]
  ROOM["Indoor ROOM-TH"] --> IDU
  IDU <-->|"COM2: F3/F4"| WH["MWR-WH00\ncontroller sensor"]
  IDU <-->|"F1/F2 control cable"| H03["MIM-H03\ncentral client"]
  IDU ---|"V1/V2 accessory power"| H03
  IDU -. "option connection" .-> MIMA["MIM-A00 sub-PBA"]
  MIMA ---|"12 V power path shown by H03"| H03
  H03 <-->|"Ethernet/Wi-Fi/IP"| APP["Samsung service/app"]
```

The option connection is contextual repository evidence; this manual set does not
name CN32. Every solid communication/power path is documented.

| Device | Interface / connector | Wires | Electrical role / power | Partner | Evidence |
|---|---|---|---|---|---|
| Indoor unit | Terminal block / PCB | F1, F2 | Two-wire communication, called COM1 in WH00 diagrams | Outdoor unit; H03 joins this pair | **Documented**, WH00-IM pp. 10-13; H03-IM pp. 6-9 |
| Indoor unit | Terminal / blue 2-pin PCB connector | F3 red, F4 blue | COM2 communication, separate from power | WH00 / wired controllers | **Documented**, WH00-IM pp. 4-5 |
| Indoor unit | Power output | V1, V2 (or controller power cable in WH00 drawings) | Accessory power; only one indoor unit may supply a controller group | WH00/H03 | **Documented**, WH00-IM pp. 4, 10-13; H03-IM pp. 6-8 |
| WH00 | COM2 lead | F3, F4 | Wired-controller client | One or up to 16 indoor units; optional second controller | **Documented**, WH00-IM pp. 4, 10-13 |
| H03 | Board terminal A | F1, F2 | Central client on the system control cable | Up to 16 indoor units | **Documented**, H03-IM pp. 6-9 |
| H03 | CN5 / terminal A | V1, V2 | Power input, distinguished from control cable | Indoor unit or MIM-A00 supply path | **Documented**, H03-IM pp. 6-8 |
| MIM-A00 (limited evidence here) | Sub-PBA outputs | 12 V, COM2 | H03 drawing uses orange/yellow 12 V for V1/V2; red/blue COM2 are “do not use” in that H03 installation | Indoor unit/H03 | **Documented**, H03-IM p. 8 |
| H03 | Network board | wired/wireless LAN | IP network | Router/service/app | **Documented**, H03-IM pp. 10-14 |

**Principal boundary:** Samsung calls indoor-outdoor F1/F2 **COM1** and the local
wired-controller F3/F4 **COM2**. H03 connects to F1/F2; WH00 connects to COM2.
The manuals therefore document different buses with different participants. They do
not document signaling voltage, frame format, baud rate, transceiver type, or the
names NASA/NonNASA, so those properties cannot be copied between buses.

## 2. Bus responsibilities

| Bus | Physical connector | Devices | Official purposes/functions | Confidence |
|---|---|---|---|---|
| COM2 | F3/F4 red/blue terminal or two-pin connector | Indoor unit(s), WH00/WE controllers, sometimes ERV | Local individual/group control; main/sub controller operation; mode/setpoint/fan; schedules; indoor option/address/cycle monitoring and setting; sensor selection/averaging; controller correction | **Documented, high** (WH00-IM pp. 4-29; WH00-UM) |
| COM1 / F1/F2 | F1/F2 terminals | Indoor unit(s), outdoor unit; H03 central client | Indoor-outdoor communication; central discovery, monitoring and authorized multi-unit control | **Documented, high** (WH00-IM pp. 10-13; H03-IM pp. 6-14) |
| V1/V2 | V1/V2 terminals | Indoor unit to controller/H03 | Power only; not daisy-chained between indoor units | **Documented, high** |
| IP | Ethernet/Wi-Fi | H03, router, app/service | Remote application transport and user registration | **Documented, high** |

## 3. WH00 versus indoor-unit responsibilities

| Responsibility | Classification | Evidence |
|---|---|---|
| Weekly schedule, timers, holiday exclusions | **Controller** | WH00-UM documents the UI/functions; persistence location is unknown. |
| User on/off, mode, setpoint, fan, airflow | **Shared** | WH00 originates commands; indoor unit executes them over COM2. |
| Controller room-temperature sensing | **Controller** | WH00-IM p. 7 explicitly names its temperature sensor. |
| Indoor room-temperature sensing | **Indoor unit** | WH00-IM p. 7; WE13-IM p. 19 labels “Indoor unit room temperature.” |
| Select indoor versus controller sensor | **Shared** | SW5 is controller configuration but selects the sensor “for the indoor unit control”; unsupported indoor units ignore it (WH00-IM p. 7). |
| Average indoor and controller sensors | **Shared / computation owner unknown** | SW6 selects the average “for the indoor unit control” (WH00-IM p. 7). |
| Wired-controller sensor correction | **Controller** | WH00 service mode monitors/sets controller temperature compensation (pp. 14, 18); WE13 quantifies reference/correction (p. 18). |
| Compressor/inverter, refrigeration and protection algorithms | **Indoor/outdoor system** | **Strong inference** from system roles; controller manuals do not assign their implementation. |
| Indoor option codes, main/RMC address, cycle/EEV and feature data | **Indoor unit owns; controller reads/sometimes writes** | WH00-IM pp. 14-29; WE13-IM pp. 17-19. |
| Central-control permission | **Indoor unit** | WH00 can read it; H03 requires it enabled before control (WH00-IM p. 23; H03-IM p. 9). |
| Configuration persistence | **Unknown** | Manuals say save/initialize/reset but do not locate storage. |

The SW5/SW6 fallback is architectural evidence: the feature is implemented or
accepted by the indoor unit, not merely a private WH00 display preference.

## 4. MIM-H03 responsibilities and NonNASA implications

H03 is an official F1/F2 central client, not a COM2 wired controller. It connects to
the common F1/F2 chain, supports up to 16 indoor units, automatically searches at
startup, can manually rescan after indoor/outdoor configuration changes, and requires
the indoor central-control option before it may control (H03-IM pp. 6-9).

| Behavior | Documented fact | Implication for NonNASA |
|---|---|---|
| Discovery | Automatic startup search and manual rescan; reports when no indoor unit is found | An official client learns installed devices rather than assuming address zero. Exact packets remain unknown. |
| Registration | Up to five **app users** can register | This is application/IP state. The manual does not document bus-controller registration. |
| Monitoring | App provides unit state and real-time/total energy | F1/F2 supplies central monitoring data; temperature provenance is not enumerated. |
| Control | All/per-unit on-off, setpoint, fan speed/direction, Wind-Free and mode | F1/F2 has an authorized central-control path. Heat-pump mode restrictions imply shared-outdoor awareness. |
| Multiple indoor units | Maximum 16 on a common topology | Addressed inventory and per-unit targeting are required. |
| Central control | Indoor option must be enabled | Indoor firmware gates central writes separately from physical attachment. |
| Polling/broadcast | Not described | Automatic search implies discovery traffic, not any particular polling/broadcast algorithm. |

Repository-observed registration requests, broadcast keepalive, C6 control windows,
and `D0`/`AD` addresses are **not** H03 manual facts. H03 supports their likely
architectural purpose but does not map them to packets.

## 5. Temperature-flow evidence matrix

| Item | Origin/owner | Documented use | COM2 result | F1/F2 evidence | Label |
|---|---|---|---|---|---|
| Indoor room temperature | Indoor sensor | Indoor control; controller can display/monitor | Crosses to controller as monitored data | H03 does not explicitly list it | **Documented COM2; F1/F2 unknown** |
| WH00 room temperature | WH00 sensor | Selectable “for indoor unit control” | Must cross or influence indoor control | No field/propagation rule stated | **Documented purpose; strong inference of COM2 transfer** |
| Average temperature | Indoor + WH00 sensors | Indoor control when SW6 enabled | Inputs/result available to control authority; computing MCU unstated | No averaged-value statement | **Documented function; implementation unknown** |
| Controller correction | WH00/WE13 setting | Corrects wired-controller temperature | Controller-side/COM2 reporting | No statement | **Documented** |
| Heating compensation | Indoor option/value | Heating control | WH00 monitors it | No statement | **Documented COM2** |
| Desired temperature | User/controller/app | Unit operation | WH00 changes it | H03 changes it | **Documented on both; protocol identity unproven** |
| Cmd20 `room_temp` | Indoor F1/F2 frame in repository captures/decoder | Published as room temperature | Relationship to SW5/SW6 unknown | Temperature-shaped field | **Repository evidence, not manual evidence** |
| B0 byte 5 | Repository central-write request | Code preserves last Cmd20 value | Not documented | Write/control meaning unknown | **Hypothesis only** |

No manual says whether F1/F2 carries physical ROOM-TH, raw controller temperature,
or selected/averaged effective temperature. WE13's “Indoor unit room temperature”
display label establishes ownership/name, not Cmd20 provenance after SW5/SW6.

## 6. Candidate COM2-to-F1/F2 models

| Model | Classification | Evaluation |
|---|---|---|
| **A:** controller sends temperature; indoor replaces ROOM-TH; Cmd20 reports effective temperature | **Weak** | Indoor control use is documented, but neither “replacement” nor Cmd20 exposure is. |
| **B:** controller temperature stays private; F1/F2 reports physical ROOM-TH | **Weak / partly contradicted** | Completely private is contradicted by use for indoor control; physical-only telemetry remains possible. |
| **C:** indoor MCU averages; F1/F2 exposes average | **Weak** | Averaging is documented; computing owner and exposure are not. |
| **D:** F1/F2 exposes controller presence but not its temperature | **Unknown** | H03 proves F1/F2 discovery, not representation of a COM2 controller. |
| **E:** indoor unit accepts controller samples/selection, derives an effective control value, while F1/F2 may independently expose physical or effective temperature | **Supported core; telemetry unknown** | Best fit to SW5/SW6 and the indoor compatibility fallback without inventing telemetry semantics. |

```mermaid
flowchart LR
  CT["WH00 sensor + correction"] -->|"COM2"| SEL["Indoor-supported source selection"]
  IT["Indoor ROOM-TH"] --> SEL
  CFG["SW5/SW6"] --> SEL
  SEL --> ECT["Effective control temperature"] --> CTRL["Indoor control logic"]
  IT -. "possible" .-> C20["F1/F2 Cmd20 room_temp"]
  ECT -. "possible" .-> C20
```

Solid paths are the minimum supported architecture; dotted paths are competing
hypotheses.

## 7. Implications for ESPHome observations

| Observation after WH00 attachment | Evidence | Inference/speculation |
|---|---|---|
| Cmd20 byte 5 follows WH00 after SW5 | Cmd20 tracks room temperature today; WH00 controls with its sensor | Best discriminator; **medium-confidence inference**, not documented |
| Cmd20 remains ROOM-TH while behavior follows WH00 | Manuals do not equate control and telemetry values | **Plausible alternative** |
| B0 byte 5 changes | B0 has a preserved temperature-shaped byte | **Low speculation**; WH00 is not an F1/F2 client |
| New command appears | Indoor gains controller-derived state | **Low speculation** |
| Registration/discovery changes | H03 is an F1/F2 client; WH00 is COM2 | **Low speculation**; no bridge-presence evidence |
| Polling cadence changes | Added COM2 work may alter timing | **Very weak speculation** |
| Addresses change | WH00 RMC and COM1 addresses are distinct | **Unlikely** |

Passive ESPHome capture can compare full raw traffic and Cmd20. It should not write
a presumed external temperature until provenance and control response are separated.

## 8. Recommended experiments

| Rank | Experiment | Required hardware | Expected observations | Questions answered | Value |
|---:|---|---|---|---|---|
| 1 | Passive F1/F2 capture while toggling WH00 SW5, holding indoor and WH00 sensors at different stable temperatures | WH00 plus official option PBA/harness; existing sniffer; ordinary thermometers/insulation | Cmd20 byte 5, all changed commands/cadence/addresses and HVAC response | Physical versus effective Cmd20; new presence traffic | **Highest information per added device** |
| 2 | Repeat with SW6 and indoor-only/controller-only/average plateaus | Same | Whether telemetry/control approaches arithmetic mean | Where averaging becomes observable | **High, after SW5 baseline** |
| 3 | Simultaneous passive COM2 and F1/F2 capture | One extra isolated receiver/analyzer | Time-correlated controller samples and F1/F2 changes | Direction, latency, packet identity, bridge ownership | **Highest certainty, more equipment** |
| 4 | Attach H03 and capture startup search plus one control | H03/network setup | Discovery, inventory and control sequences | Maps official central functions to frames | **Useful, secondary** |

Minimal rank-1 protocol: capture a ten-minute indoor-sensor baseline; keep ROOM-TH
stable and shift only WH00 by roughly 5-8 °C; change only SW5 and perform the
manual-required initialization; capture ten minutes; restore SW5 and confirm
reversibility. Then test SW6. Record raw frames, decoded Cmd20, timestamps, target,
mode, fan/compressor behavior, and both reference temperatures. Use receive-only
operation throughout.

## 9. Conclusion

**COM2 is the local wired-controller domain; F1/F2/COM1 is the system and central-
client domain.** WH00 proves that its sensor can become an indoor-control input and
that indoor compatibility gates the feature. H03 proves that an official F1/F2 client
discovers and centrally controls multiple units only when central control is enabled.
No primary manual maps those facts to a NonNASA temperature field. The next test
must determine whether Cmd20 reports physical or effective control temperature after
an official WH00 source change.
