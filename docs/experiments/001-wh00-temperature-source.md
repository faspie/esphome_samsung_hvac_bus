# Experiment 001: WH00 temperature source versus F1/F2

## Question and scope

Determine whether changing the MWR-WH00 temperature-source selection changes any
observable F1/F2 NonNASA command or field, especially Cmd20. This is a receive-only
experiment: do not add protocol writes or change production protocol behavior.

Samsung documentation reviewed in this repository uses these established switch
states:

- **SW5 OFF**: indoor-unit sensor;
- **SW5 ON**: wired remote controller sensor;
- **SW6 ON**: average of indoor-unit and wired-controller sensors.

The manuals establish that these settings are used “for the indoor unit control.”
They do not establish how averaging interacts with SW5 at wire level, whether this
indoor firmware supports the options, or which F1/F2 field carries the result. Record
the actual SW5 position during the SW6 test; do not invent a precedence rule.

## Safety and prerequisites

- Confirm the MWR-WH00, option PBA and harness are compatible with the exact indoor
  assembly. Install or change wiring only while safely de-energized and follow the
  Samsung installation procedure.
- Change DIP switches only as the WH00 instructions require. Record any power cycle
  or controller reinitialization; treat it as a disturbance and wait again.
- Use gentle, dry, electrically safe warming or cooling. Do not heat the controller,
  thermistor or plastic beyond their specified ambient range; do not use condensation-
  producing methods. Stop if the unit reports an error or behaves unexpectedly.
- Configure ESPHome timestamps and preserve the original F1/F2 log. Prefer
  `debug_log_messages: true`, `debug_log_undefined_messages: true`, and
  `debug_log_messages_raw: true` from a component revision that emits
  `NONNASA_RAW` records.

## Mandatory raw-capture preflight (before state B)

Do not connect the WH00 until a dry run on the existing AC passes. Build and install
this component revision with the following existing option (no new YAML key is used):

```yaml
samsung_ac:
  debug_log_messages_raw: true
```

Keep the current HVAC configuration otherwise unchanged. Start a timestamped ESPHome
log capture, let normal traffic run, and operate one ordinary Home Assistant control
once so an actual TX frame is present. Continue until an unknown command appears.
From the repository root, use the same YAML file and device target as the current
installation (replace the angle-bracket values only):

```sh
esphome run <existing-config.yaml>
mkdir -p captures/non_nasa/ar09mxpdawk/<YYYY-MM-DD>
esphome logs <existing-config.yaml> --device <device-name-or-IP> \
  | tee captures/non_nasa/ar09mxpdawk/<YYYY-MM-DD>/00-preflight.txt
```

Stop logging with Ctrl-C only after normal RX traffic, one ordinary control action,
and at least one unknown command have been observed. Then run:

```sh
python3 tools/non_nasa_capture.py validate captures/non_nasa/ar09mxpdawk/<YYYY-MM-DD>/00-preflight.txt
python3 tools/non_nasa_capture.py --csv summary captures/non_nasa/ar09mxpdawk/<YYYY-MM-DD>/00-preflight.txt \
  > captures/non_nasa/ar09mxpdawk/<YYYY-MM-DD>/00-preflight-summary.csv
```

Acceptance is objective: the validator must exit 0 and report PASS for complete
Cmd20, another complete known command, a complete unknown command, checksum
bytes/validity, timestamps, RX, and TX. In addition, inspect the summary to confirm
every `frame` is 14 bytes (`b0`–`b13`) and retain the original log. Any FAIL, malformed
line, absent direction, or truncated frame is **NO-GO**. Fix capture first; state B
must not begin and the WH00 must remain disconnected.

## Controlled setup

Keep the target temperature, operating mode, fan setting, power state, airflow,
doors/windows and other heat sources fixed throughout all states. Use the same sensor
positions and measurement instruments. Record the independently measured indoor
ROOM-TH vicinity temperature and WH00 controller temperature.

Create a stable **5–8 °C** separation between the indoor ROOM-TH sensor environment
and the WH00 controller sensor when practical and safe. The separation, not its sign,
is important. Do not perturb both sensors. If 5 °C cannot be reached safely, record
the achieved separation and uncertainty rather than forcing it.

Recommended stabilization: wait at least **15 minutes after each setting or thermal
change**, then require both independent readings to remain within **±0.5 °C for five
continuous minutes**. After that criterion, capture at least **five minutes**. If the
criterion is not reached after 30 minutes, capture the non-stable state but label the
run and temperature trend explicitly.

## States and filenames

Use `captures/non_nasa/ar09mxpdawk/<YYYY-MM-DD>/` for this system:

| Order | State | Filename | Single intended change |
|---:|---|---|---|
| A | Current baseline without WH00 influence/current configuration | `01-baseline.txt` | Reference state |
| B | WH00 connected; indoor-unit sensor selected | `02-wh00-indoor-sensor.txt` | WH00 present, SW5 OFF and SW6 OFF |
| C | WH00 wired remote controller sensor selected | `03-wh00-controller-sensor.txt` | SW5 ON, SW6 OFF |
| D | WH00 averaging selected | `04-wh00-average.txt` | SW6 ON; record SW5 position |
| B2 | Return to indoor-unit sensor | `05-wh00-indoor-sensor-repeat.txt` | Reproduce B and test reversibility |

If connecting the WH00 itself changes more than one condition, treat A→B as a setup
comparison, not evidence about sensor selection. The decisive comparisons are B→C,
C→D and D→B2.

State A is not complete until the separate `00-preflight.txt` above passes. The
preflight is a tooling/evidence check, not an experimental state and must occur before
the WH00 is installed or state B begins.

For every state complete the metadata table with independent indoor temperature,
WH00/controller temperature if available, Home Assistant room temperature, target,
mode, fan, on/off, exact SW5/SW6 settings, stabilization and capture start/end times,
and capture filename. Also note compressor/fan behavior, but do not change settings to
provoke it during a comparison window.

## Hypotheses for Cmd20

Current code decodes complete-frame byte 5 of Cmd20 as `room_temp` and publishes it
to Home Assistant. Existing captures show it changing independently from target
temperature, but do not establish its physical source.

| Hypothesis | Supporting observation | Falsifying observation |
|---|---|---|
| **H1:** byte 5 reports physical indoor ROOM-TH | Across repeated B/C/D transitions it follows the independently measured indoor sensor, including when regulation demonstrably follows the separated WH00 sensor. | It reproducibly moves toward the WH00 sensor in C or toward the expected average in D while indoor ROOM-TH remains stable. |
| **H2:** byte 5 reports effective control temperature after WH00 selection | B follows indoor; C follows WH00; D lies near the documented average, with repeat B2 restoring the indoor value and appropriate lag accounted for. | Regulation clearly changes source but byte 5 remains tied to indoor ROOM-TH, or byte 5 follows neither selected source reproducibly. |
| **H3:** byte 5 reports another processed/internal temperature | It reproducibly differs from both physical inputs and their average, for example by stable filtering, offset, clipping or state-dependent behavior. | It consistently tracks H1 or H2 predictions within measurement resolution and expected lag across repeated transitions. |

A single coincident value supports none of these hypotheses. Compare trajectories and
repeat transitions. “Regulation follows” needs behavioral evidence such as a repeatable
change in demand with fixed target and separated sensors; Cmd20 correlation alone does
not prove which temperature the control loop uses.

## Cmd20 evidence boundary

- **Wire positions:** a NonNASA frame begins `0x32`; current parser indexes source at
  byte 1, destination at byte 2 and command at byte 3. For command `0x20`, complete-
  frame byte 4 is target temperature, byte 5 is the field named `room_temp`, byte 6 is
  `pipe_in`, byte 7 combines wind direction and fan speed, byte 8 combines power and
  mode, bytes 9–10 are ignored/unknown, and byte 11 is `pipe_out`. Bytes 12 and 13 are
  checksum/end framing in the current 14-byte parser model.
- **Implementation decoding:** bytes 4, 5, 6 and 11 use `Temperature::decode()`;
  byte 5 is published through `set_room_temperature()` and copied unchanged into
  outgoing B0 state-preserving requests.
- **Observed correlation:** 2026-07-16 decoded captures show the value named
  `room_temp` varying independently of target temperature and behaving like an indoor
  temperature. Those files omit raw Cmd20 bytes, so they are not byte-for-byte proof.
- **Assumptions:** “room temperature” is an implementation label. “Physical ROOM-TH”
  and “effective regulation input” are both unproven interpretations.
- **Unknown:** sensor provenance, filtering/offset/rounding, selection-change latency,
  control-loop use, and whether WH00 selection exposes other F1/F2 commands or bytes.

## Decision tree after capture

- **Case A — Cmd20 follows WH00 controller temperature:** conclude only that indoor
  firmware propagates the selected external temperature into its normal reported
  state. Next characterize COM2 selection and search passively for an equivalent
  generic F1/F2 mechanism; do not infer or transmit a write.
- **Case B — regulation follows WH00 but Cmd20 follows ROOM-TH:** F1/F2 monitoring does
  not expose effective control temperature through Cmd20. Prioritize synchronized
  COM2 capture and behavioral measurements.
- **Case C — no measurable behavioral difference:** verify WH00/option-PBA/model
  compatibility, switch application, restart requirements, achieved temperature
  separation and stabilization before making any protocol claim.
- **Case D — other F1/F2 commands or bytes change reproducibly:** repeat B/C/B and
  B/D/B while holding temperatures fixed, then prioritize those positions for
  controlled reverse engineering. Correlation is not yet semantics.

Run the capture comparator on all pairs and commit its deterministic output beside
the captures as derived evidence, clearly labeled with tool commit and command line.
