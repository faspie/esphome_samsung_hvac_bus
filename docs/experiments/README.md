# Controlled NonNASA experiments

## Purpose

This directory defines repeatable experiments for separating observations from
protocol interpretations. Experiments must be passive unless a plan explicitly says
otherwise. A correlation is evidence for a relationship, not proof of a field's
meaning or of control-loop use.

## Naming and numbering

- Plans use `NNN-short-purpose.md`, with a permanent three-digit number.
- Capture sets use `captures/non_nasa/<model>/<YYYY-MM-DD>/`.
- Files within a set use `NN-short-state.txt`; numbering is execution order.
- Repeated runs append `-runNN`, for example `03-wh00-controller-sensor-run02.txt`.
- Put a completed `metadata.md` beside every capture set, based on
  [metadata-template.md](metadata-template.md).

Do not rename historical captures merely to match this convention. Record any
exception in that set's README or metadata.

## Evidence vocabulary

- **CONFIRMED**: reproduced by a controlled experiment or established by an
  unambiguous authoritative specification.
- **OBSERVED**: present in a named capture, without claiming why it occurred.
- **INFERRED**: the best current explanation of observations, with alternatives
  still possible.
- **UNKNOWN**: evidence is absent or cannot distinguish plausible explanations.

Use these labels exactly in experiment results. Keep implementation names separate
from established wire semantics.

## Required method

1. Write the hypothesis, expected observations, and stop conditions before testing.
2. Change one independent variable at a time. Keep target, mode, fan, power,
   doors/windows, sensor placement, and heat sources fixed unless that variable is
   the stated subject.
3. Synchronize the ESPHome host, Home Assistant host, and any independent logger to
   the same time source. Record timezone and UTC offset. Logs must include timestamps
   with at least one-second resolution; millisecond resolution is preferred.
4. Record start and end timestamps for stabilization and capture periods. Note clock
   error or drift if detected.
5. Preserve the original capture unchanged. Record the command used to acquire or
   export it, firmware commit, configuration, logging flags, bus, attachment point,
   baud/framing, hardware, model and addresses.
6. Record every physical state needed to reproduce the run, including controller
   switch/menu settings and independently measured temperatures.
7. Stabilize before collecting the comparison window. Define the criterion in the
   plan rather than selecting a convenient interval afterward.
8. Repeat a decisive state transition and restore the baseline when practical.

Never assign protocol semantics merely because two values correlate. Check timing,
direction, address, other changed variables, repeated transitions, and competing
hypotheses. A decoded log line is not a raw frame; do not reconstruct unlogged bytes
and present them as captured evidence.

## Capture provenance checklist

Each capture set must identify:

- experiment plan and run operator;
- indoor/outdoor/controller model and relevant assembly or firmware identifiers;
- physical bus and connection point;
- receiver/transceiver and electrical arrangement;
- ESPHome/component version or Git commit and YAML logging settings;
- local timestamp, timezone, UTC offset, synchronization source and clock caveats;
- exact capture/export procedure and whether the file is original or transformed;
- checksums for original files when evidence is published;
- all controlled variables, deviations, disturbances and safety stops.

## Analysis

`tools/non_nasa_capture.py` summarizes and compares current ESPHome NonNASA logs.
For example:

```sh
python3 tools/non_nasa_capture.py summary \
  captures/non_nasa/ar09mxpdawk/2026-07-16/01-baseline-auto-16c.txt

python3 tools/non_nasa_capture.py compare \
  captures/non_nasa/ar09mxpdawk/2026-07-16/01-baseline-auto-16c.txt \
  captures/non_nasa/ar09mxpdawk/2026-07-16/02-ha-target-20c.txt
```

Raw payload positions are zero-based within the logged `raw:` payload, not complete
wire-frame offsets. For decoded commands such as Cmd20, the tool compares named
decoded fields only because current captures omit their raw bytes.
