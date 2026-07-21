# External room-temperature investigation

## Scope and decision

Test system: Samsung AR09MXPDAWKNEU indoor unit, AR09MXPDAWKXEU outdoor
unit, NonNASA F1/F2 bus at 9600 8E1, indoor address `0x00`, outdoor address
`0xC8`.

The shortest responsible path is to **inspect the actual indoor PCB before buying
or transmitting anything new**. Public documents establish several Samsung ways to
use a remote room measurement, but they do not establish that this exact indoor-unit
variant implements any of them. No speculative protocol write should be made before
the hardware interface is identified.

## Evidence reassessment

| Question | Current classification | What the evidence establishes | Experimental gap |
|---|---|---|---|
| NonNASA Cmd20 `room_temp` | Strongly supported | In captures, byte 5 of indoor-to-outdoor Cmd20 behaves as an independently changing indoor room measurement. The decoder publishes it. | Whether it changes to the wired-controller value after Samsung selects a remote source. |
| Writable over F1/F2 | Unknown | B0 byte 5 contains a temperature-shaped value, but current code copies the last Cmd20 value to preserve state during normal control. There is no paired capture proving injection or control-loop use. | A passive comparison with official hardware, or a later deliberately controlled write after its semantics are known. |
| Temperature-source selection | Proven for other Samsung controller/product families; unknown for this unit | Samsung wired-controller manuals expose Indoor/Wired Remote Controller selection, and some controllers also permit averaging. Upstream Discussion #261 asks for captures while toggling this option. | Whether AR09MXPDAWKNEU exposes/accepts the option, and which bus packet carries it. |
| MIM-A00 compatibility | Plausible, not proven | MIM-A00 is a RAC sub-PBA (`DB93-11412A`) with main-to-sub harness (`DB93-11405A`) that adds a powered COM2 wired-controller connection. A related Samsung RAC PCB, DB92-02873F, has a 14-pin CN32 labelled FJM/NASA. | Actual PCB number, populated CN32, matching harness/pinout, and indoor firmware support. Do not infer compatibility from the related PCB alone. |
| CN32 / indoor PCB | Unknown on the actual unit | A related Samsung service manual identifies CN32 as a 14-pin FJM/NASA interface with signal and power pins. Public spare-parts listings associate AR09MXPDAWKNEU with PCB DB92-02877A, not DB92-02873F. | A clear photograph of the actual PCB and label. |
| F3/F4 wired-controller support | Unknown on the actual unit | MIM-A00 creates a separate powered remote-controller bus; it is not the existing indoor-outdoor F1/F2 tap. Later Samsung manuals call the wired-remote pair F3/F4/PLC, while the MIM-A00 manual calls its connection 12 V/COM2. | Confirm the actual module/connector and measure/identify its wiring from official diagrams before attaching a sniffer. |
| Controller-integrated sensor | Proven capability, model compatibility unknown | MWR-WH00/WS00 documentation explicitly selects indoor sensor, controller sensor, or average. MWR-WE13 is documented as NonNASA with a built-in room sensor. Newer MWR-WG00* controllers also support sensor selection but are primarily documented for later NASA equipment. | Which controller generation is accepted through this unit's MIM-A00 path. |
| External analog sensor | Official accessory exists; exact compatibility unknown | MRW-TA/ARW-TA is a passive external room sensor installed at the indoor temperature-sensor connector using an adapter; Samsung instructs disabling PCB switch K1 and warns that some models need software changes. | Whether the supplied adapter matches this PCB/CN43 and whether the unit supports K1/external-sensor operation. |

The current best hypothesis is that this RAC generation, if it supports an official
remote electronic temperature, does so through a MIM-A00 sub-PBA on CN32 and a
compatible NonNASA wired controller. The controller supplies its own temperature on
the separate remote-controller bus; the indoor unit then reports the selected control
temperature in Cmd20 on F1/F2. The alternative official path is analog substitution at
the room-thermistor connector, not electronic injection on F1/F2.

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

- MIM-A00: **medium-low until inspection**. Its purpose and electrical architecture
  fit, but no model-specific Samsung compatibility list was found.
- MWR-WH00 or MWR-WS00: **low-medium**. These are period-appropriate controllers
  whose service manual explicitly documents their integral temperature source and
  average mode, but acceptance by this indoor firmware is unproven.
- MWR-WE13: **low-medium**. It is sold/documented as NonNASA with a built-in room
  sensor, but no exact AR09MXPDAWKNEU compatibility statement was found.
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

Compatibility with AR09MXPDAWKNEU is **low until inspection**. The exact unit uses a
combined sensor assembly (`DB95-05163A` is listed for the model), and related service
documentation shows room-sensor pins on CN43, but the MRW-TA manual does not list this
RAC. Connector fit, thermistor curve, K1 presence, and firmware support must all be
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

**Open the indoor unit once and perform the checklist above. Buy nothing yet.**

This resolves the branch point with the best information gain per cost: actual PCB and
CN32 support decide whether MIM-A00/controller sniffing is realistic; CN43/K1 details
decide whether MRW-TA is realistic; the current F1/F2 setup already answers everything
it can without an external-source event.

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

## Sources

- Local evidence: [`protocol-inventory.md`](../../docs_src/wiki/non_nasa/protocol-inventory.md),
  `captures/non_nasa/ar09mxpdawk/2026-07-16/`, and the current NonNASA implementation.
- [Upstream Discussion #261](https://github.com/omerfaruk-aran/esphome_samsung_hvac_bus/discussions/261)
  (source-selection capture request and NASA-only reports).
- [Samsung support page for AR09MXPDAWKNEU](https://www.samsung.com/nl/support/model/AR09MXPDAWKNEU/)
  (exact model and 2017 manuals).
- [Samsung MIM-A00 installation guide](https://manualzz.com/doc/49985070/samsung-mim-a00-installasjonsguide)
  (sub-PBA, assembly/harness and 12 V/COM2 wiring).
- [Samsung service manual containing DB92-02873F PCB diagram](https://s3.amazonaws.com/samsung-files/Tech_Files/RAC/Quantum_AR_KSFPDWQNCV/Service_Manual/Service_Manual_AR0%20KSWSPWKNCV%20MAX%20HEAT%20RAC_AR0%20KSFPDWQNCV%20GENESIS_V1.0_0507.pdf)
  (CN21, CN43 and CN32 layout on a related, not identical, product).
- [Samsung MWR-WH00/WS00 service-manual transcription](https://manualzz.com/doc/25156516/samsung-mwr-wh00--mwr-ws00-wired-remote-controller-servic...)
  (controller sensor and average options).
- [Samsung MWR-WG00JN/UN service manual](https://s3.amazonaws.com/samsung-files/Tech_Files/Controls/Service%20Manuals/MWR-WG00JN_MWR-WG00UN/Service%20Manual_MWR-WG00UN_MWR-WG00UN_AC-00241E_2_191128_02.pdf)
  (indoor/controller temperature-source option on later systems).
- [Samsung MRW-TA/ARW-TA installation manual](https://images.samsung.com/is/content/samsung/assets/es/docs/subcarpeta-1/IM-MRW-TA-DB98-31156A-06_IM_GB_L03_221207-D02.pdf)
  (analog installation, adapter, K1 and software-support warning).
