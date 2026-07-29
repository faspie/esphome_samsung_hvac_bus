# Experiment 001 raw-capture preflight metadata

## Identity and provenance

| Field | Value |
|---|---|
| Experiment plan | `docs/experiments/001-wh00-temperature-source.md` (raw-capture preflight only; no WH00 test performed) |
| Date / run ID | `2026-07-28 / preflight` |
| Operator | Fabian |
| Location | not available |
| Indoor model / assembly / firmware | Samsung AR09MXPDAWKNEU; assembly and firmware not available |
| Outdoor model / assembly / firmware | Samsung AR09MXPDAWKXEU; assembly and firmware not available |
| Controller / option PBA / harness | Existing installation; exact identifiers not available; WH00 was not manipulated |
| Bus / attachment point | Samsung NonNASA F1/F2 bus; attachment details not available |
| Receiver / transceiver / wiring | ESP32 M5Stack Atom Lite with M5Stack RS485 Base; wiring details not available |
| Baud / framing | 9600 8E1 |
| ESPHome version | Device Builder add-on 2026.7.2 |
| Component Git commit | `0ce3c42a28382be7e207db65c6f2dbecdf2ea6bd` |
| YAML / logging flags | `/homeassistant/esphome/samsung-klima.yaml`; local source `/config/esphome/local_components/samsung_klima_preflight/components`; `debug_log_messages_raw: true`; existing decoded/on-change/undefined logging retained |
| Raw preflight validator result | PASS; `python3 tools/non_nasa_capture.py validate captures/non_nasa/ar09mxpdawk/2026-07-28/00-preflight.txt`; tool at `76f2f8b0b7d9dc3e52b718466de703717cc6d173`; summary `00-preflight-summary.csv` |
| Capture method / export command | ESPHome Device Builder live logs, then UI download; equivalent CLI capture: `esphome logs /homeassistant/esphome/samsung-klima.yaml --device 192.168.4.187 \| tee /homeassistant/esphome/captures/non_nasa/ar09mxpdawk/2026-07-28/00-preflight.txt` |
| Original or transformed | Original logger export; copied byte-for-byte from `/Users/fabian/Downloads/samsung-klima-logs.txt` |
| Timezone / UTC offset | Europe/Berlin, UTC+02:00 |
| Clock synchronization / known error | Host file time `2026-07-29T17:08:12+0200`; ESPHome log interval `17:06:04`–`17:08:11`; synchronization source and absolute error not available |

## Controlled conditions

| State/file | Stabilization start/end | Capture start/end | Indoor sensor °C | WH00/controller °C | HA room °C | Target °C | Mode | Fan | Power | WH00 settings | Notes/disturbances |
|---|---|---|---:|---:|---:|---:|---|---|---|---|---|
| `00-preflight.txt` | not available | ESPHome log `17:06:04`–`17:08:11` | 21 | not available | not available | 19→20→19 | heat_cool | auto | on | unchanged; not tested | One reversible Home Assistant target-temperature action; two identical 20 °C TX frames (command/retry) and one 19 °C restore TX frame |

## Files and integrity

| Filename | SHA-256 | Size | Provenance note |
|---|---|---:|---|
| `00-preflight.txt` | `65896d76647595781e0c9bcb2f48563e632c6db506258e88853ce069ae7a7e5b` | 451636 bytes | Original ESPHome Device Builder logger export |
| `00-preflight-summary.csv` | recorded by Git | generated deterministically | `python3 tools/non_nasa_capture.py --csv summary ...` |

## Deviations and result labels

- Deviations from plan: Live logging was started and downloaded through the ESPHome Device Builder UI because that interface exposed Install/Logs rather than a terminal command. The capture directory retains the planned session date `2026-07-28`; the downloaded file was saved after midnight and has host mtime `2026-07-29T17:08:12+0200`.
- Safety stops or equipment errors: none.
- **CONFIRMED:** Validator passes all seven requirements. Independent parsing found 1029 raw records (1026 RX, 3 TX), 103 command-20 records, zero malformed frames, and zero checksum/metadata mismatches.
- **OBSERVED:** The reversible action produced TX frames for 20 °C (twice, consistent with a retry) and restoration to 19 °C. The climate entity was available after capture. A later external state change set the target to 16 °C after the 19 °C restoration had already been verified.
- **INFERRED:** The later 16 °C target is independent of the completed preflight action; its source was not investigated.
- **UNKNOWN:** Absolute ESPHome clock error, exact wiring/attachment details, controller identifiers, and source of the later target change.
