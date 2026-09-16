# Samsung NonNASA COM2 wired-controller protocol review

Research date: 2026-07-31

## Scope and conclusion

This review is limited to the legacy **NonNASA wired-remote-controller bus**:
COM2, normally labelled F3/F4, using separate V1/V2 controller power. It does not
assess the indoor/outdoor F1/F2 bus and does not treat the later two-wire powered
NASA/PLC controller bus as interchangeable merely because Samsung reuses the
F3/F4 and COM2 labels.

**Protocol maturity: partially decoded.** The physical layer, frame formats,
roles, normal polling, basic state/control commands, temperature exchange, main/sub
handover, and much of indoor-unit tracking/address assignment are public. A complete,
validated main-controller state machine and a demonstrated standalone replacement for
an MWR-WH00 are not public.

**Final answer: UNCERTAIN.** An ESP32 has ample UART and state-machine capability for
the known 2400-baud 8E1 RS-485 protocol, so there is no identified processor barrier.
However, the available evidence proves only (a) basic control while a genuine main
controller remains present and (b) partial, explicitly unfinished main/sub-controller
emulators. No source found demonstrates an ESP32 or other device booting as the sole
main controller, completing tracking/enumeration, maintaining normal polling, reporting
controller temperature, and controlling a real indoor unit for a sustained test. That
missing end-to-end result prevents either YES or PROBABLY YES.

## Evidence standard and searches performed

Conclusions use the following strength order:

1. Samsung manuals and wiring diagrams;
2. captures plus executable protocol code;
3. reports and implementations from independent developers;
4. community posts without captures or code.

The local repository was searched in full, including `reference/`,
`reference/samsung/`, the expanded Samsung HVAC download corpus, controller and
service manuals, wiring diagrams, existing research, experiments, captures, current
NonNASA implementation, tests, and repository history. The most relevant local sources
are:

- [MWR-WH00 installation manual](../../reference/samsung/manuals/MWR-WH00_Inst+Manual_DB98-31218A-07_200929_ENGLISH.pdf), especially PDF pp. 5-18 and 28-30;
- [earlier MWR-WH00 installation manual](../../reference/samsung/manuals/MWR-WH00_Installation_Manual.pdf), an independent edition of the same topology;
- [MWR-WE13 installation manual](../../reference/samsung/manuals/MWR-WE13_INSTALLATION+MANUAL_DB68-07634A-01_ENGLISH_200928.pdf);
- [Samsung bus architecture review](samsung-bus-architecture.md), [CN32/interface analysis](cn32-nasa-interface-analysis.md), [document index](document-index.md), and [open questions](open-questions-after-document-review.md);
- the repository's [F1/F2 NonNASA inventory](../../docs_src/wiki/non_nasa/protocol-inventory.md), used only for comparison, not as evidence about COM2 frames.

Public GitHub repositories, code, commits, issues, comments, pull requests and
discussions were searched for the named authors/projects and relevant frame/model
terms. Reddit, Hackaday, Reverse Engineering Stack Exchange, Home Assistant,
OpenHAB, Arduino and general web results were also searched. No relevant Hackaday or
Reverse Engineering Stack Exchange project was found beyond unrelated Samsung buses;
this negative result is not proof of absence, but it produced no counterexample to the
GitHub findings.

## What Samsung documents

Samsung's MWR-WH00 manual establishes the product behavior but not packet bytes:

- COM2 is the controller network on F3/F4; V1/V2 is separate controller power
  (WH00 PDF pp. 5-6).
- A controller can operate one indoor unit or a group of up to 16, including indoor
  units belonging to different outdoor units (pp. 11-12).
- Two controllers use explicit main/sub roles selected by SW3 (pp. 7 and 13).
- Tracking begins automatically at power-up, can be restarted by system
  initialization, and the main controller displays the discovered-unit count; the sub
  controller does not (p. 10).
- The controller distinguishes tracking, main-to-sub communication, and
  controller-to-indoor communication errors (pp. 8-9).
- SW5 selects the indoor-unit or controller temperature sensor and SW6 optionally
  averages them; unsupported indoor units fall back to their internal sensor (p. 7).
- The controller can display indoor, EVA-in and EVA-out temperatures and can read or
  write indoor option/address/configuration data (pp. 15-18 and 28-32).

These points support discovery, hierarchy, polling/configuration, display updates and
controller-temperature transport as required behavior. They do **not** publish frame
layout, timing, identity codes, registration messages or the exact startup sequence.

## Existing reverse engineering and implementations

### DannyDeGaspari/Samsung-HVAC-buscontrol

[Samsung-HVAC-buscontrol](https://github.com/DannyDeGaspari/Samsung-HVAC-buscontrol)
is the foundational COM2 work. It establishes 2400 baud, 8E1, two-wire RS-485,
14-byte frames, XOR checksum, controller `0x84`, indoor addresses beginning at
`0x20`, request/reply operation, basic `0xA0` control, `0x52` state and `0x64`
controller-temperature exchange. Its author reports basic working control, but the
documented operating setup retains the genuine controller and transmits as a second
master during the approximately 300 ms gap after the `0xAD` end-of-round broadcast.
It therefore demonstrates useful COM2 writes, **not** replacement of the genuine main
controller.

Independent work strengthens the basic-command result:

- [pavelchuchma/hvac-controller](https://github.com/pavelchuchma/hvac-controller)
  is a Java controller library and supplied a tested correction to `0x52` temperature
  decoding in [DannyDeGaspari issue 17](https://github.com/DannyDeGaspari/Samsung-HVAC-buscontrol/issues/17).
- The published [samsung-hvac Node package](https://npm.io/package/samsung-hvac)
  ports the same control/status operations for an RS-485 adapter.
- DannyDeGaspari issue 2 contains button-correlated `0xA0` frames captured from an
  MWR-TH00, evidence that at least another legacy controller family uses the same
  command model: [issue 2](https://github.com/DannyDeGaspari/Samsung-HVAC-buscontrol/issues/2).

None of these sources documents a successful sole-main-controller boot and tracking
cycle.

### zegelin/samsung-hvac-mtqq

[zegelin/samsung-hvac-mtqq](https://github.com/zegelin/samsung-hvac-mtqq) is the
most advanced public COM2 lifecycle work. It is based on captures from an MWR-WE10
system and contains:

- long and short frame codecs;
- named main controller `0x84`, sub controller `0x85`, indoor `0x20-0x3F`, ERV
  `0x50-0x6F`, and broadcast addresses `0xAD`, `0xC9`, `0xEB`;
- boot captures with a genuine main and sub controller;
- tracking/discovery and indoor-unit address-assignment decoders;
- main-to-sub handover/bus-turn messages;
- partial main-controller, sub-controller, indoor-unit and ERV emulators.

This is important evidence that the architecture is tractable, but the repository is
explicitly incomplete: its README marks tracking/enumeration/feature detection,
command decoding, sub-WRC emulation and MQTT integration unfinished; `0xA0` retains
unknown blanket-setting fields; complex/multi-unit features are untested. The main
emulator contains hard-coded unit addresses, fixed delays and TODOs for response
validation/timeouts/reset behavior. The sub emulator only answers the two handover
messages. Most decisively, when asked whether it controlled the system, the author
answered “No control yet” in November 2023: [issue 1 and maintainer response](https://github.com/zegelin/samsung-hvac-mtqq/issues/1).
The last public commit inspected is dated 2023-09-12.

The project assumes WH00, WE10, WE11, WE13, SH00 and WH01 share the protocol, but its
real test system is MWR-WE10. That model-family list is therefore a compatibility
hypothesis, not proof of WH00 emulation.

### esphome_samsung_hvac_bus, TheChristan and Foxhill67

[omerfaruk-aran/esphome_samsung_hvac_bus](https://github.com/omerfaruk-aran/esphome_samsung_hvac_bus)
and [TheChristan/esphome_samsung_ac](https://github.com/TheChristan/esphome_samsung_ac)
attach to F1/F2. Their NonNASA frames resemble the COM2 long-frame envelope, and the
projects credit DannyDeGaspari, but their controller address (`0xD0`), registration
and outdoor/indoor scheduling are F1/F2 behavior. They do not implement COM2 main or
sub wired-controller emulation. Foxhill67's work documents NASA messages, not this
legacy COM2 protocol. Treating these as a solved controller emulator would conflate
the two buses.

Community posts commonly repeat that an ESP32 plus RS-485 should work, but they do not
provide a successful replacement. For example, a December 2024 Reddit user trying
the F1/F2 ESPHome project on F3/F4 reported no communications:
[Samsung Ducted Non-NASA - ESP32 with RS485](https://www.reddit.com/r/homeassistant/comments/1hb5yoq).
That failure chiefly demonstrates the danger of bus conflation; it is not evidence
that a purpose-built COM2 implementation cannot work.

## Protocol maturity classification

**Classification: partially decoded.**

| Area | Maturity | Evidence and boundary |
|---|---|---|
| Physical/link framing | Mostly decoded | 2400 8E1 RS-485, 7/14-byte frames, start/end and XOR are implemented and captured by DannyDeGaspari and zegelin. Electrical polarity/termination details remain installation-dependent. |
| Basic read/control | Mostly decoded for one tested feature set | `0xA0`, `0x50`, `0x52-0x55`, `0x64` cover common state, control, features and temperatures; fields remain unknown, especially in blanket write `0xA0`. |
| Discovery/tracking/addressing | Partially to mostly decoded | `0xFA-0xFE` and captures reveal discovery and indoor/ERV assignment; the public main emulator is unfinished and omits robust collision, retry and validation behavior. |
| Main/sub controller coordination | Partially decoded | Fixed controller addresses and `0xC4/0xC5` turn handover are captured; attach/reset behavior via `0xD1` is described but not completed in the emulator. |
| Feature negotiation/configuration | Partially decoded | Polls and EEPROM reads reveal capabilities/options; many payloads and `0x63/0x83` remain unknown, and multi-unit/ERV cases are unvalidated. |
| Standalone genuine-controller emulation | Barely demonstrated | Partial laboratory emulators exist, but no public end-to-end real-system success without a genuine main controller was found. |

“Mostly decoded” would overstate the result because the objective is controller
replacement, whose startup, scheduling and sustained operation remain unvalidated.
“Barely decoded” would understate the substantial frame, command, tracking and polling
work already available.

## Lifecycle and bus architecture

The best-supported model is **centrally scheduled master/slave polling with an
explicit delegated turn for an optional sub controller**:

1. The main WRC at `0x84` owns startup tracking and normal bus scheduling.
2. It broadcasts tracking commands; indoor units/ERVs respond and receive logical
   addresses.
3. The main polls each indoor unit/ERV with addressed requests; slaves reply to the
   requesting controller.
4. If a sub WRC at `0x85` is present, the main sends `0xC4`/`0xC5` handover messages,
   during which the sub performs a bounded phase of polls.
5. The main sends `0xD1` to broadcast `0xAD` at the end of a phase/round, followed by
   an idle interval. A sub response can request reset/retracking.

It is not peer-to-peer and no free-running token ring is evidenced. The handover is
token-like in effect, but the “token” is a master-issued polling grant rather than an
independently circulating token. Broadcasts are used for tracking, enumeration, bus
status and end-of-phase signaling; ordinary state exchange is addressed request/reply.

### Requested lifecycle checklist

| Mechanism | Publicly documented? | Finding |
|---|---|---|
| Controller discovery | Partially | Main probes fixed sub address `0x85` using handover messages. No general controller-ID discovery or controller address allocation is shown. |
| Controller registration | Barely/implicit | Main/sub role is a physical DIP/manual setting. Presence is learned by response. No distinct controller-registration frame is identified. |
| Tracking | Yes, substantially | Samsung documents automatic tracking; zegelin decodes `0xFA-0xFE` and supplies boot captures/emulators. |
| Heartbeat/alive | Partially | Periodic `0xC4/0xC5` handover and continuing poll replies prove presence; `0xD1` marks rounds/reset. No separately named heartbeat payload is demonstrated. |
| Address assignment | Yes for indoor units/ERVs | Temporary responders are discovered and assigned unit numbers with `0xFD/0xFE`. Controller addresses appear fixed (`0x84/0x85`), not assigned. |
| Feature negotiation | Partially | `0x52-0x55`, `0x63`, `0x70/0x71`, `0x83` and enumeration payloads expose state/options; many bits and the complete decision rules remain unknown. |
| Controller polling | Yes | Genuine captures show main and sub WRCs repeatedly polling indoor units, with the main explicitly granting the sub a turn. |

## Known controller-bus frames relevant to emulation

All long frames use `32 SRC DST CMD DATA[8] XOR 34` (14 bytes). Tracking also uses
short frames with one data byte (7 bytes). Meanings below are evidence labels from the
public implementations, not Samsung's official names.

| Command | Direction/role | Known relevance | Confidence and unknowns |
|---:|---|---|---|
| `0x50` | indoor -> WRC | Reply/acknowledgement to settings change `0xA0` | Observed relationship; payload not fully documented in reviewed code. |
| `0x52` | WRC -> indoor/ERV and reply | Primary state poll: setpoint, indoor room, EVA temperatures, fan, swing, power, mode, defrost/filter flags; drives normal LCD state | Strong for common fields; some bits unknown. |
| `0x53` | WRC -> indoor and reply | Additional status, including mode/swing/humidifier-related fields | Partial. |
| `0x54` | WRC -> indoor and reply | Feature/status flags: outdoor-air intake, MDS/away, plasma ion, range hood, discharge-temperature control; blade data in earlier work | Partial and model-dependent. |
| `0x55` | WRC -> indoor and reply | Humidity/CO2 capability/status | Partial; untested on author's system. |
| `0x60`, `0x61` | WRC -> indoor | EEPROM/option writes for page groups | Only named in code; dangerous, payload semantics incomplete. Not required for ordinary control. |
| `0x63` | WRC <-> indoor | Periodically polled unknown information | Captured, undecoded. Likely relevant to enumeration/features, but that role is not proven. |
| `0x64` | WRC <-> indoor | Controller sensor/room-temperature report and indoor reply: active source, WRC temperature, selected/indoor temperature in 0.1 C representation | Strong core mapping from DannyDeGaspari plus zegelin; cadence, averaging and all flags need controlled validation. |
| `0x70`, `0x71` | WRC <-> indoor | EEPROM/option reads, including option-code/address pages | Captured and partly mapped; page contents incomplete. |
| `0x83` | WRC <-> indoor | Unknown configuration/capability poll | Captured; payload unknown. |
| `0xA0` | WRC -> indoor | Whole-state change: power, target, mode, fan, swing/blade and optional features. Physical button actions cause a new whole-state frame rather than a separate “button pressed” event | Basic fields demonstrated; several bits/bytes unknown. Highest write-compatibility risk. |
| `0xA2` | WRC -> ERV | ERV settings | Partial and unvalidated. |
| `0xC4` | main WRC -> sub WRC; reply | Detect sub, announce unit count/topology and grant a communication turn; also seen to enumeration broadcast | Strong sequence evidence; several bytes unknown. |
| `0xC5` | main WRC -> sub WRC; reply | Second handover/phase-control message; changes after enumeration | Strong sequence evidence; several bytes unknown. |
| `0xC6` | main WRC -> enumeration broadcast `0xC9` | Bus/enumeration status including indoor count | Partial. |
| `0xD1` | main WRC -> broadcast `0xAD`; sub -> main | End of phase/round; sub response used to force reset/retracking | Strong capture/behavior evidence, exact timeout/retry rules unfinished. |
| `0xF9` | main WRC -> tracking broadcast `0xEB` | Seen after tracking/address assignment, apparently closes a tracking phase | Captured but semantic name and payload rule unknown. |
| `0xFA` | main WRC -> tracking broadcast `0xEB` | Polarity detection pattern | Implemented from captures; exact hardware behavior depends on genuine controller circuitry. |
| `0xFB` | main WRC -> tracking broadcast `0xEB` | Tracking start/discover-unassigned/discover-assigned state | Strong sequence evidence. |
| `0xFC` | temporary/assigned unit -> main WRC | Tracking hello/discovery response | Strong sequence evidence; identity payload is essentially unknown. |
| `0xFD` | main WRC -> temporary unit | Assign indoor/ERV unit number/address | Strong sequence evidence. |
| `0xFE` | unit -> main WRC | Address-assigned confirmation | Strong sequence evidence. |

### Identity, buttons and LCD boundary

- **Controller identity:** the public protocol identifies role primarily by fixed bus
  address (`0x84` main, `0x85` sub) and the manually configured main/sub role. No
  decoded frame advertises “MWR-WH00” or a controller model/version to the indoor
  unit. The WH00 can display its own software version locally, but no evidence shows
  that version transmitted.
- **Indoor identity/addressing:** tracking frames identify responders only enough to
  assign unit numbers; `0x70/0x71` read option/configuration pages. Complete product
  identity and capability semantics are not decoded.
- **Button presses:** no standalone key-event frame is known. Captures show buttons
  reflected as state-changing `0xA0` frames. Therefore an emulator need not reproduce
  physical key codes based on current evidence; it must reproduce valid resulting
  state writes.
- **LCD updates:** no LCD drawing/text protocol exists on COM2 in the reviewed work.
  The controller constructs its LCD from polled state (`0x52-0x55`, `0x63/0x64`,
  configuration reads and errors). This is consistent with the controller being a bus
  master, not a remotely driven display.

## Comparison with this repository's current hypothesis

Public COM2 work **supports** the local hypothesis in these respects:

- COM2/F3-F4 is a separate controller domain from COM1/F1-F2.
- A genuine NonNASA controller actively tracks units, polls state, participates in
  main/sub scheduling, sends a controller-temperature value, and can select the
  controller sensor as the control reference.
- Controller presence is stateful: merely injecting a temperature byte on F1/F2 is
  not equivalent to being a registered/tracked COM2 controller.
- The local recommendation to capture boot/tracking and controlled WH00 sensor-source
  changes is exactly where public evidence is weakest.

Public work **corrects or narrows** the hypothesis in these respects:

- The COM2 temperature carrier is not wholly unknown: DannyDeGaspari and zegelin map
  it to `0x64`, including selected source, WRC temperature and indoor/used temperature.
  It still needs WH00-specific capture validation.
- “Registration” should not be assumed to be a single identity frame. Evidence points
  to tracking of indoor units plus fixed main/sub controller roles and continuous
  scheduled participation.
- The F1/F2 implementation's controller `0xD0`, `0xD1` registration, `0xC6` transmit
  opportunity, `0xB0` write and `0x20` status are a different network. Shared frame
  delimiters and some command-number coincidences do not prove shared semantics.

No public result contradicts Samsung's documented WH00 ability to supply room
temperature. The missing evidence is a WH00 COM2 capture showing its exact `0x64`
payload/cadence and the resulting behavior of the intended indoor unit.

## What an ESP32 could do, and what is missing

An ESP32 can realistically implement the known mechanics: 2400-baud 8E1 UART,
half-duplex RS-485 direction control, XOR framing, millisecond scheduling and a modest
tracking/polling state machine are all well within its resources. An isolated,
properly biased RS-485 interface and the correct separate V1/V2-versus-F3/F4 wiring
are required; later powered NASA/PLC F3/F4 hardware is not interchangeable. The
[zegelin NASA-unit adapter issue](https://github.com/zegelin/samsung-hvac-mtqq/issues/2)
illustrates that electrical-generation mistake: the maintainer explicitly limits the
RS-485 statement to NonNASA F3/F4.

The missing evidence/work before claiming replacement is:

1. a verified sole-main boot sequence on real NonNASA hardware, including polarity,
   tracking phases, collision handling, address assignment and enumeration completion;
2. response timeouts, retries, absent-unit handling, hot attach/detach and reset rules;
3. a complete enough `0xA0` preservation model not to clear unsupported features;
4. WH00-specific `0x64` controller-temperature/source/average captures and cadence;
5. feature discovery rules for the target indoor unit, including unknown `0x63` and
   `0x83` data and relevant `0x70/0x71` option pages;
6. sustained-operation evidence showing no tracking/communication error when the
   genuine controller is removed;
7. validation for group, multiple-indoor and optional sub-controller cases if those
   are in scope.

The first six are necessary for a defensible one-indoor-unit WH00 replacement. The
seventh is necessary only if parity with the WH00's documented group/main-sub
capabilities is required.

## Opportunities and risks

### Opportunities

- The public work is unusually close to a controlled proof: the wire format, key
  commands, boot captures and partial main emulator already exist.
- The WH00 is experimentally useful because SW3, SW5 and SW6 expose main/sub and
  temperature-source/average choices as reproducible hardware states.
- A one-indoor-unit, main-only emulator avoids the hardest multi-unit and sub-WRC
  branches while still answering the replacement question.
- Comparing genuine and emulated runs frame-for-frame can convert unknown timing and
  preservation behavior into generic protocol support rather than a model-specific
  hack.

### Risks

- `0xA0` is a blanket state write. Unknown bits may silently change blades, auxiliary
  heat, humidification, filtering or other supported options.
- `0x60/0x61` write persistent configuration; accidental use could corrupt option
  data. They are unnecessary for the first experiment and should remain blocked.
- Incorrect main scheduling can produce collisions, lost replies or controller
  communication/tracking errors.
- Controller families and regional suffixes are not interchangeable. zegelin's WH00
  compatibility is an assumption based on an WE10 system.
- Confusing legacy four-wire NonNASA COM2 with later powered two-wire NASA/PLC COM2
  risks hardware damage, not merely failed decoding.

## Recommended next experiment

Perform a **receive-only, time-correlated golden capture of a genuine MWR-WH00 as the
sole main controller**, then replay the lifecycle in a non-invasive emulator test. Use
one known-compatible indoor unit and the genuine legacy option PBA/harness where
required.

Capture from power-off through at least ten minutes of stable operation:

1. WH00 SW3 main, SW5 indoor sensor, SW6 off: power-up, complete tracking, and idle
   polling;
2. one isolated action each: power, setpoint, mode, fan and swing;
3. change only SW5 to controller sensor, reinitialize as Samsung requires, and warm or
   cool only the WH00 sensor;
4. separately enable SW6 average and repeat the controlled temperature step;
5. power down and repeat once to distinguish fixed from random temporary addresses.

Record raw bytes, direction, microsecond timestamps, UART errors, LCD state, indoor
temperature, WH00 temperature and switch state. The immediate analysis target is a
complete state diagram covering `0xFA-0xFE`, `0xC4-0xC6`, `0xD1`, normal poll order,
reply deadlines, and every observed `0x64` value.

Only after that passive baseline, connect an ESP32 through an isolated legacy
NonNASA RS-485 interface with the genuine WH00 removed. Initially emulate tracking
and read-only polls; do not send `0xA0`, `0x60` or `0x61`. Success is: tracking
completes, the indoor unit answers stable polls for at least one hour, power-cycle
recovery works twice, and no communication/tracking error occurs. Basic `0xA0`
control and controller-temperature reporting should be tested only after that gate.

This single experiment directly resolves the largest evidence gap: whether the public
partial main-controller model is sufficient on real hardware, and whether the WH00
uses the already identified `0x64` semantics without an undiscovered identity or
registration dependency.

## Final answer

# UNCERTAIN

Basic COM2 reads and writes are proven, and enough of the lifecycle is decoded to make
an ESP32 implementation technically plausible. A genuine MWR-WH00 replacement is not
yet evidence-backed because no reviewed source demonstrates a complete standalone
main-controller emulator on real hardware, and the best public emulator is explicitly
partial and reported no control. The recommended genuine-WH00 boot/temperature capture
followed by a read-only sole-main ESP32 trial is the shortest experiment that can move
the answer toward PROBABLY YES or expose a missing dependency.
