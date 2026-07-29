# Open questions after Samsung document review

## Questions answered

1. **Are there independent room sensors?** Yes: the IDU has ROOM TH and WH00 has a
   controller sensor (E121 guide PDF p. 1; WH00 manual PDF p. 7).
2. **Can Samsung select the wired-controller sensor?** Yes, on supported IDUs
   (WH00 PDF p. 7).
3. **Can Samsung average room sensors?** Yes (WH00 PDF p. 7).
4. **Can a gateway supply external ambient temperature?** Yes for the documented
   NASA single-IDU gateway; it sends the value to the RC bus and needs IDU source
   selection (INMBSSAM001R100 PDF pp. 9, 11).
5. **Is there an analog remote-sensor path?** Yes, MRW-TAU on supported
   model/software combinations (MRW-TAU PDF pp. 1-2).
6. **Are F1/F2 and wired-controller F3/F4 the same bus?** No: Samsung calls them
   COM1 and COM2 respectively (WH00 PDF pp. 11-14; WE13 PDF pp. 8-10).
7. **Are room, pipe, supply-air, outdoor and compressor-discharge temperatures
   distinct?** Yes, repeatedly across service and gateway manuals.

## Partially answered

- **Controller ownership:** source selection is configured through the controller but
  honored/gated by the IDU; the computing MCU for averaging is not named.
- **Gateway behavior:** scan and continuous polling are documented for IN770, but
  Samsung-side message cadence and retry timing are not (IN770 PDF pp. 6-7).
- **Addressing:** COM1, COM2/RMC, group and main/sub concepts are documented, but no
  mapping to NonNASA `00/C8/D0/AD/F0` is given.
- **External temperature lifetime:** `-32768` disables the Intesis value, but no
  timeout/refresh period for valid values is stated (INMBSSAM001R100 PDF pp. 9, 11).
- **Cmd20 provenance:** byte 5 is room-like, but raw ROOM TH versus selected/average
  control reference remains unresolved.

## Still requires experiments

| Rank | Unknown | Experiment | Expected scientific value |
|---:|---|---|---:|
| 1 | Does Cmd20 byte 5 report raw ROOM TH or effective selected reference? | Passive F1/F2 capture with stable separated IDU/WH00 temperatures; toggle WH00 SW5 only | 5/5 |
| 2 | Does Cmd20 expose the documented average? | After rank 1, enable SW6 and create stable two-sensor plateaus | 5/5 |
| 3 | What COM2 message carries controller temperature, and at what cadence? | Simultaneous receive-only COM2 and F1/F2 capture during controlled WH00 temperature steps | 5/5 |
| 4 | Which unknown NonNASA commands contain additional sensor/diagnostic variables? | Correlate passive captures with service-mode readings, one physical variable at a time | 4/5 |
| 5 | Does controller detachment or stale data trigger fallback/timeout? | Passive attach/detach capture after safe baseline; observe only | 4/5 |
| 6 | How do official F1/F2 clients discover and poll? | Passive H03 startup/rescan capture | 3/5 |
| 7 | Are C0 discharge/condenser and C1 sump labels/scales correct? | Compare passive values to unit service-mode sensor readings | 3/5 |

## Raw-capture cross-reference

The current corpus observes known Cmd20 plus raw `1C, 21, 23, 24, 25, 28, 2D, 2F,
40, 80, 82, 88, 8F, A9, C2, C3, C5, C9, EF, F4, F5`. Candidate relationships are
deliberately non-assigning:

| Command | Existing decode | Documentary variables it could be tested against | Why only a candidate |
|---|---|---|---|
| `20` | target, room-like, EVA-in, mode/fan/swing, EVA-out | setpoint, selected/reference room temperature, EVA-in/out | Strong functional alignment, no vendor byte map |
| `B0` | control request; byte 5 copies last Cmd20 room value | ordinary control preservation or an effective reference | No capture proving external injection |
| `C0` | outdoor ambient; hypothesized discharge/condenser | outdoor ambient, condenser, compressor discharge | Sensor classes exist, byte labels/scales unverified |
| `C1` | hypothesized sump | sump/top/suction family | Error lists prove such sensors exist on some ODUs, not this field |
| `F0` | protection/frequencies/error | service protections and error code | Manuals supply terminology, not field positions |
| `F1` | four EEV values | multi-port EEV state | FJM supports multiple circuits; mapping unknown |
| raw indoor commands `1C/21/23/24/25/28/2D/2F/40` | none | extra indoor pipe sensors, source selection, controller/reference state, diagnostic status | Direction makes them candidates only |
| raw outdoor commands `80/82/88/8F/A9/C2/C3/C5/C9/F4/F5` | none | condenser, discharge, suction/top, pressures, fan/protection states | Too many variables and no controlled correlation |
| `EF` both directions | none | handshake/diagnostic/control architecture | Bidirectionality prevents sensor assignment |

No unknown command is assigned a meaning by this review.

## Final verdict

**Yes, the documentation reduces the need for architectural reverse engineering.**
It explains the separation of COM1/F1-F2 and COM2/F3-F4, controller hierarchy,
IDU-gated sensor selection, controller/IDU averaging, the analog MRW-TAU path,
gateway scan/poll/cache behavior, and the existence of a NASA RC-bus external
temperature input.

It does **not** reduce the need for packet-level NonNASA reverse engineering. Cmd20
provenance, COM2 temperature transport, NonNASA source-selection messages, polling
cadence, timeouts, unknown commands, and diagnostic field scales still require
experiments.

Remaining unknowns ranked by scientific value:

1. Cmd20 raw-versus-effective room temperature.
2. COM2 controller-temperature message and timing.
3. Averaging representation and ownership.
4. External-reference freshness/fallback behavior.
5. Unknown indoor temperature/diagnostic commands.
6. Outdoor sensor field validation.
7. Official-client discovery and address semantics.

The next physical experiment should be **receive-only**: hold IDU ROOM TH steady,
offset the WH00 sensor by a measured amount, capture F1/F2, toggle only SW5 to select
the controller sensor using the documented initialization procedure, wait for a
stable plateau, restore SW5, then repeat with SW6 averaging. Record both physical
temperatures, Cmd20 byte 5, all newly changed commands, mode/setpoint, and timestamps.
