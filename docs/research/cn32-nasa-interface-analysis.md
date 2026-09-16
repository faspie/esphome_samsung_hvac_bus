# CN32 FJM/NASA interface analysis

## Executive conclusion

**CN32 is documented, but it is not documented as a wired-controller socket.** On
the `DB41-01221A` indoor main-board family, Samsung identifies CN32 as a 14-pin
`FJM/NASA` option-PBA interface. Its documented pins are eleven unspecified
`FJM/NASA SIGNAL` lines plus 5 V, ground, and 12 V. A separate RAC sub-PBA and
harness convert that internal interface into the controller-facing 12 V and COM2
connections.

Consequently, CN32 and COM2/F3-F4 are **functionally related through an adapter
board**, but they are not the same physical or electrical interface. F3/F4 and COM2
are names Samsung reuses across controller generations. Period non-NASA controllers
use separate 12 V power and F3/F4 communication; later NASA controllers use powered
two-wire PLC on F3/F4. The shared terminal names do not establish protocol or
electrical compatibility.

For the proposed purchase, the result is **PROBABLY NO**. The exact `MWR-SH11N`
installation manual was found on Samsung's support site after the local-corpus
search. It documents COM2/F3-F4, tracking, addressing, and controller-temperature
selection but does not name its protocol or electrical layer. The closely related
official model `MWR-SH11UN` is explicitly NASA-only and uses two-conductor, 12 V
power-line communication on F3/F4. The
documented period RAC option board for the `DB41-01221A` family instead lists
MWR-WH00, MWR-WE10, and MWR-WE13/WE13U and explicitly calls the WE13U side
non-NASA. Samsung does not list SH11UN for that board or for AR09MXPDAWKNEU.
Purchasing SH11UN is therefore unlikely to expose the controller protocol supported
by this indoor PCB. A period non-NASA controller and the complete period option-PBA
kit remain the evidence-backed route.

## Scope and evidence rules

This report is documentation and hardware analysis only. It contains no proposed
writes, probing procedure, code, or experiment. Conclusions are classified as:

- **Documented**: stated or drawn by Samsung (or, where marked, by a gateway vendor).
- **Derived**: follows directly by comparing documented connectors or compatibility
  lists.
- **Unknown**: the corpus does not identify the property.

Seller listings are not used to establish electrical compatibility. Project issues,
discussions, and pull requests are used only to assess the current protocol
hypothesis, never to replace Samsung hardware documentation.

## 1. Corpus search and exact PCB evidence

The 270-file Samsung corpus was searched page-by-page for `CN32`, `FJM`, `NASA`,
`OPTION PBA`, `DB68-04014A`, `DB68-04014A-03`, `AR09MXPDAWKNEU`, and controller
model names.

### 1.1 What was found

| Evidence | Documentary finding | Confidence |
|---|---|---:|
| Actual AR09MXPDAWKNEU wiring-diagram photograph supplied for this research | CN32 is white, 14 pin, labelled `FJM / NASA`, and leads to an optional PBA. The terminal block exposes only L, N, F1, and F2. | High, unit-specific |
| `Service_Manual_Smart_Whisper_AR09-24_KSWSJWK_2016.pdf`, PDF pp. 54, 56, 73 | The related indoor assembly contains CN32 and raw PCB `DB41-01221A`. PCB diagram: CN32 pins 1-7 and 11-14 are `FJM/NASA SIGNAL`, pin 8 is 5 V, pin 9 is ground, and pin 10 is 12 V. | High, same raw-board family |
| `Service_Manual_Whisper_WiFi_AR09-24_HSFSJWK.pdf`, PDF pp. 52, 55, 82, 84 | Independently repeats CN32, `DB41-01221A`, wiring drawing `DB68-04014A-2`, and the same 14-pin assignment. | High, same raw-board family |
| Same Whisper service manual, PDF p. 84 | CN21 is separately identified as the two-pin `485 COMM SIGNAL`; CN32 is not described as 485. | High |
| `AR-WRP2+Premium+Wired+Controller+Kit+SUBMITTAL_03012019.pdf`, PDF p. 1 | RAC wired-controller kit contains sub-PBA `DB93-11412A`, harness `DB93-11405A`, and exposes `12V / COM2`; it is required for listed wall indoor units. | High for the kit architecture |
| `MIM-H03U_MIM-H03U-KIT_SUBMITTAL_FJM+WIFI_12272017.pdf`, PDF p. 2 | Draws the same `DB93-11412A` sub-PBA with 12 V and COM2. Red F3 and blue F4 are the wired-controller connection and must not be connected to the Wi-Fi module. | High |

The exact strings `DB68-04014A-03` and `AR09MXPDAWKNEU` were not found in
extractable text in the local PDFs. `DB68-04014A-2` was found on the related Whisper
wiring diagram. No local Samsung PDF prints the exact model and a wired-controller
accessory on the same compatibility line. This is an important compatibility gap.
The exact MWR-SH11N installation manual was absent from the local corpus but is
available from [Samsung Support](https://www.samsung.com/mx/support/model/MWR-SH11N/)
as `DB68-08073A-00`.

### 1.2 What CN32 is

```mermaid
flowchart LR
  MAIN["Indoor main PBA<br/>DB41-01221A family"]
  CN32["CN32, 14 pins<br/>11 x FJM/NASA SIGNAL<br/>5 V, GND, 12 V"]
  HARNESS["DB93-11405A harness"]
  SUB["DB93-11412A period RAC sub-PBA"]
  RC["12 V + COM2<br/>controller connection"]

  MAIN --- CN32 --- HARNESS --- SUB --- RC
```

The service manual documents only generic `FJM/NASA SIGNAL` names for the eleven
signal pins. It does not assign receive/transmit pairs, differential polarity, logic
levels, baud rate, framing, termination, or protocol objects. The board-family
document therefore supports these classifications:

| Candidate classification for CN32 | Result | Reason |
|---|---|---|
| Raw two-wire NASA bus | **Not established** | CN32 is 14 pins with eleven unspecified signal pins; the two-wire controller bus exists after a sub-PBA. |
| UART | **Unknown** | No CN32 pin is named RX or TX and no UART parameters are given. |
| RS-485 | **Not documented** | Samsung explicitly calls CN21 `485 COMM SIGNAL` but does not use that description for CN32. Absence of the label is not proof of a different signalling standard. |
| Proprietary serial | **Unknown** | `FJM/NASA SIGNAL` is insufficient to identify a serial physical layer. |
| GPIO / parallel control | **Unknown** | Eleven generic signals could serve several purposes; the manual does not define them. |
| Internal option-PBA interface | **Documented** | The unit drawing and kit architecture place an optional sub-PBA between CN32 and external controller wiring. |

The strongest defensible description is therefore: **CN32 is a powered, proprietary
internal option-PBA interface of unknown signalling type.**

## 2. Names that Samsung reuses

### 2.1 COM1 and F1/F2

Samsung controller manuals consistently draw indoor-outdoor main-system
communication as `COM1 (F1, F2)`. Examples include the MWR-SH11UN installation
manual, PDF pp. 9-11, and MWR-WE13 installation manual, PDF pp. 8-10. MIM-H03 is a
central/Wi-Fi client connected to F1/F2 (and V1/V2 power where provided), not a local
wired controller connected to COM2.

### 2.2 COM2 and F3/F4

The same controller manuals draw the local wired-controller domain as
`COM2 (F3, F4)`. They describe individual control, group control of up to 16 indoor
units, and main/sub wired controllers on COM2. Thus COM2 and F3/F4 are normally two
names for the controller-facing logical connection.

They do **not**, however, guarantee one electrical generation:

| Generation | Documentary description | Consequence |
|---|---|---|
| Period non-NASA (MWR-WH00, MWR-WE10, MWR-WE13/U) | Four conductors: V1/V2 supplies 12 V and F3/F4 carries communication. WE13 submittal explicitly says non-NASA and requires shielded communication cable. | Separate power and data. Period RAC sub-PBA `DB93-11412A` belongs here. |
| NASA (MWR-SH11UN, MWR-WG00UN, MWR-WE11N) | Two conductors; 12 V is supplied by the indoor unit and PLC is performed on F3/F4. SH11UN submittal explicitly says compatible with NASA indoor units only. | Power and communication share the F3/F4 pair. Not electrically interchangeable with the four-conductor description. |

Therefore:

- `COM2` and `F3/F4`: **identical logical controller-bus names within a given manual**.
- non-NASA F3/F4 and NASA F3/F4: **different electrical/protocol generations that
  reuse the terminal names**.
- CN32 and COM2/F3-F4: **adapter-related, not identical**.
- `wired remote` and `touch controller`: product roles, not protocol definitions.
- `NASA`: a communication generation/family, not proof that every pin behind a PCB
  label carries the external NASA bus unchanged.
- `FJM`: `Free Joint Multi`, a product family. It is not an electrical-layer name.

```mermaid
flowchart TB
  F1F2["COM1 / F1-F2<br/>main system bus"]
  IDU["Indoor unit"]
  INT["CN32<br/>internal 14-pin option interface"]
  PBA["generation-specific option PBA"]
  OLD["Period COM2<br/>V1/V2 power + F3/F4 data<br/>non-NASA"]
  NEW["Later COM2<br/>powered F3/F4 PLC<br/>NASA"]

  F1F2 --- IDU --- INT --- PBA
  PBA --> OLD
  PBA --> NEW
  OLD -. "not electrically interchangeable" .- NEW
```

The diagram's two PBA outputs describe documented product generations, not a claim
that one physical sub-PBA provides both.

## 3. Accessory compatibility

No reviewed accessory connects directly to the 14-pin CN32 header. The controllers
connect to external COM2/F3-F4 wiring supplied by a compatible indoor unit or option
PBA.

| Accessory | Official connection evidence | CN32 path for this indoor PCB | Assessment |
|---|---|---|---|
| **MWR-SH11N** | Samsung installation manual `DB68-08073A-00`, PDF pp. 7-18: COM2/F3-F4, automatic tracking, Master/Slave, indoor main/RMC addressing, controller sensor selection, and averaging. The manual does not name NASA, PLC, RS-485, voltage, polarity, or termination. | Not listed for DB93-11412A or AR09MXPDAWKNEU. No adapter/PBA mapping was found. | **Unsupported by the available compatibility evidence; probably incompatible.** |
| **MWR-SH11UN** | Samsung submittal PDF p. 1: NASA indoor units only; two conductors; 12 V PLC on F3/F4. Installation manual PDF pp. 7-12: COM2 topology and automatic tracking. | Not listed for DB93-11412A or AR09MXPDAWKNEU. A generation-compatible NASA PBA would be required, but none is documented for this exact unit. | **Unsupported by the available compatibility evidence; probably incompatible.** |
| **MWR-WG00JN/UN** | WG00UN submittal PDF pp. 1-2: two-conductor powered PLC on F3/F4 and later AR**T/AR**B/AJ**T/AJ**B families. | No exact-model or DB93-11412A listing. | **Unsupported for this unit; later NASA generation.** |
| **MWR-WE11N** | Submittal PDF p. 1: two-conductor powered PLC on F3/F4; compatible families are DVM S, CAC, and FCU kit. | No RAC AR09MXPDAWKNEU or period sub-PBA listing. | **Unsupported.** |
| **MWR-WH00 / WH00U / WH02** | AR-WRP2 submittal PDF p. 1 explicitly lists these as controllers supported by `DB93-11412A`; WH02 sheet identifies 12 V V1/V2 and RS-485 F3/F4. | `CN32 -> DB93-11405A -> DB93-11412A -> controller`. Exact European model firmware is not explicitly listed. | **Best documented generation match; adapter board and harness required.** |
| **MWR-WE10** | Explicitly listed for DB93-11412A; Samsung generation comparison identifies WE10 as non-NASA. | Same period option-board chain. | **Strong generation match; adapter board and harness required.** |
| **MWR-WE13 / WE13U** | Explicitly listed for DB93-11412A. AR-WRP2 PDF p. 2 calls WE13U non-NASA and shows four-conductor 12 V plus F3/F4. | Same period option-board chain. | **Strong generation match; adapter board and harness required.** |
| **MRW-TA / MRW-TAU** | Installation manual PDF pp. 1-2: analog room thermistor connected through supplied 2-pin/4-pin adapter; K1 off; some models need software update. | Uses the indoor thermistor circuit, not CN32 or COM2. | **Different, analog path; exact-model support unknown.** |
| **MIM-H03 / H03U** | FJM Wi-Fi submittal PDF pp. 1-2: uses F1/F2 and 12 V V1/V2. Red F3 and blue F4 from the sub-PBA are marked “do not connect” to H03. | May share the option-PBA for power/terminal breakout, but is not a wired remote and does not use COM2. | **Not a CN32 wired-controller accessory.** |
| **Other NASA controllers (for example SH10N)** | NASA controller manuals show the same powered two-wire F3/F4 PLC generation. | No exact-model or period-board compatibility line found. | **Do not substitute based on F3/F4 naming alone.** |

The period chain is strongly supported at board-family level but not fully proven at
exact European model/firmware level:

`AR09MXPDAWKNEU CN32 -> DB93-11405A harness -> DB93-11412A sub-PBA -> period non-NASA controller`

The later MIM-A00N/A00UN manual documents a different main PBA (`DB92-02809A`) and
harness (`DB93-17172A`). It must not be treated as a suffix update to the period
DB93-11412A/DB93-11405A kit.

## 4. Controller wiring facts useful for reverse engineering

### 4.1 MWR-SH11UN (NASA generation)

From the Samsung installation manual, PDF pp. 7-12, and submittal, PDF pp. 1-2:

| Property | Documented value |
|---|---|
| External controller pins | 2: F3 and F4 |
| Power | 12 V supplied by indoor unit on the pair |
| Signalling description | PLC (power-line communication) on F3/F4 |
| Cable | 16 AWG x 2 shielded; wire not included |
| Maximum length | 100 m / 328 ft to farthest indoor unit |
| Routing | If longer than 10 m, separate communication/power cable routing as directed by the manual |
| Polarity | Not stated in the reviewed Samsung SH11UN pages |
| Termination | Not specified |
| Topology | One controller per indoor unit; groups up to 16; two controllers as Main/Sub |
| Discovery | Automatic tracking at power-up; manual reset/retracking via hidden button; about three minutes at initial installation |
| Addressing | Indoor main address and RMC address can be viewed/set; RMC is group channel/group address. Main/Sub is a controller setting. |
| Temperature | Internal sensor; installer option selects indoor-unit or wired-controller sensor and can enable average temperature |

These facts describe SH11UN's external F3/F4 bus, not CN32.

### 4.2 Period non-NASA controller generation

From the WE13/WE13U, WH00/WH02, and AR-WRP2 material:

| Property | Documented value |
|---|---|
| External conductors | 4: V1, V2, F3, F4 |
| Power | 12 V on V1/V2 |
| Data pair | F3/F4, described as COM2; WH02 submittal calls it RS-485 |
| Cable | 16 AWG shielded communication cable (controller-specific manuals apply) |
| Polarity | Manuals identify F3 and F4/color mapping; the reviewed period Samsung pages do not publish generic A/B polarity. |
| Termination | No controller-bus termination requirement was found in the reviewed Samsung pages. |
| Addressing/topology | Up to 16 indoor units, main/sub controller, indoor main/RMC addressing |
| Temperature | Controller sensor, indoor sensor, or average is selectable on supported systems |

The MIM-H03 FJM drawing adds a useful period color mapping: red = F3, blue = F4,
orange/yellow = the 12 V supply conductors. Color alone must not be used to infer a
pinout on another harness.

### 4.3 Third-party NASA gateway cross-check

The Intesis `IN485SAM001R000` manual, PDF pp. 7, 9, 14-18, calls F3/F4 the Samsung
NASA remote-controller (RC) bus and connects to it with a two-pole terminal. It
requires a separate 12 V supply for the gateway, supports status from addressed
indoor units, and says an existing Samsung remote controller must be configured as
Sub. This independently supports the NASA RC-bus role and main/sub arbitration.
It does not describe CN32 and does not prove compatibility with AR09MXPDAWKNEU.

Do not copy the Intesis gateway's EIA-485-side shielding, polarity, polarization, or
termination instructions to the Samsung RC side: the manual treats them as separate
ports.

## 5. Network hypothesis

Current hypothesis:

> A legitimate wired controller first joins the controller network, is tracked,
> receives or owns an address, periodically transmits status, and only then provides
> room temperature.

### Documentary assessment

| Element | Effect on hypothesis | Evidence |
|---|---|---|
| Controller must be discovered | **Strengthens** | SH11UN automatically tracks indoor units at power-up and retracks after communication initialization (PDF pp. 8, 12). |
| Persistent controller role | **Strengthens** | Main/Sub is an explicit controller configuration; duplicate Sub and Main/Sub communication errors are documented (PDF pp. 11, 14, 16). |
| Indoor identities exist | **Strengthens** | Controller exposes indoor main and RMC addresses; group control and address-related errors are documented (PDF pp. 13, 16-18). |
| Controller temperature affects control | **Strengthens** | Installer setting selects the wired-controller sensor and can enable average temperature (PDF p. 16). |
| Controller receives an address dynamically | **Not established** | Manuals show indoor addresses and controller Main/Sub role, but do not say a local wired controller is dynamically assigned a NASA address. |
| Periodic status/temperature transmission | **Not established by Samsung manuals** | No cadence, keepalive period, message identifier, or source/destination frame is published. |
| Temperature is accepted only after registration | **Plausible but undocumented** | Tracking and role configuration show network state, but no manual states this causal rule. |

Project evidence is consistent with, but does not prove, the stronger model:

- [PR #112](https://github.com/omerfaruk-aran/esphome_samsung_hvac_bus/pull/112)
  implements NonNASA controller registration, wake-up, acknowledgements, resend, and
  keepalive based on captures.
- [PR #315](https://github.com/omerfaruk-aran/esphome_samsung_hvac_bus/pull/315)
  distinguishes NASA room measurement `0x4203` from effective control temperature
  `0x4204`.
- [Discussion #261](https://github.com/omerfaruk-aran/esphome_samsung_hvac_bus/discussions/261)
  includes field reports that NASA temperature writes depend on the wired-remote
  source class and periodic refresh. These are community observations, not Samsung
  specifications.

Overall, the documentation **strengthens the stateful-network portion** of the
hypothesis (tracking, roles, identities, source selection) but leaves dynamic address
assignment, packet cadence, and the “only then” dependency unproven.

## 6. Practical purchase decision

### MWR-SH11N: PROBABLY NO

The classification applies to purchasing SH11N/SH11UN specifically for this
AR09MXPDAWKNEU reverse-engineering path.

Reasons:

1. The exact SH11N installation manual proves COM2/F3-F4 behavior but provides no
   compatibility list and does not identify the electrical layer or protocol.
2. The closely related SH11UN regional submittal is explicitly compatible with NASA
   indoor units only and uses powered two-wire PLC on F3/F4. This is strong
   generation evidence but not proof that every SH11N regional suffix is identical.
3. The period option kit associated with this CN32/PCB generation explicitly lists
   WH00, WH02, WE10, WE13, and WE13U, not SH11UN.
4. The same kit calls WE13U non-NASA and provides separate 12 V plus COM2, proving a
   different controller-side generation despite reused F3/F4 naming.
5. No Samsung record found maps AR09MXPDAWKNEU, its exact configured main-PBA
   firmware, or DB93-11412A to SH11UN.
6. CN32 is not a direct two-wire controller socket. Buying the controller alone would
   not supply the required 14-pin option interface or conversion board.

This is not classified `NO` because the corpus lacks an explicit Samsung incompatibility
statement for the exact European suffix and because regional accessory matrices are
incomplete. It is nevertheless a poor evidence-based purchase.

If the objective is the controller protocol most likely implemented by this indoor
PCB, the documentary candidate is the complete period kit
`DB93-11412A + DB93-11405A` with MWR-WH00 or MWR-WE10/WE13U, subject to return
rights and exact-model confirmation. That path targets **non-NASA COM2**, not the
later SH11UN NASA PLC bus.

## 7. Contradictions and confidence

| Apparent contradiction | Resolution | Confidence |
|---|---|---:|
| CN32 says NASA, but the candidate controller path is non-NASA. | `FJM/NASA` labels the internal option architecture. The controller-facing protocol depends on the installed sub-PBA generation. | High |
| Both old and new controllers say F3/F4 and COM2. | Samsung reuses logical terminal names. Old manuals specify separate V1/V2 power; new NASA sheets specify powered two-wire PLC. | High |
| CN32 has 12 V, so it might be the powered NASA pair. | CN32 also has 5 V, ground, and eleven signal pins. The manual does not identify any pair as external F3/F4. | High |
| A related service manual uses DB92-02873E/A rather than the exact configured assembly suffix. | The manuals prove the raw `DB41-01221A` CN32 architecture, not exact firmware compatibility. | High for hardware layout; medium for exact unit behavior |
| MIM-A00 and MIM-A00N/A00UN names look interchangeable. | Their Samsung manuals list different boards and harnesses. They are separate generations. | High |

Confidence by final proposition:

- CN32 exists and is a 14-pin powered option-PBA interface: **high**.
- CN32 is physically/electrically identical to external COM2/F3-F4: **high confidence
  that it is not identical**.
- A period sub-PBA creates the appropriate COM2 controller connection: **high at
  product-family level**.
- AR09MXPDAWKNEU firmware accepts that period kit: **medium-high, not exact-model
  documented**.
- SH11UN works through this period kit: **low**.
- SH11UN purchase will expose the wanted controller protocol: **probably no**.

## 8. Remaining unknowns

1. The exact configured DB92 assembly suffix and firmware/option code installed in
   the photographed AR09MXPDAWKNEU.
2. A Samsung compatibility record naming AR09MXPDAWKNEU and
   DB93-11412A/DB93-11405A on the same line.
3. The electrical definition and purpose of CN32 signal pins 1-7 and 11-14.
4. Whether the option PBA translates, multiplexes, level-shifts, or merely routes
   each CN32 signal.
5. The actual non-NASA COM2 frame layout, physical parameters, device addresses,
   discovery frames, keepalive cadence, and controller-temperature message.
6. Whether the indoor firmware requires explicit registration before accepting a
   controller temperature, and how it handles timeout/removal.
7. Whether the regional SH11N and SH11UN variants are electrically identical; their
   installation topology matches, but only the SH11UN submittal explicitly says NASA
   PLC.

## 9. Source inventory

Primary corpus sources:

- `reference/samsung/manuals/Service_Manual_Smart_Whisper_AR09-24_KSWSJWK_2016.pdf`
- `reference/samsung/manuals/Service_Manual_Whisper_WiFi_AR09-24_HSFSJWK.pdf`
- `reference/samsung/hvac-downloads/AR-WRP2+Premium+Wired+Controller+Kit+SUBMITTAL_03012019.pdf`
- `reference/samsung/hvac-downloads/MIM-H03U_MIM-H03U-KIT_SUBMITTAL_FJM+WIFI_12272017.pdf`
- `reference/samsung/hvac-downloads/MWR-SH11UN_Installation+Manual_DB68-08199A-01_ENGLISH_11092020.pdf`
- `reference/samsung/hvac-downloads/MWR-SH11UN_Simple+Touch+Controller_SUBMITTAL_06292021.pdf`
- `reference/samsung/hvac-downloads/MWR-WG00UN+SUBMITTAL_Advanced+Wired+Controller+Submittal_11012021.pdf`
- `reference/samsung/hvac-downloads/MWR-WE11N+SUBMITTAL_102016A.pdf`
- `reference/samsung/hvac-downloads/MWR-WE13+SUBMITTAL_10102018.pdf`
- `reference/samsung/hvac-downloads/MWR-WH02+Standard+Wired+Controller+SUBMITTAL_09202018.pdf`
- `reference/samsung/hvac-downloads/MIM-A00UN_Installation+Manual_DB68-08843A-00_GB_L02_ENGLISH_191209.pdf`
- `reference/samsung/hvac-downloads/MRW-TA_MRW-TAU_Inst+Manual_31156A-3_110930_KO_EN_ZH.pdf`
- `reference/samsung/hvac-downloads/IN485SAM001R000+User+Manual+v1.0.0+en.pdf`

Supplemental official source outside the downloaded corpus:

- [Samsung MWR-SH11N support page](https://www.samsung.com/mx/support/model/MWR-SH11N/),
  installation manual `SSEC_MWR-SH11N_IM_DB68-08073A-00_EN_20181022.pdf`

Repository search reviewed relevant issues including #49, #69, #130, #338, #362,
and #368; discussions #56, #78, #82, #261, and #265; and pull requests #112 and
#315. None supplies Samsung documentation that overrides the hardware compatibility
matrix above.
