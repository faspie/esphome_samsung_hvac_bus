# COM2 `0x64` to F1/F2 semantic crosswalk

## Scope and result

This is a documentation-only analysis. No frame was transmitted and no production
code or YAML was changed. The buses must not be conflated: public `0x64` evidence is
from legacy COM2/F3-F4 (wired-remote bus), while this repository observes legacy
NonNASA COM1/F1-F2 (indoor/outdoor bus).

**Result:** no direct F1/F2 semantic twin is presently demonstrated. The best
write-side candidate is `0xB0` wire byte 5, but the stronger interpretation is that it
is a state-preservation copy of Cmd20 room state, not a proven external-temperature
input. The best readback candidate is Cmd20 wire byte 5; it may be the indoor ROOM-TH
or the selected/effective regulation temperature. A passive source-selection capture
is the next experiment.

Evidence labels below mean: **confirmed** (direct code/capture/manual evidence),
**strong inference** (multiple observations support it), **hypothesis** (plausible but
not distinguished), and **unknown**.

## 1. Precise COM2 `0x64` model

The frame is the common 14-byte Samsung legacy envelope: `32 src dst cmd d0..d7 xor
34`. On COM2 the main wired controller is `0x84`, the sub controller is `0x85`, and
indoor units occupy `0x20..`; the controller is bus master and polls each indoor unit.
These facts and the `0x64` field table originate in
[DannyDeGaspari/Samsung-HVAC-buscontrol README at `c52af24`](https://github.com/DannyDeGaspari/Samsung-HVAC-buscontrol/blob/c52af24b60a3d9551bd43c06c1d240e7ee39d0d1/README.md#command-64).
The table was introduced by commits `96dca529` (layout) and `caa4ad80` (conversion).

| Payload byte | Controller request | Indoor reply | Classification |
|---:|---|---|---|
| 0 | `0x20` | `0x20` | **Confirmed constant; meaning unknown** |
| 1 bit 0 | selected source: `0` indoor, `1` wired controller | accepted/current source | **Confirmed in two implementations; vendor name unavailable** |
| 1 bits 7:1 | not decoded | not decoded | **Unknown** |
| 2–3 | wired-controller temperature | used/effective regulation temperature | **Confirmed layout and scale** |
| 4–5 | normally zero in request captures | indoor-unit temperature | **Confirmed in captures; Danny's prose calls it unit temperature** |
| 6–7 | zero | zero | **Confirmed in reviewed captures** |

Each two-byte temperature is big-endian and decodes as
`(u16 - 553) / 10 °C`. Adam Zegelin independently encoded the same source enum and
conversion in
[`src/protocol/commands.rs`, commit `d636e96`](https://github.com/zegelin/samsung-hvac-mtqq/blob/d636e96f/src/protocol/commands.rs#L544-L603).
Pavel Chuchma independently parses `0x64` replies in
[`Get64ResponsePacket`, repository `fb00e19`](https://github.com/pavelchuchma/hvac-controller),
but his bundled protocol document is copied from Danny and is not independent evidence.

### Observed exchange and cadence

Zegelin's raw, timestamped `MWR-WE10` captures at commit `d636e96` show:

```text
84 -> 20  cmd 64  [20 01 02 e8 00 00 00 00]
20 -> 84  cmd 64  [20 01 02 e8 03 05 00 00]
```

The request is a poll carrying controller temperature (`0x02e8`: 19.1 °C) and source
bit 1. The reply echoes the selected/effective value and adds indoor temperature
(`0x0305`: 22.0 °C). In `wrc-main+sub-boot-1IU.txt`, 14 request/reply pairs from
204.682–334.654 s have a median request period of about 8.12 s (occasional ~9.74 s
rounds). In `wrc-main+sub-boot-2IU(1emu).txt`, requests to the real unit recur about
10.83–12.99 s apart because the controller also services another unit. This is
periodic controller polling, not unsolicited indoor transmission.

The same main/sub capture shows `0x84` handing turns to `0x85` with `0xC4/0xC5`; the
sub then performs its own indoor polls. Thus both roles can originate controller
lifecycle traffic, but the main schedules the rounds. There is no reviewed evidence
for a specific `0x64` timeout, fallback interval, stale marker, or maximum sensor age.
Periodic refresh makes freshness enforcement a **strong inference**, not a confirmed
timer value. Behavior with bit 0 clear and averaging behavior are **unknown in the
public captures reviewed**.

### Confidence partition

- **Confirmed:** sender/receiver, request/reply pairing, layout, scale/offset, source
  bit interpretation, periodic polling, and controller/used/indoor quantities.
- **Strong inference:** reply bytes 2–3 are the value accepted for regulation and
  repeated polling maintains controller presence/freshness.
- **Hypothesis:** a missing poll causes fallback to ROOM-TH; an averaged result would
  appear in reply bytes 2–3.
- **Unknown:** source-bit semantics beyond values 0/1, exact timeout, invalid-value
  sentinels, controller disconnect behavior, and averaging encoding.

## 2. Semantic signature

Independently of command ID, COM2 `0x64` is:

- a controller-lifecycle, controller-originated periodic poll;
- a measured ambient sample, not a target setpoint;
- an explicit source-selection declaration;
- a request carrying the wired-controller sample;
- a reply carrying accepted/effective and indoor samples simultaneously;
- refreshed each polling round, implying presence/freshness semantics;
- compatible with main/sub arbitration rather than unsolicited reporting.

An F1/F2 twin should therefore be controller-originated or writable, periodic while a
controller is present, temperature-correlated, and ideally expose selection/validity
and accepted readback. A status-only projection can be a semantic *readback sibling*
but not the full twin.

## 3. Review of all F1/F2 commands

The command inventory and layouts are in
[`protocol-inventory.md`](../../docs_src/wiki/non_nasa/protocol-inventory.md) and
[`protocol.yaml`](../../docs_src/wiki/non_nasa/protocol.yaml). The complete raw corpus
is `captures/non_nasa/ar09mxpdawk/2026-07-30/01-one-shot-b0-incomplete-ui-buffer.txt`.

| Command/field | Direction and lifecycle | Temperature/source assessment | `0x64` fit |
|---|---|---|---|
| `0x20` b5 | indoor `00` → outdoor `c8`; status every ~1.241 s | room-like value, raw received scale `raw-55`; no source flag identified | **Best readback sibling**, wrong direction and lacks paired samples |
| `0x54` | indoor → controller; control acknowledgement | payload unvalidated; no captures | Could acknowledge B0, not a temperature carrier |
| `0x8D` | outdoor → `f0`/indoor; ~620 ms and ~11.786 s telemetry | current/voltage/power; varying b8/b10 track electrical state | No |
| `0xB0` b5 | controller `d0` → indoor; only when queued control gets a `C6` slot | copies last Cmd20 room value in current encoder | **Best write candidate**, but non-periodic and no source flag |
| `0xC0` | outdoor → indoor; ~11.786 s | outdoor and refrigeration temperatures; b10 changes | No |
| `0xC1` | outdoor → indoor; ~11.786 s | sump-temperature hypothesis; constant here | No |
| `0xC6` | outdoor → controller; ~620 ms opportunity/status | payload constant in corpus; transport lifecycle only | Possible scheduling prerequisite, not sample |
| `0xD1` | outdoor → broadcast; controller → outdoor registration | constant ~620 ms receive stream; registration/round marker | Presence lifecycle only, no temperature |
| `0xF0` | outdoor → indoor; protection/frequency/error; ~11.786 s | no ambient candidate | No |
| `0xF1` | outdoor → indoor; EEV state; ~11.786 s | constant in corpus | No |
| `0xF3` | outdoor → indoor; inverter/capacity telemetry; ~11.786 s | constant in corpus | No |
| `0xF8` | outdoor → indoor; unknown; ~11.786 s | seven payload positions vary as opaque parser-artifact-like data; no room correlation | Very weak |

Unknown indoor-originated commands `0x1C,21,23,24,25,28,2D,2F,40,EF` recur in the
~12.407 s indoor round. Unknown outdoor-originated `0x80,82,88,8F,A9,C2,C3,C5,C9,
EF,F4,F5` recur in the ~11.786 s outdoor round. `0x1C/21/28` and `C9/F4/F5` vary,
but none is controller-originated, none has a demonstrated temperature conversion,
and none tracks the sole Cmd20 b5 transition (`0x49` to `0x4a`) in a way that supports
a source or external-sample meaning. Startup-only commands known from COM2 (`F9,
FB,FC,FD,FE`) do not occur in this F1/F2 corpus.

This direction evidence rules out `C0/C1/F0/F1/F3` as full semantic twins. Unknown
commands remain unassigned rather than being named from coincidental variation.

## 4. `0xB0` byte 5 comparison

The current decoder reads Cmd20 b5 in
[`protocol_non_nasa.cpp`](../../components/samsung_ac/protocol_non_nasa.cpp), stores
the latest per-indoor state, copies it into a new request, and the B0 encoder writes
the numeric Celsius value to wire byte 5. The B0 request otherwise carries swing,
target/fan, mode, power/scope and constants `0x21,00,00`.

The copy was introduced by commit `e3807385d93634062065a5652a3bd8213c23f361`
with the explicitly uncertain message, “Not sure if this is correct. But it seems the
room temp needs to also go in there.” There was no capture, issue, PR, or comment in
that commit proving semantics. Later tests verify encoder behavior, not Samsung's
interpretation. Ordinary raw B0 transmissions are absent from every retained capture;
the July 30 experiment buffer contains neither the intended TX nor its `0x54` reply.

| Model | Probability | Reasons |
|---|---:|---|
| State-preservation echo / complete-state write | **55%** | Copied from the last indoor status; sent only with unrelated control; matches blanket control-packet design |
| Validation/concurrency field | **18%** | Echoing current state can protect against stale whole-state writes, but no rejection behavior is captured |
| Controller/external temperature input | **15%** | Correct direction and temperature-looking value; Samsung has this semantic elsewhere, but no controlled variation or freshness cadence |
| Selected/effective temperature supplied back to indoor | **10%** | Could preserve the current control reference, but copying the indoor's own report is circular |
| Other/unused | **2%** | Implementations often require apparently redundant constants, but the historical author observed a need for the value |

Probability that B0 b5 is *a controller temperature* is therefore **25%** (external
plus selected/effective models), versus **73%** echo/validation. There is no evidence
of source-selection flags elsewhere in B0: b8 low nibble is only an “individual”
scope hypothesis; b9 `0x21` is constant with unknown semantics; b10–b11 are zero.

B0 resembles `0x64` only in being controller→indoor and temperature-shaped. It lacks
`0x64`'s explicit selection bit, two-byte precision, paired indoor/effective fields,
same-command reply, and periodic lifecycle. If it were the true equivalent, periodic
refresh would probably be required; the implementation sends it only on user control,
which is a major contradiction.

## 5. Cmd20 comparison

Cmd20 b5 is strongly established as a room-like measurement: raw `0x49/0x4a` decodes
to 18/19 °C in the July 30 raw capture, while target remains b4 `0x48` (17 °C), pipe-in
b6 `0x42` (11 °C), and pipe-out b11 `0x43` (12 °C). It is reported indoor→outdoor
every ~1.241 s.

Four models remain observationally equivalent with current hardware state:

| Model | Assessment |
|---|---|
| Physical ROOM-TH | Most ordinary interpretation; independently documented indoor thermistor exists |
| Controller temperature | Weak without a wired controller; impossible in the captured topology |
| Selected/effective regulation temperature | Plausible projection of the indoor control model onto F1/F2 |
| Indoor/controller average | Plausible only when the documented average option is active |

The WH00 manual documents SW5 indoor/controller selection and SW6 averaging
([`MWR-WH00_Installation_Manual.pdf`, PDF p. 7](../../reference/samsung/manuals/MWR-WH00_Installation_Manual.pdf));
the temperature model and citations are consolidated in
[`temperature-model.md`](temperature-model.md). A capture with controller temperature
deliberately separated from ROOM-TH distinguishes the models: b5 following ROOM-TH
means physical; following controller means controller/selected; lying near their
mean only with SW6 means effective average. An independent thermometer and stable
setpoint are required.

## 6. Source-selection candidates

No F1/F2 field can presently be assigned as indoor/controller/average/valid/fallback.
The search covered all decoded bitfields, B0, startup/registration traffic, unknown
commands, option/configuration candidates, tests, and history.

| Candidate | Why considered | Why not assigned |
|---|---|---|
| B0 b8 low nibble | controller scope/control flag | only `normal=4`, `individual=6` hypothesis; no sensor correlation |
| B0 b9 `0x21` | constant configuration-looking byte | no variants or meaning |
| Cmd20 b8 bit 6, b9, b10 | ignored status bits/bytes near room state | no source-selection intervention; b9/b10 stable in complete corpus |
| `C6` b4 | controller-present/control opportunity | constant `1`; transport behavior explains it without sensor semantics |
| `D1` payload | registration/presence | payload constant and no sample/selection behavior |
| unknown 12 s-round flags | rare/changeable | all are indoor/outdoor peers, not controller-originated; changes correlate with round/state, not room b5 |

The official WH00 SW5/SW6 behavior proves that selection exists in supported Samsung
systems, not that it must be mirrored on F1/F2. It may be consumed internally by the
indoor unit and only the resulting effective temperature may be exported in Cmd20.

## 7. Cross-protocol command table

Samsung clearly reuses the 14-byte envelope while changing command namespaces and
roles. This makes semantic, not numeric, matching the correct method—but the known
pairs are functional analogies, not proven translations.

| COM2 command | COM2 meaning | F1/F2 candidate | Evidence | Confidence |
|---:|---|---:|---|---:|
| `0x52` | controller poll; indoor status incl. target/room/EVA/power/fan | `0x20` | same indoor state family; different direction/lifecycle | 80% semantic sibling |
| `0xA0` | blanket controller control write | `0xB0` | both carry target/fan/mode/power; replies differ (`50` vs `54`) | 90% |
| `0x50` | `A0` acknowledgement | `0x54` | both clear/confirm control transactions | 75% |
| `0xD1` | end of COM2 phase/round | `0xD1` | same ID and round/registration role, different endpoints | 70% |
| `0xC4/C5` | main/sub handover | `0xC6` | both provide a controller transmit opportunity, but topology differs | 45% |
| `0x64` | external/selected/indoor temperature exchange | B0 b5 + Cmd20 b5 | split write/read roles are plausible; missing flag, precision and cadence | 25% direct twin; 45% split projection |
| `0x70/71` | option/EEPROM-style reads (public code inference) | unknown 12 s commands | no payload/address mapping | 10% |

The credible `A0↔B0` and `52↔20` pairs demonstrate that command IDs change across
buses and that one COM2 exchange may map to separate F1/F2 control and status paths.
They do not prove the final `0x64` row.

## 8. Capture statistics

Statistics were generated with [`tools/non_nasa_capture.py`](../../tools/non_nasa_capture.py)
from all five legacy decoded captures and the complete 14-byte July 30 capture. The
older files preserve raw bytes only for unknown commands and cannot support universal
byte correlation. The July 30 file is complete RX-only data but is a late UI buffer:
no startup, TX, B0, `0x54`, user action, or pre-action baseline survived.

| Traffic family | Complete records | Median cadence | Variability relevant here |
|---|---:|---:|---|
| Cmd20 | 107 | 1.241 s | 2 variants; only b5 `49→4a` |
| `D1` / `C6` / `8D` fast round | 214 / 213 / 213 | 0.620 s | D1/C6 constant; 8D electrical bytes vary |
| indoor slow round | 10–11 per command | 12.407 s | several opaque commands vary; no b5 match |
| outdoor slow round | 11–12 per command | 11.786 s | refrigeration/electrical/opaque variation |

There is no controller-originated or writable field in this RX-only corpus. Therefore
the requested search for “a field that changes with Cmd20 room temperature but is
controller-originated or writable” has no observable member. Correlation with target
and HVAC state is also underdetermined: the retained interval has constant target,
power, mode and fan, and only a one-degree room transition. Startup versus steady
state cannot be assessed because startup was lost.

## 9. Ranked candidate models

| Rank | Candidate / role | Support | Contradiction | If correct / safest discriminator | Confidence |
|---:|---|---|---|---|---:|
| 1 | **No direct F1/F2 twin; indoor consumes COM2 and projects result in Cmd20 b5** | bus architecture; no periodic controller sample/flag on F1/F2; separate option PBA | B0 b5 remains unexplained | SW5/SW6 changes alter Cmd20 b5 without new F1/F2 command | **55%** |
| 2 | **Split twin: B0 b5 write + Cmd20 b5 readback** | correct directions; both temperature-shaped; known A0/B0 and 52/20 split | B0 is non-periodic, one byte, no source bit, circular copy | remote perturbation or later controlled B0 proves accepted effective change | **25%** |
| 3 | **Cmd20 b5 alone is selected/effective readback** | room-like status could export result of indoor selection | not writable/controller-originated | passive SW5/SW6 capture makes b5 follow selected/average value | **12%** |
| 4 | **Unknown slow-round command/bit** | configuration/state can live in unknown frames | wrong endpoints; no temperature correlation | controlled passive selection creates a repeatable bit/field change | **5%** |
| 5 | **C6/D1 presence plus B0 b5** | together could express freshness + value | no linkage; C6/D1 already have transport explanations | attach/detach changes presence and temperature behavior together | **3%** |

“No direct twin” does not mean current hardware can never influence regulation. It
means F1/F2 may expose only an effective result, while the supported external sample
enters on COM2 or the analog sensor path.

## 10. One recommended F1/F2-only experiment

**Experiment: extended passive F1/F2 capture across a natural Cmd20 room-temperature
transition, including cold boot.** This uses only the installed ESP32 and transceiver;
it sends nothing and needs no second controller.

1. Enable the existing complete-frame `NONNASA_RAW` receive logging and capture from
   before indoor/outdoor power-up through registration and at least 30 minutes of
   steady operation.
2. Hold target, mode, fan, power, doors and major heat sources constant. Place an
   independent thermometer at the indoor return intake and record synchronized
   readings once per minute.
3. Without touching the HVAC or ESP32, let ambient drift enough to produce at least
   three Cmd20 b5 transitions (ideally ≥3 °C total). Preserve the complete log file,
   not a UI buffer.
4. Use the existing analysis tool to compare every payload bit against Cmd20 b5,
   classify startup-only frames, and measure lead/lag and cadence.

Success is a repeatable non-Cmd20 field whose value predicts or follows b5 with a
temperature transform, or a startup-only configuration bit associated with later
behavior. A null result materially strengthens the “no F1/F2 twin” model. This is
more informative than repeating the lost B0 attempt because it first closes the
corpus gaps (startup, duration, multiple transitions, complete persistence) without
assuming B0 semantics or risking an undocumented write.

No active write is justified yet. If passive data later leaves B0 as the sole viable
candidate, the already documented one-shot path in
[`002-one-shot-b0-room-temperature-live-test.md`](../experiments/002-one-shot-b0-room-temperature-live-test.md)
can be reconsidered only with capture-to-file verified before the action.

## Decision block

- **Best F1/F2 semantic twin:** no direct twin demonstrated; probable split/projection
  is B0 b5 (write candidate) plus Cmd20 b5 (status candidate).
- **Confidence:** 45% for a split projection; 20% for a true full twin.
- **Best write candidate:** B0 wire byte 5.
- **Confidence:** 25% that it accepts controller/effective temperature; 75% that it
  is merely required state/validation/other.
- **Best status/readback candidate:** Cmd20 wire byte 5.
- **Confidence:** 70% that it is physical or effective room regulation temperature;
  only 35% that it specifically reports the selected/effective source.
- **Probability that no direct F1/F2 twin exists:** 55%.
- **Can the external temperature probably be injected using only current hardware?**
  Not yet; estimated 30%, with no safe evidence-backed mechanism today.
- **Next experiment:** extended, file-backed, cold-boot-to-steady-state passive F1/F2
  capture spanning at least three natural Cmd20 b5 transitions.
- **GO / NO-GO for another active F1/F2 test:** **NO-GO** until that passive capture
  is complete and the logging path is proven to retain TX and acknowledgements.

## Source inventory and independence notes

- Local implementation: `components/samsung_ac/protocol_non_nasa.{h,cpp}` and tests;
  B0 copy origin commit `e3807385d93634062065a5652a3bd8213c23f361`.
- Local protocol review: [`non_nasa_controller_protocol_review.md`](non_nasa_controller_protocol_review.md).
- Local temperature model: [`temperature-model.md`](temperature-model.md).
- Local captures and analysis: `captures/non_nasa/ar09mxpdawk/2026-07-16`,
  `2026-07-30`, and `tools/non_nasa_capture.py`.
- Danny De Gaspari: primary reverse-engineering code/docs, repository head
  `c52af24b60a3d9551bd43c06c1d240e7ee39d0d1`.
- Adam Zegelin: independent code plus timestamped main/sub/indoor captures, commit
  `d636e96f` (current repository head `803fc96e177efc3963e22d1172609b7eab33588b`).
- Pavel Chuchma: independent Java reply parser, repository head
  `fb00e19335a64a8a14dcf1a00f5ac8b5438c1b20`; his Markdown protocol table is a copy
  of Danny and was not counted independently.
- The current repository and TheChristan fork share lineage and were not counted as
  independent protocol evidence. Public searches found no stronger `0x64` mapping in
  the named Node package or other forks/issues/PRs than the primary sources above.

