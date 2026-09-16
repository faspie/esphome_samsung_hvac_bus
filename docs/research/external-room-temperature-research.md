# External room-temperature investigation

## Official Samsung communication architecture

The repository manuals now provide a primary-source architectural baseline. See the
full comparative analysis in [Samsung bus architecture](samsung-bus-architecture.md).

- **Documented:** WH00 connects on COM2/F3-F4. Samsung separately labels indoor-
  outdoor F1/F2 as COM1. H03 is an official central client on F1/F2, not COM2.
- **Documented:** WH00 SW5 selects the indoor or controller sensor “for the indoor
  unit control”; SW6 selects their average. An indoor unit that lacks support ignores
  both options and uses its own sensor.
- **Strong inference:** the WH00 temperature crosses COM2 or otherwise influences an
  indoor-unit-owned effective control value. It is not merely a private display value.
- **Unknown:** the manuals never say whether F1/F2 exposes physical ROOM-TH, raw
  controller temperature, or the selected/averaged effective temperature. Cmd20
  provenance therefore remains experimental.
- **Documented:** H03 automatically searches for devices, supports up to 16 indoor
  units, and requires the indoor central-control option. It does not document the
  discovery, polling, broadcast, or registration frames.

The revised model is `WH00 sensor/correction -> COM2 -> indoor-supported selection
or averaging -> indoor control`, with Cmd20 independently capable of exposing either
physical or effective temperature. The smallest decisive experiment is a receive-only
F1/F2 capture with indoor and WH00 sensors deliberately separated, changing only SW5
and then SW6. This makes the WH00 experiment **more useful**: it tests a Samsung-
documented control input rather than an assumed feature.

## Scope and decision

Test system: Samsung AR09MXPDAWKNEU indoor unit, AR09MXPDAWKXEU outdoor
unit, NonNASA F1/F2 bus at 9600 8E1, indoor address `0x00`, outdoor address
`0xC8`.

Physical inspection has now identified the unit's CN32 option interface. The shortest
responsible path is to obtain an assembly-level Samsung compatibility confirmation
before buying, then test only with official hardware and passive captures. No
speculative protocol write is justified.

## Evidence reassessment

| Question | Current classification | What the evidence establishes | Experimental gap |
|---|---|---|---|
| NonNASA Cmd20 `room_temp` | Strongly supported | In captures, byte 5 of indoor-to-outdoor Cmd20 behaves as an independently changing indoor room measurement. The decoder publishes it. | Whether it changes to the wired-controller value after Samsung selects a remote source. |
| Writable over F1/F2 | Unknown | B0 byte 5 contains a temperature-shaped value, but current code copies the last Cmd20 value to preserve state during normal control. There is no paired capture proving injection or control-loop use. | A passive comparison with official hardware, or a later deliberately controlled write after its semantics are known. |
| Temperature-source selection | Proven for other Samsung controller/product families; unknown for this unit | Samsung wired-controller manuals expose Indoor/Wired Remote Controller selection, and some controllers also permit averaging. Upstream Discussion #261 asks for captures while toggling this option. | Whether AR09MXPDAWKNEU exposes/accepts the option, and which bus packet carries it. |
| MIM-A00 compatibility | Probable, not model-level confirmed | MIM-A00 is RAC sub-PBA `DB93-11412A` with harness `DB93-11405A`; the actual unit diagram explicitly shows 14-pin CN32 FJM/NASA to OPTION PBA. | A Samsung mapping from this exact model/DB92 assembly to those option parts, then a passive official-hardware test. |
| CN32 / indoor PCB | Confirmed physically | Actual board is DB41-01221A / 121109-94657-10; unit wiring diagram identifies CN32 as the 14-pin FJM/NASA OPTION-PBA port. | Exact DB92 assembly suffix and its accessory bill of materials. |
| F3/F4 wired-controller support | Architecture strongly supported; operation untested | MIM-A00 creates a separate powered 12 V/COM2 remote-controller bus, not the indoor-outdoor F1/F2 tap. | Confirm DB93-11405A mapping and passively characterize the working official chain. |
| Controller-integrated sensor | Proven capability, model compatibility unknown | MWR-WH00/WS00 documentation explicitly selects indoor sensor, controller sensor, or average. MWR-WE13 is documented as NonNASA with a built-in room sensor. Newer MWR-WG00* controllers also support sensor selection but are primarily documented for later NASA equipment. | Which controller generation is accepted through this unit's MIM-A00 path. |
| External analog sensor | CN43 ROOM-TH confirmed; accessory compatibility unknown | The unit diagram confirms a 10 kOhm ROOM-TH circuit. MRW-TA/ARW-TA uses an adapter and K1 OFF, with a software-support warning. | A Samsung model/PCB compatibility record, correct adapter, switch support, and documented curve/method. |

The current best hypothesis is that this RAC generation, if it supports an official
remote electronic temperature, does so through a MIM-A00 sub-PBA on CN32 and a
compatible NonNASA wired controller. The controller supplies its own temperature on
the separate remote-controller bus; the indoor unit then reports the selected control
temperature in Cmd20 on F1/F2. The alternative official path is analog substitution at
the room-thermistor connector, not electronic injection on F1/F2.

## Physical PCB evidence and CN32 compatibility

### Exact physical findings

The opened **AR09MXPDAWKNEU** provides unit-specific primary evidence: the indoor
main PCB is marked `DB41-01221A`, `121109-94657-10`, and `14.12.10`. The unit's own
wiring diagram shows white **CN32**, 14 pins, labelled **FJM / NASA**, connected to
an optional **OPTION PBA**. It separately shows white **CN43** carrying `ROOM-TH`,
`INDOOR MID PIPE-TH`, `INDOOR IN PIPE-TH`, and `INDOOR OUT PIPE-TH`, with 10 kOhm
thermistor markings. This confirms both an intended option interface and the normal
analog room-temperature input. It does not itself name the option-PBA assembly or
prove controller acceptance by this firmware.

`DB41-01221A` is a raw PCB identifier, not a unique configured service assembly. A
parts catalog describes it as the 98.5 x 120 mm two-layer indoor main PCB; a
photographed spare combines the same DB41 and `121109-94657-10` markings with
`DB92-02873C`, while other sellers call it `DB92-02873F`. Thus the DB41 board was
used in multiple DB92 assemblies/options. The earlier `DB92-02877A` search result is
contradictory because several catalogs describe that number as a **display**
assembly. A bare-board match cannot replace the exact DB92 suffix, MICOM/EEPROM
option, or model-level parts record.

### CN32 option-PBA identification

Samsung's MIM-A00 installation sheet identifies the RAC sub-PBA as
**`DB93-11412A`**, the RAC-main-to-sub harness as **`DB93-11405A`**, and four wire
joints as **`DB96-90020A`**. It shows the sub-PBA providing `12V` and `COM2` to a
wired controller. Period Samsung RAC installation manuals repeat those exact codes.
A Samsung HVAC RAC controller-kit submittal says DB93-11412A is required for
Whisper, Pearl, Wind Free, Quantum, and FJM Whisper wall units, and explicitly lists
MWR-WH00/WH02, MWR-WE10, and MWR-WE13-family controllers.

This is a strong functional and generation match to this unit's 14-pin
`CN32 FJM/NASA -> OPTION PBA` drawing, not connector geometry alone. The
unit-specific label, Samsung's period RAC documentation, and the documented
main/sub-harness architecture agree. No Samsung document found, however, prints
**AR09MXPDAWKNEU + MIM-A00** on the same compatibility line or maps its exact DB92
assembly to DB93-11412A. MIM-A00 is therefore **probable, not confirmed**.

Do not confuse this with **MIM-A00A** (documented for older Max RAC), later
**MIM-A00N/MIM-A00UN** kits, or MIM-B14 (an external-contact module that can attach
to the RAC sub-PBA). Do not buy a loose DB93-11412A without DB93-11405A.

### Compatibility matrix

| Hardware | Generation / sensor | Source-selection behavior | Compatibility evidence | Confidence |
|---|---|---|---|---|
| MIM-A00 / `DB93-11412A` | Period RAC/FJM bridge; 12 V + COM2 | Transports wired-controller data to RAC main PCB | Exact Samsung assembly/harness docs plus unit-specific CN32 purpose; no exact-model line | **Probable (high-medium)** |
| `DB93-11405A` harness | RAC main-to-sub | Required main-board link | Repeated with DB93-11412A in Samsung literature | **High for MIM-A00; medium for this DB92 variant** |
| MWR-WH00 | NonNASA-era; built-in sensor | DIP SW5 selects indoor/controller; SW6 enables average | Samsung service manual and DB93-11412A kit list | **High for chain; medium for exact unit** |
| MWR-WS00 | NonNASA-era; built-in sensor | Same documented SW5/SW6 selection and average | Joint WH00/WS00 service manual; absent from later RAC kit list found | **Medium** |
| MWR-WE10 | Explicitly NonNASA; built-in sensor | Installer menu selects indoor/controller and average; compensation is separate | Samsung protocol-generation table and DB93-11412A kit/list | **High for chain; medium for exact unit** |
| MWR-WE11 / WE11N | WE11N is NASA in Samsung comparison material | Family has sensor settings, but suffix/protocol matters | No DB93-11412A RAC evidence found | **Low; do not buy** |
| MWR-WE13 / WE13U | Listed for DB93-11412A; built-in sensor | Internal sensing/source selection documented for family | RAC kit explicitly lists WE13/WE13U | **Medium-high for listed non-N suffixes** |
| MWR-WE13N | NASA `N` generation; built-in sensor | Temperature functions documented | Wrong generation unless specifically authorized | **Low; do not buy** |
| MRW-TA / ARW-TA | Passive external thermistor | Analog replacement/routing, not digital averaging | Official adapter/K1 instructions, but no DB41/model mapping | **Possible only** |

**MWR-WH00 is the best experimental controller**: it is period-correct, explicitly
listed with DB93-11412A, contains a room sensor, and exposes source and average as
physical DIP switches. MWR-WE10 is an equally credible, more diagnostic-rich
alternative. MWR-WE13/WE13U is a documented later candidate; avoid `N`-suffixed
NASA versions without exact Samsung authorization.

### External-temperature behavior and CN43 fallback

For MWR-WH00/WS00, Samsung documents SW5 OFF = indoor sensor, SW5 ON = controller
sensor, and SW6 ON = average indoor and controller sensors. MWR-WE10 installer menu
1/submenu 2 likewise selects indoor or wired-controller sensing and separately
enables averaging; room-temperature compensation is a different setting. Samsung
therefore supports both **replacement and averaging** in this NonNASA controller
generation. Whether AR09MXPDAWK firmware honors every choice remains experimental.

CN43 confirms the analog fallback at block-diagram level, but not accessory
compatibility. The MRW-TA manual requires its supplied 2P/4P adapter, connection of
the existing thermistor as illustrated, indoor-PCB K1 OFF, and warns that some
models require a software upgrade. No source found names DB41-01221A or this model,
and the manual does not publish a full curve proving an arbitrary 10 kOhm NTC
equivalent. Neither MRW-TA/ARW-TA nor a home-made substitution is currently safe to
recommend.

### Protocol implications and upstream captures

Confirmed locally: indoor-to-outdoor NonNASA Cmd20 byte 5 behaves as `room_temp`.
Confirmed by Samsung documentation: the option PBA creates a separate powered COM2
wired-controller interface and compatible NonNASA controllers can select their own
sensor or an average. The following remains a **hypothesis**:

`wired-controller temperature -> DB93-11412A option PBA -> indoor controller ->`
`selected/averaged control temperature -> NonNASA Cmd20 room_temp`.

The most valuable upstream evidence is synchronized, receive-only raw capture of
both interfaces (or at minimum F1/F2), with timestamps and one variable changed at a
time: baseline on indoor sensor; select controller sensor; warm/cool only the
controller; enable average; restore indoor sensing. Record independent temperatures,
Cmd20, operating state, and exact switch/menu state. Also capture boot/discovery,
attach/detach, and selection changes. This can establish generic NonNASA semantics
without custom writes or a model-specific hack.

### Contradictions, purchase boundary, and decision

- DB41-01221A appears under multiple DB92-02873x assemblies; sellers also conflate
  raw, main, sub, and display boards. Assembly-level evidence is required.
- “FJM/NASA” appears on a unit observed as NonNASA on F1/F2. It names the option
  architecture, not necessarily the controller-side protocol and not permission to
  use an `N` controller.
- Later US material includes WE13/WE13U, while period European catalogs emphasize
  WH00 and WE10. Regional suffixes must not be collapsed.
- MRW-TA is broadly cataloged for DVM/CAC and later RAC products, but no exact
  DB41/model record was found.

Conditional recommended chain: **CN32 -> DB93-11405A -> DB93-11412A (MIM-A00 RAC
sub-PBA) -> MWR-WH00**. Seek a complete kit or exact codes. Do **not** buy MIM-A00A,
MIM-A00N/UN, MWR-WE11N, MWR-WE13N, a geometry-matched generic harness, or MRW-TA
for this experiment.

1. **MIM-A00:** **probable**, substantially strengthened but not model-level confirmed.
2. **Option PBA/harness:** seek `DB93-11412A` plus `DB93-11405A` (and kit wire joints
   `DB96-90020A` where required).
3. **Best controller:** `MWR-WH00`; `MWR-WE10` is the diagnostic-rich alternative.
4. **Safe purchase now?** Not as guaranteed-compatible hardware. It is defensible
   only with returns or exact Samsung confirmation.
5. **Single missing fact:** a Samsung record mapping **AR09MXPDAWKNEU (or its exact
   DB92 main assembly) CN32 to DB93-11412A / DB93-11405A**.
6. **First controlled experiment:** install the official chain de-energized, use no
   custom writes, passively capture baseline Cmd20, change only WH00 SW5 to controller
   sensing, perturb only the WH00 temperature, observe Cmd20 and compressor behavior,
   then separately test SW6 averaging and restore defaults.

## Final pre-purchase compatibility verification

The final focused search found no grade-A Samsung document that names
`AR09MXPDAWKNEU` and MIM-A00/DB93-11412A together. It did find a substantially
stronger assembly-level chain:

1. A European model-to-part catalog maps the exact indoor model
   **AR09MXPDAWKNEU** to **DB92-02873F** as the original PCB, while separately
   listing DB92-02877A as the electronic/display module (**D**).
2. A Samsung service manual identifies **DB92-02873F** as the indoor main assembly,
   identifies its raw PCB as **DB41-01221A**, and shows its 14-pin CN32
   FJM/NASA interface (**C**, same configured PCB/option architecture).
3. Samsung parts/distributor records place DB92-02873F in many A3050-generation
   indoor units, including AR09KSWSPWKNCV/AR09KSWSJWKNCV and European M-series
   units (**D**). This confirms that DB41-01221A is not the assembly number and that
   DB92-02873F is the relevant configured-main-board family.
4. Samsung's discontinued Smart Whisper/Max Heat product material offers the
   AR-WRP/AR-WRP2 or AR-WRS wired-controller option for AR09KSWSPWKNCV, a model
   using this DB92 assembly (**B**, documented same product/PCB family).
5. The Samsung AR-WRP2 submittal defines that option as **DB93-11412A** plus
   **DB93-11405A** and lists MWR-WH00 and MWR-WE10 among supported controllers
   (**B/C**). The period MIM-A00 installation sheet independently gives the same
   option-PBA and harness codes (**C**).

| Source and exact contribution | Grade |
|---|---|
| [Samsung support: AR09MXPDAWKN manuals and exact marketed model](https://www.samsung.com/nl/support/model/AR09MXPDAWKNEU/) — establishes the exact model and 2017 Better R-32 family, but does not list wired accessories | **A for identity; no compatibility claim** |
| [Exact-model parts catalog](https://www.sos-ricambi.it/ricambi-climatizzatori-condizionatori/samsung/AR09MXPDAWKNEU/) — AR09MXPDAWKNEU lists DB92-02873F as original PCB and DB92-02877A separately | **D** |
| [Samsung DB92-02873F service manual](https://s3.amazonaws.com/samsung-files/Tech_Files/RAC/Quantum_AR_KSFPDWQNCV/Service_Manual/Service_Manual_AR0%20KSWSPWKNCV%20MAX%20HEAT%20RAC_AR0%20KSFPDWQNCV%20GENESIS_V1.0_0507.pdf) — DB92-02873F contains DB41-01221A and the CN32 architecture | **C** |
| [DB92-02873F model cross-reference](https://encompass.com/item/10672305/Samsung/DB92-02873F/) — identifies the part as a main PCB and lists AR09KSWSP/KSWSJ family models | **D** |
| [Samsung discontinued Smart Whisper/Max Heat page](https://www.samsunghvac.com/Discontinued-Single-Zone-Wall/smart-whisper-MH) — offers AR-WRP2 for AR09KSWSPWKNCV | **B** |
| [Samsung AR-WRP2 submittal](https://cdn.rfwel.com/media/public/product/refdoc/AR-WRP2.pdf) — kit uses DB93-11412A and DB93-11405A and supports MWR-WH00 and MWR-WE10 | **B/C** |
| [Samsung MIM-A00 installation sheet](https://www.manua.ls/samsung/mim-a00/manual) — independently names DB93-11412A, DB93-11405A and 12 V/COM2 wiring | **C** |
| [Photographed DB41-01221A / DB92-02873C spare](https://www.murciaelectronica.com/producto/placa-electronica-aire-acondicionado-db41-01221a-121109-94657-10-db92-02873-c-alf-06db9202873c620af473148/) — useful revision evidence only; it cannot override the exact-model DB92-02873F listing | **E** |

Accessory compatibility appears to have been published primarily at RAC product-
family/kit level rather than in each European indoor model's consumer manual. The
combination of the exact-model DB92 mapping, the Samsung DB92-to-DB41 service data,
the actual unit's CN32 label, and the documented wired kit on other DB92-02873F
models is stronger than connector fit. The missing direct A-grade line prevents the
word “confirmed,” but further public searching is unlikely to improve the result.

Final classifications:

| Item | Decision | Reason |
|---|---|---|
| DB93-11412A / MIM-A00 | **VERY HIGH PROBABILITY** | Exact model maps to DB92-02873F; same assembly architecture and family are documented for the option kit |
| DB93-11405A harness | **VERY HIGH PROBABILITY** | Samsung specifies it with DB93-11412A, and the actual CN32 plus DB92 documentation match that main/sub architecture |
| MWR-WH00 | **VERY HIGH PROBABILITY** | Period-correct NonNASA controller, explicitly supported by the DB93-11412A RAC kit, with unambiguous DIP sensor selection |
| MWR-WE10 | **VERY HIGH PROBABILITY** | Explicitly NonNASA and supported by the same RAC kit; slightly less convenient for the first controlled source-selection test |

**Purchase recommendation: BUY ONLY IF RETURNABLE.** The assembly-level evidence is
now strong enough to justify buying genuine `DB93-11412A` + `DB93-11405A` for a
controlled experiment, but the absent exact-model Samsung accessory line leaves a
firmware/option-code risk that a return policy appropriately covers. Used genuine
hardware with return rights is reasonable. MWR-WH00 remains the best first
controller because its SW5/SW6 states make the experiment reproducible.

Avoid `MIM-A00A`, `MIM-A00N`, `MIM-A00UN`, `DB93-11412A` without the genuine
`DB93-11405A` harness, `MWR-WE11N`, `MWR-WE13N`, and generic 14-pin harnesses.
Confirm that a used listing shows the complete, unchanged suffix; do not accept
“compatible with” replacements lacking Samsung labels.

If the genuine DB93-11405A mechanically fits the documented CN32 but firmware does
not support the option, the expected outcome is no discovery/control or a controller
communication error, not damage. Electrical risk is low when all parts are genuine,
unmodified, connected with mains isolated, and installed exactly as documented.
The maximum realistic failure from an unrecognized regional/revision pinout is
misapplied 12 V/ground or a supply on a signal pin, potentially damaging the option
PBA, wired controller, or the indoor main-board interface. That low-probability but
material consequence is why connector fit alone is insufficient and why no generic
harness, powered probing, or live reconnection is acceptable.

## Official Samsung paths

### A. Controller-integrated room sensor

Candidate chain:

1. Indoor main PCB with populated and supported CN32/FJM-NASA interface.
2. MIM-A00 RAC sub-PBA, Samsung assembly `DB93-11412A`.
3. Main-to-sub harness `DB93-11405A` (the exact harness must match the indoor PCB).
4. Compatible powered COM2 wired controller.
5. Controller option set to use the wired-controller room sensor (or, for controllers
   that expose it, the indoor/controller average).

Compatibility confidence for AR09MXPDAWKNEU:

- MIM-A00: **high-medium / probable** after inspection. CN32 purpose and architecture
  fit, but no model-specific Samsung compatibility line was found.
- MWR-WH00: **medium for the exact unit, high for the proposed chain**. MWR-WS00 is
  **medium**. These are period-appropriate controllers
  whose service manual explicitly documents their integral temperature source and
  average mode, but acceptance by this indoor firmware is unproven.
- MWR-WE13/WE13U: **medium**. The DB93-11412A kit document lists them, but no exact
  AR09MXPDAWKNEU statement was found; do not substitute MWR-WE13N.
- MWR-WG00JN/UN and similar current controllers: **low**. Their sensor-selection
  function is well documented, but their published compatibility targets later NASA
  product families; do not buy one for this test without Samsung confirmation.

The option wording varies by controller. Relevant documented choices include
`Temperature sensor selection: Indoor / Wired remote controller`; MWR-WH00/WS00 uses
a DIP option for indoor versus controller sensor and another for averaging.

### B. Separate analog remote sensor

Samsung `MRW-TA` / `ARW-TA` is an external room thermistor accessory. It connects at
the indoor PCB temperature-sensor input through the supplied adapter, retains the
existing sensor where the adapter requires it, and requires K1 OFF on supported
boards. This path is analog: it changes what the indoor sensor circuit measures and
does not supply a protocol value.

Compatibility with AR09MXPDAWKNEU remains **low/possible after inspection**. CN43
and its 10 kOhm ROOM-TH input are confirmed, but the MRW-TA manual does not list this
RAC. Adapter routing, thermistor curve, K1 presence, and firmware support must all be
verified. Never connect it merely because the plug can be made to fit.

### C. Electronically supplied temperature

An electronic value may be sent by a wired controller or gateway on the dedicated
remote-controller interface. Intesis documentation and Samsung controllers establish
this architecture on supported systems. It does **not** prove a direct F1/F2 NonNASA
write for this unit. NASA message `0x4203` reports from Discussion #261 concern newer
NASA equipment and do not transfer to this fixed-layout NonNASA protocol.

## One-opening inspection checklist

Disconnect mains power at the isolator/breaker, verify the unit is de-energized, and
wait as required by the service manual. Do not move plugs with power applied. Take
overlapping, high-resolution photographs with enough context to relocate every item:

1. Indoor-unit rating label and complete model/revision/serial area.
2. Whole electrical compartment before anything is moved, including terminal block,
   F1/F2 wiring, cable routing, display/Wi-Fi/daughterboards, and every unused lead.
3. Whole main PCB perpendicular to the board, sharp enough to read all silkscreen.
4. PCB barcode/parts label and every printed or stickered number, especially
   `DB92-...`, PCB revision, firmware/MICOM, EEPROM and option-code markings.
5. CN32 area from above and obliquely: label, pin count, whether the header is fitted,
   nearby components, pin-1 mark, keyed shape, and any parked harness.
6. CN21 communication connector and the wire colors/destination. Record whether it is
   the link to the F1/F2 terminal block.
7. CN43 temperature-sensor connector: label, pin count, wire colors, connector key,
   and the complete route to room and evaporator sensors. Do not unplug it.
8. Every connector around CN32, plus any connector labelled CN31, CN51, CN81,
   FJM, NASA, SUB, WIRE REMOCON, COM2, 12V, or similar. CN31 is often download,
   not an accessory interface; photograph rather than assume.
9. Any CN32-adjacent unpopulated footprints and missing protection/transceiver parts,
   not just the plastic header.
10. All DIP/slide switches and jumpers, especially K1-K4, with their present positions
    and surrounding legend. Do not change them.
11. Both sides and labels of any daughterboard, Wi-Fi board, or unused accessory
    harness, including its mating connector on the main PCB.
12. A ruler/reference next to candidate connectors and close-ups showing pitch and
    latch geometry.

Also write down which connector was populated before opening and whether the installed
ESPHome adapter is only attached at F1/F2. Do not rely on memory when reassembling.

## Experimental routes

| Route | Required hardware | Complexity / electrical risk | Protocol risk | Information gain and likelihood | Generic upstream potential |
|---|---|---|---|---|---|
| A - official MIM-A00 + wired controller | Confirmed-compatible MIM-A00 (`DB93-11412A`), correct `DB93-11405A` or model-specific harness, compatible sensor-equipped controller, cable | Medium; low if installed exactly to Samsung instructions, but wrong harness/pinout can damage powered interfaces | Low when only official controls are used | Highest direct answer if compatible: select controller sensor, thermally perturb it, and observe control/Cmd20 | High: passive captures could define source selection and remote-temperature behavior generically for NonNASA wired-controller systems |
| B - passive wired-interface sniff | Route A hardware plus high-impedance, isolated differential/logic capture hardware suitable for the measured interface; never assume RS-485 voltage/polarity | High; medium until voltage and physical layer are measured | Very low while genuinely passive | Highest protocol insight: identifies sender, cadence, value, validity and selection traffic; good likelihood only after Route A works | Highest, because it can support evidence-based generic protocol work |
| C - existing F1/F2 observation | Existing Atom Lite/RS485 setup, raw receive logging; optionally an independent room thermometer | Low; low when receive-only or current proven controller behavior is retained | Low passive; unacceptable for speculative injection | Cheap but cannot create a source-selection event by itself. Useful during Route A to see whether Cmd20 follows the remote value | Medium. It can establish observable NonNASA state, but direct write support still requires separate proof |

Passive observation precedes active injection in all routes. If official hardware later
works, capture both interfaces simultaneously if practical: 60 seconds baseline,
change only the documented temperature-source option, 60 seconds, warm/cool only the
controller sensor by several degrees without affecting the indoor intake, 5 minutes,
then restore the setting and capture another 60 seconds. Preserve raw, timestamped
frames rather than decoded logs alone.

## Single next action

**Obtain a Samsung parts/accessory record mapping the exact AR09MXPDAWKNEU DB92
main assembly to DB93-11412A and DB93-11405A. Buy nothing non-returnable yet.**

Physical inspection has resolved board presence and connector purpose. The remaining
branch point is assembly/firmware compatibility, which connector geometry cannot
resolve; the current F1/F2 setup already answers everything it can without an
official external-source event.

Confirmation of the main hypothesis would be an actual, fully populated CN32/FJM-NASA
interface matching the MIM-A00 harness architecture, preferably with model-specific
option or accessory markings. It would be strengthened later if a compatible wired
controller can select its own sensor and Cmd20 room temperature follows that sensor
instead of the intake thermistor.

The hypothesis would be falsified for this unit by a PCB with no CN32/accessory
interface, an unpopulated interface missing its active circuitry, or Samsung service
information showing that the installed PCB/firmware does not support MIM-A00. That
would shift the shortest official experiment to the analog sensor input, subject to
exact MRW-TA compatibility.

## Evidence obtained from official Samsung HVAC Downloads

### Search coverage and method

The live [Samsung HVAC Downloads](https://www.samsunghvac.com/downloads) repository
was searched on 2026-07-30 before revising the conclusions above. The search was not
limited to AR09MXPDAWK. It covered the complete Controls hierarchy (NASA and
NonNASA individual and central control, wired/simple/touch controllers, DMS,
BACnet, LonWorks, Modbus, Intesis, MIM modules, communication adapters, external
temperature sensors and service tools), plus Software, Service Guides and Service
Bulletins. The live Controls crawl visited 104 product pages, enumerated 379 unique
official files, and selected 211 English or multilingual PDFs using broad
controller, bus, gateway, addressing, network, service and temperature terms.
Software and Service searches added 35 candidates, including both S-NET generations
and current communication/address service guides. After deduplication the expanded
local corpus contains 243 PDFs; 124 contain at least one high-value search phrase.

Every candidate PDF was downloaded and converted to searchable text. Search terms
included all terms in the research requirement plus COM1, COM2, F1/F2, F3/F4,
tracking, scan, main/sub and average temperature. Product submittals were retained
because several contain clearer bus-topology diagrams than the corresponding user
manuals. Non-English duplicates were excluded when an English or multilingual
edition of the same revision was present. Executables and driver packages were
cataloged but not run; the S-NET manuals, rather than the software binaries, were
inspected for behavioral evidence.

### High-relevance evidence

| Document title | Publication / revision | Relevance | Key findings | Confidence |
|---|---|---|---|---|
| MWR-WE10 Premium Wired Controller Installation Manual | DB98-32811A-10, 2020-09-29 | NonNASA premium wired controller | Tracking begins automatically at power-up; manual retracking resets the system; the display reports discovered IDU/ERV count. It supports group control, selects indoor-unit versus wired-controller temperature, and separately enables averaging. | High for supported WE10 systems; not a packet map. |
| MWR-SH00 Simple Wired Controller Installation Manual | DB98-28133A-05, 2020-09-28 | NonNASA simple controller | Defines main/sub controller DIP setting, group control, controller-to-IDU and main-to-sub communication errors, packet error, and a distinct tracking error. | High for controller lifecycle; no temperature-source function found in this simpler model. |
| MWR-SH10N Simple Touch Controller Installation Manual | DB68-05567A-04, 2020-11-09 | NASA simple touch controller | Automatic tracking at power-up; retracking resets; discovery may take about three minutes; communication loss is declared after more than three minutes. Explicit indoor/controller sensor selection and optional average temperature. | High for NASA controller behavior. |
| MWR-WG00JN/UN Wired Controller Service Manual | AC-00241E ver. 2.0, 2020-10-14 | Later NASA advanced controller | Independently confirms IDU/controller temperature-source selection and controller service data on later equipment. | High for capability, medium for transport ownership. |
| MWR-WH00 Standard Wired Controller Installation Manual | DB98-31218A-07, 2020-09-29 | Period NonNASA controller closest to proposed experiment | COM2/F3-F4 controller topology; main/sub roles; IDU versus controller sensor selection and average-temperature option. | High for WH00-supported systems; exact AR09 compatibility remains unproved. |
| DMS 2.5 Gateway Installation and User Manual | DB68-08225A-02, 2021-04-05 | Central discovery, addressing and protocol generations | Defines tracking as finding devices and making them recognize DMS; tracking is mandatory before control. Per-channel communication mode must match attached devices; NEW and conventional systems cannot share the same channel. Up to 30 minutes is allowed for a large scan. NEW mode assigns virtual On/Off-controller addresses. | High for DMS behavior; no bus-frame fields. |
| DMS 2 Installation Manual | DB68-03718A, 2013-03-13 | Earlier independent DMS generation | Substantially agrees with DMS 2.5: explicit tracking, per-channel NEW/IM modes, device discovery, virtual controller addressing and prohibition on mixing generations. | High; partly overlapping product lineage. |
| DMS 2.5 BACnet/LonWorks User Manual | DB68-06098A-12 | BMS gateway object model | Exposes centralized HVAC objects after Samsung-side tracking and distinguishes gateway/network configuration from Samsung-device discovery. | High for architecture, low for NASA packet semantics. |
| S-NET Pro 2 Basic User Manual | revision not stated; live NASA software download | NASA commissioning tool | Official repository classifies S-NET Pro 2 as the NASA service tool and pairs it with the MIM-C02N/C02UN converter. | High for generation/tool pairing; basic manual contains no NASA frame definition. |
| S-NET Pro Basic User Manual | revision not stated; live NonNASA software download | NonNASA commissioning tool | Official repository separately classifies legacy S-NET Pro as NonNASA, directly confirming that the two service-tool families must not be conflated. | High for protocol-generation classification; no frame definition. |
| MIM-C02N / MIM-C02UN Communication Converter Manual | SOL018-00 / DB68 family, 2023-01-30 | Service/commissioning interface | Documents the official RS485 communication converter used with S-NET Pro 2 and its physical connection context. | High for hardware role, low for packet meaning. |
| MIM-N01 Interface Module Installation Manual | DB68-03722A-07, 2016-04-25 | Old/new communication bridge | Explicitly treats old-to-new and new-to-old communication as a translation problem, reinforcing that NASA and conventional traffic are distinct families rather than interchangeable labels. | High for architectural separation; no translation table. |
| E101/C101 and E102/C102 Communication Error Service Guides | revision 2025-02-26 | Current physical-bus diagnostics | For RAC/CAC/FJM and DVM families, F1/F2 is polarity-sensitive; Samsung specifies shielded 16/2 cable and a disconnected-bus DC diagnostic range of 0.1-0.9 V. | High for service diagnostics; not sufficient to identify the physical-layer encoding. |
| E108/C108 Duplicate Device Address Service Guide | revision 2025-03-03 | Addressing and central topology | Requires unique MCU addresses and distinguishes F1/F2 indoor communication, R1/R2 centralized-controller communication, and OF1/OF2 main-to-sub outdoor communication. | High for topology; applies to the listed DVM architecture, not necessarily RAC addressing. |
| E121/C121 Indoor Room Thermistor Service Guide | revision 2025-02-05 | Sensor identity | Defines the indoor room sensor as the return-air thermistor connected to the indoor PCB, distinct from pipe and discharge sensors. | High. |
| MRW-TA / MRW-TAU External Temperature Sensor manuals | 31156A-3 (2011-09-30) and DB68-12294A-00 (2023-02-01) | Analog external sensor path | Both generations describe an analog indoor-PCB sensor accessory with adapter/switch/model constraints; neither describes a bus temperature injection. | High for supported products. |
| IN770SAM user manual | v1.0.3, 2023-07-20 | NASA gateway scan/poll/cache model | Scans configured NASA devices and polls/caches their variables; exposes ambient/control values to BACnet, Modbus and KNX. | High for gateway behavior, medium for Samsung-side semantics because Intesis is the gateway vendor. |
| INMBSSAM001R100 user manual | r1.2, 2019-04 | Single-IDU NASA external-reference evidence | Separates control reference, return-air measurement, real setpoint and writable external reference. The external value is sent toward the remote-controller bus and requires Samsung-side source selection. | High for this gateway; third-party observation, not a Samsung packet specification. |
| CL-MC03/CL-IM06 Modbus register and installation documents | register maps 2016-09-27; installation revision 2020-11-17 | Read/write asymmetry | Read map exposes room temperature; write map omits it while allowing setpoint and discharge-related writes. This contradicts any claim that every gateway-visible room value is generically writable. | High for this discontinued interface only. |

### Explicit discrepancies and limits

- **Wired-controller bus naming differs by generation.** WH00/WE10-era NonNASA
  documents separate indoor/outdoor COM1 from controller COM2/F3-F4. NASA
  SH00N/SH10N submittals instead draw wired controllers in group-control examples on
  F1/F2 and call it main-system communication. These are not normalized into one
  topology; the safest interpretation is generation/product-specific wiring.
- **External temperature write capability differs by gateway.** The NASA
  INMBSSAM001R100 exposes a writable external reference, while the discontinued
  CL-MC03 register set exposes room temperature as read-only. This is a product and
  protocol difference, not evidence that either behavior transfers to NonNASA Cmd20.
- **Discovery time differs by client and scale.** A local wired controller reports
  roughly three minutes for initial tracking; DMS 2.5 allows up to 30 minutes on a
  large installation. Neither number is a packet timeout suitable for this library.
- **“New communication” and NASA are closely associated but not interchangeable in
  every sentence.** Samsung's DMS manual prohibits mixing NEW and conventional
  devices on a channel, while the catalog explicitly labels S-NET Pro 2 as NASA and
  S-NET Pro as NonNASA. No document supplies a byte-level translator.
- **No official download defines a NASA or NonNASA frame layout.** None of the 243
  inspected PDFs assigns NonNASA commands, byte offsets, checksum rules, sender
  addresses, Cmd20 provenance, or NASA message IDs. Those conclusions must remain
  capture-derived.

### Cross-reference to captured traffic

Official tracking/discovery evidence makes startup and rescan captures scientifically
valuable, but it does not identify any observed frame by itself. The existing
NonNASA captures show fixed 14-byte traffic between `0x00` and `0xC8`; no Samsung
download maps DMS virtual controller addresses, wired-controller main/sub roles, or
NASA group-control addressing onto `0x00`, `0xC8`, `0xD0`, `0xAD`, or `0xF0`.
Likewise, the official return-air definition strengthens the interpretation of Cmd20
byte 5 as room-like, but does not resolve raw ROOM-TH versus selected/averaged control
reference. The controlled WH00 capture remains the smallest decisive experiment.

The upstream issue, discussion and pull-request search did not provide missing
official field semantics. Discussion #261 remains the directly relevant request for
source-selection captures. Issue #362 documents a current NonNASA controller-
registration loop on another model, and merged PR #363 addresses NonNASA bus timing;
both reinforce the need to capture startup/tracking and respect bus timing, but
neither maps a temperature byte or authorizes external-temperature writes. No open or
merged pull request found implements generic external room-temperature injection.

## Sources

- Local evidence: [`protocol-inventory.md`](../../docs_src/wiki/non_nasa/protocol-inventory.md),
  `captures/non_nasa/ar09mxpdawk/2026-07-16/`, and the current NonNASA implementation.
- [Upstream Discussion #261](https://github.com/omerfaruk-aran/esphome_samsung_hvac_bus/discussions/261)
  (source-selection capture request and NASA-only reports).
- [Samsung support page for AR09MXPDAWKNEU](https://www.samsung.com/nl/support/model/AR09MXPDAWKNEU/)
  (exact model and 2017 manuals).
- [Samsung MIM-A00 installation guide](https://manualzz.com/doc/49985070/samsung-mim-a00-installasjonsguide)
  (sub-PBA, assembly/harness and 12 V/COM2 wiring).
- [DB41-01221A / DB92-02873C photographed spare](https://www.murciaelectronica.com/producto/placa-electronica-aire-acondicionado-db41-01221a-121109-94657-10-db92-02873-c-alf-06db9202873c620af473148/)
  (same raw-PCB and manufacturing markings under one DB92 assembly; reseller
  evidence, not a Samsung compatibility authority).
- [Samsung AR-WRP2 RAC controller-kit submittal](https://cdn.rfwel.com/media/public/product/refdoc/AR-WRP2.pdf)
  (DB93-11412A, DB93-11405A, compatible RAC families and controller models).
- [Samsung 2013/2014 system-air-conditioner catalog](https://www.flux.rs/pdf/AR7000.pdf)
  (period FJM/RAC association of MIM-A00 with MWR-WH00 and MWR-WE10).
- [Samsung NASA/NonNASA controls comparison](https://partnerhub.samsung.com/sfc/servlet.shepherd/document/download/0690K00000BXHsGQAX)
  (explicitly distinguishes MWR-WE10 NonNASA from MWR-WE11N NASA).
- [Samsung service manual containing DB92-02873F PCB diagram](https://s3.amazonaws.com/samsung-files/Tech_Files/RAC/Quantum_AR_KSFPDWQNCV/Service_Manual/Service_Manual_AR0%20KSWSPWKNCV%20MAX%20HEAT%20RAC_AR0%20KSFPDWQNCV%20GENESIS_V1.0_0507.pdf)
  (CN21, CN43 and CN32 layout on a related, not identical, product).
- [Samsung MWR-WH00/WS00 service-manual transcription](https://manualzz.com/doc/25156516/samsung-mwr-wh00--mwr-ws00-wired-remote-controller-servic...)
  (controller sensor and average options).
- [Samsung MWR-WE10 installer/service setting table](https://www.ambienceair.com/wp-content/uploads/2018/07/SAMSUNG-MWR-WE10-BACKLIT-CONTROLLER-DUCTED.pdf)
  (sensor selection, averaging and room-temperature compensation settings).
- [Samsung MWR-WG00JN/UN service manual](https://s3.amazonaws.com/samsung-files/Tech_Files/Controls/Service%20Manuals/MWR-WG00JN_MWR-WG00UN/Service%20Manual_MWR-WG00UN_MWR-WG00UN_AC-00241E_2_191128_02.pdf)
  (indoor/controller temperature-source option on later systems).
- [Samsung MRW-TA/ARW-TA installation manual](https://images.samsung.com/is/content/samsung/assets/es/docs/subcarpeta-1/IM-MRW-TA-DB98-31156A-06_IM_GB_L03_221207-D02.pdf)
  (analog installation, adapter, K1 and software-support warning).
