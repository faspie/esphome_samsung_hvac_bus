# One-shot B0 room-temperature live test

## Result

**Classification: UNKNOWN**

The one permitted Home Assistant action was performed, but the Device Builder
download omitted the experimental packet. The downloaded log is a 4,999-line
rolling-buffer excerpt beginning 2 minutes 21 seconds after the action and ending
before the requested observation window completed. It therefore cannot establish
whether the B0 left the controller, was accepted, was ignored, or caused a state
change. The experiment was not repeated.

## Experiment description

The firmware at commit `ba801d3541e0247118680573f8f87bd64282ec84`
(`experiment: one-shot B0 room temperature override`) was compiled with
`-DEXPERIMENT_EXTERNAL_ROOM_TEMP`. Full decoded and raw protocol logging was
enabled. The intended one-shot changes only B0 payload byte 5 from the current
room temperature to current room temperature +2 °C before checksum generation.

No frame was injected or replayed. Exactly one ordinary Home Assistant control
action was made: the Samsung target temperature increment button was pressed once,
changing the target from 16 °C to 17 °C. No further HVAC control action was made.

## Timeline

All wall-clock timestamps are 2026-07-30 CEST (UTC+02:00).

| Time | Event |
|---|---|
| 22:55:28.867 | ESPHome compilation started. |
| 22:58:06.602 | Compilation completed with exit code 0. |
| 22:58:06.610 | OTA upload started. |
| 22:58:16.035 | OTA upload completed with exit code 0. |
| 22:58:16.077 | Device reappeared through mDNS with firmware hash changed from `4bb72e1a` to `6d780b0c`; the Device Builder log view opened automatically. |
| 23:03:28 | At least five minutes had elapsed since OTA completion without a climate control action. |
| 23:04:05.039–23:04:05.658 | The single Home Assistant increment action was performed. The UI then reported target 17 °C. |
| 23:14:14 | Ten minutes of passive wall-clock observation after the action completed. |
| 23:14 | The log was downloaded and found to retain only 23:06:26.331–23:08:38.673. |

## Capture integrity

The retained raw capture is:

`captures/non_nasa/ar09mxpdawk/2026-07-30/01-one-shot-b0-incomplete-ui-buffer.txt`

It contains 4,999 lines, 455,960 bytes, and 1,068 `NONNASA_RAW` records. Its
first raw record is at 23:06:26.331 (`ts_ms=490609`) and its last raw record is at
23:08:38.558 (`ts_ms=622833`), a retained span of about 132.2 seconds. It has RX
records only. The repository capture validator passes complete Cmd20, known and
unknown command, checksum, timestamp, and RX checks, but fails the TX-direction
check.

The retained excerpt is internally complete for its span, but it is not a complete
record of this experiment. It excludes the baseline, the 23:04:05 action, the B0
transmission and experimental log messages, and the remainder of the ten-minute
post-action window. This is a capture-tool failure, not evidence that those events
did not occur.

## Transmitted B0 and checksum

The transmitted B0, original payload, modified payload, original room
temperature, modified room temperature, and checksum are **not recoverable from
the retained capture**. There is no TX or B0 record in the downloaded excerpt.
Consequently, the following questions cannot be answered from captured evidence:

- whether exactly one packet was modified;
- whether only byte 5 changed;
- whether the transmitted checksum was correct;
- whether retries occurred around the transmission; and
- whether later B0 packets reverted automatically.

The one-shot implementation allows at most one modification per boot, but that
code property is not a substitute for live capture evidence.

## Retained subsequent traffic

All 1,068 retained raw frames have `checksum=OK`. No checksum failure, protocol
error, NACK, retry, or retransmission message occurs in the retained span. Four
periodic `update` warnings occur at roughly 30-second intervals; these are normal
component update messages, not protocol errors.

The excerpt contains 107 raw Cmd20 packets. They consistently report power on,
Auto/Heat-Cool mode (`mode=22`), automatic fan (`fanspeed=0`), target 17 °C,
pipe-in 11 °C, and pipe-out 12 °C. Room temperature changes from 18 °C to 19 °C.
Other retained command types include `1c`, `21`, `23`, `24`, `25`, `28`, `2d`,
`2f`, `40`, `80`, `82`, `88`, `8d`, `8f`, `a9`, `c0`, `c1`, `c2`, `c3`, `c5`,
`c6`, `c9`, `d1`, `ef`, `f0`, `f1`, `f3`, `f4`, `f5`, and `f8`. No Cmd54 is
present in the retained span. The outdoor `c0` status reports compressor on and
no outdoor error; decoded `f0` reports no outdoor error code. These observations
show stable subsequent communication only; the missing before/action interval
prevents a causal before/after comparison.

## Raw excerpts

First retained Cmd20:

```text
[23:06:27.046][I][samsung_ac:052]: NONNASA_RAW ts_ms=491321 dir=RX src=00 dst=c8 cmd=20 checksum=OK frame=3200c820484942f8a21c0043ae34
[23:06:27.046][D][samsung_ac:877]: RECV: {src:00;dst:c8;cmd:20;command20:{target_temp:17°C; room_temp:18°C; pipe_in:11°C; pipe_out:12°C; power:1; wind_direction:31; fanspeed:0; mode:22}}
```

Last retained Cmd20:

```text
[23:08:38.558][I][samsung_ac:052]: NONNASA_RAW ts_ms=622833 dir=RX src=00 dst=c8 cmd=20 checksum=OK frame=3200c820484a42f8a21c0043ad34
[23:08:38.561][D][samsung_ac:877]: RECV: {src:00;dst:c8;cmd:20;command20:{target_temp:17°C; room_temp:19°C; pipe_in:11°C; pipe_out:12°C; power:1; wind_direction:31; fanspeed:0; mode:22}}
```

Representative retained outdoor status:

```text
NONNASA_RAW ... dir=RX src=c8 dst=00 cmd=c0 checksum=OK ...
RECV: {src:c8;dst:00;cmd:c0;commandC0:{... ou_compressor:1; ... ou_error_code:00; ...}}
```

## Physical behaviour

The retained telemetry shows the unit remained powered, the compressor status was
on, and inverter power was approximately 451–465 W during the retained span. No
direct physical observation was recorded, and the usable baseline is missing.
Whether compressor demand, fan behaviour, operating state, regulation, or other
HVAC behaviour changed because of B0 byte 5 therefore cannot be determined.

## Conclusions

1. Packet left the controller: unknown; the relevant TX record was dropped.
2. Packet accepted: unknown; no time-correlated ACK/NACK evidence was retained.
3. Packet ignored: unknown.
4. Protocol state changed: not established. Later retained traffic is stable and
   reports the requested 17 °C target, but no causal comparison is possible.
5. HVAC behaviour changed: unknown from the available evidence.
6. B0 hypothesis: neither strengthened nor weakened.
7. Next experiment: first validate a capture path that writes continuously to a
   file without a rolling UI limit, using a non-experimental boot and ordinary
   control action. Only after that capture path proves it retains baseline, TX,
   and at least ten minutes of post-action traffic should a separately authorized
   B0 experiment be considered.

No protocol code was changed during execution, and the live experiment was not
repeated after the evidence loss was discovered.
