# Experiment NNN capture metadata

Copy this file to `captures/non_nasa/<model>/<YYYY-MM-DD>/metadata.md` and replace
every placeholder. Use `not available` rather than leaving a field blank.

## Identity and provenance

| Field | Value |
|---|---|
| Experiment plan | `docs/experiments/NNN-short-purpose.md` |
| Date / run ID | `<YYYY-MM-DD / runNN>` |
| Operator | `<name or handle>` |
| Location | `<room/site; redact before publishing if needed>` |
| Indoor model / assembly / firmware | `<exact identifiers>` |
| Outdoor model / assembly / firmware | `<exact identifiers>` |
| Controller / option PBA / harness | `<models and part numbers>` |
| Bus / attachment point | `<F1/F2 COM1, terminals, receive-only status>` |
| Receiver / transceiver / wiring | `<hardware and electrical arrangement>` |
| Baud / framing | `<for example 9600 8E1>` |
| ESPHome version | `<version>` |
| Component Git commit | `<40-character commit>` |
| YAML / logging flags | `<path or pasted minimal relevant configuration>` |
| Raw preflight validator result | `<PASS/FAIL, command, tool commit, summary filename>` |
| Capture method / export command | `<exact procedure>` |
| Original or transformed | `<original/transformed; describe transformation>` |
| Timezone / UTC offset | `<IANA zone and offset>` |
| Clock synchronization / known error | `<source, last sync, estimated error>` |

## Controlled conditions

| State/file | Stabilization start/end | Capture start/end | Indoor sensor °C | WH00/controller °C | HA room °C | Target °C | Mode | Fan | Power | WH00 settings | Notes/disturbances |
|---|---|---|---:|---:|---:|---:|---|---|---|---|---|
| `01-baseline.txt` | `<timestamps>` | `<timestamps>` | | | | | | | | | |
| `02-wh00-indoor-sensor.txt` | `<timestamps>` | `<timestamps>` | | | | | | | | `SW5 OFF; SW6 OFF` | |
| `03-wh00-controller-sensor.txt` | `<timestamps>` | `<timestamps>` | | | | | | | | `SW5 ON; SW6 OFF` | |
| `04-wh00-average.txt` | `<timestamps>` | `<timestamps>` | | | | | | | | `SW6 ON; record SW5` | |
| `05-wh00-indoor-sensor-repeat.txt` | `<timestamps>` | `<timestamps>` | | | | | | | | `SW5 OFF; SW6 OFF` | `<B2 reversibility check>` |

## Files and integrity

| Filename | SHA-256 | Size | Provenance note |
|---|---|---:|---|
| `<capture.txt>` | `<sha256>` | `<bytes>` | `<original logger export>` |

## Deviations and result labels

- Deviations from plan: `<none or details>`
- Safety stops or equipment errors: `<none or details>`
- **CONFIRMED:** `<results or none>`
- **OBSERVED:** `<capture-specific facts>`
- **INFERRED:** `<interpretations and alternatives>`
- **UNKNOWN:** `<remaining ambiguity>`
