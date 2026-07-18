# Samsung NonNASA protocol inventory

This document inventories the NonNASA protocol knowledge present in this repository.
It is a descriptive reverse-engineering reference. It does not authorize transmitting
undocumented values or treating hypothesis and unknown fields as writable. The
machine-readable companion is
[`protocol.yaml`](protocol.yaml).

## Scope and evidence policy

The inventory is based only on:

- `components/samsung_ac/protocol_non_nasa.{h,cpp}`;
- `test/main_test_non_nasa.cpp`;
- repository history for those files;
- `captures/non_nasa/ar09mxpdawk/2026-07-16/*.txt`;
- the research documents under `docs/research/`.

No field meaning is inferred merely from a changing byte. Captures establish that a
frame or value was observed; controlled captures can establish a relationship between
a user action and a decoded field. Code and tests establish what the repository
currently assumes, but do not by themselves prove the vendor meaning of a field.

The 2026-07-16 capture corpus contains decoded log records rather than original raw
frames for decoded commands. Capture-derived parser fixtures reproduce the recorded
decoded values, set decoder-ignored bytes to zero and calculate valid checksums; they
are not byte-for-byte capture replays.

Confidence labels:

- **Confirmed**: demonstrated by controlled captures or unambiguous frame behavior in
  captures and implementation history.
- **Strong evidence**: implemented and tested, with supporting captures or repeated
  operational behavior, but without complete independent validation.
- **Hypothesis**: a named interpretation exists in code/history but has not been
  adequately validated. Such fields must not be used for new writes.
- **Unknown**: the repository has no supported semantic interpretation.

### Interpretation boundaries

- An observed byte or bit position is wire evidence; its name may still be an
  implementation-derived label rather than a vendor-defined meaning.
- Values marked **Hypothesis** retain the current implementation terminology without
  claiming Samsung-official semantics.
- Values marked **Unknown** have no supported semantic interpretation.
- Calculated power is a derived quantity. Cumulative energy is locally integrated and
  is not present in a NonNASA frame.

## Frame and address model

All frames accepted by the current decoder are exactly 14 bytes:

| Byte | Meaning | Confidence |
|---:|---|---|
| 0 | Start marker `0x32` | Confirmed |
| 1 | Source address | Confirmed |
| 2 | Destination address | Confirmed |
| 3 | Command | Confirmed |
| 4–11 | Command payload | Confirmed |
| 12 | XOR of bytes 1–11 | Confirmed |
| 13 | End marker `0x34` | Confirmed |

Addresses observed in the 2026-07-16 capture set are:

| Address | Repository role | Evidence |
|---:|---|---|
| `0x00` | Indoor unit | Capture README, captures and address classification code |
| `0xC8` | Outdoor unit | Capture README, captures and control-flow code |
| `0xD0` | Controller address used by this implementation | Encoder and captures addressed to `0xD0` |
| `0xAD` | Broadcast destination used for registration traffic | Captures and keepalive handler |
| `0xF0` | Receiver of periodic `0x8D` frames | Captures; semantic receiver role is Unknown |

The labels above describe repository usage. They are not a complete Samsung address
registry.

### Temperature representations

The receive-side `Temperature::decode()` representation is:

- bit 7 clear: Celsius value = raw byte − 55;
- bit 7 set: Fahrenheit value = raw byte − 128.

The `0xB0` encoder uses a different command-specific representation. For Celsius it
writes the numeric value directly. Consequently, receive-side temperature fields and
`0xB0` temperature fields must not share a byte-layout definition merely because they
share the C++ `Temperature` type.

## Command overview

“Decoded” means that the parser assigns named fields. “Consumed” means that
`process_non_nasa_packet()` publishes state or changes protocol control flow.

| Command | Observed direction | Repository meaning | Parser | Consumer | Capture availability |
|---:|---|---|---|---|---|
| `0x1C` | indoor → outdoor | Unknown | Raw | None | 4 files |
| `0x20` | indoor → outdoor | Indoor state/status | Decoded | Climate state, EVA temperatures, backup acknowledgement | All 5 files |
| `0x21` | indoor → outdoor | Unknown | Raw | None | All 5 files |
| `0x23` | indoor → outdoor | Unknown | Raw | None | All 5 files |
| `0x24` | indoor → outdoor | Unknown | Raw | None | 4 files |
| `0x25` | indoor → outdoor | Unknown | Raw | None | 4 files |
| `0x28` | indoor → outdoor | Unknown | Raw | None | 4 files |
| `0x2D` | indoor → outdoor | Unknown | Raw | None | 4 files |
| `0x2F` | indoor → outdoor | Unknown | Raw | None | All 5 files |
| `0x40` | indoor → outdoor | Unknown | Raw | None | 4 files |
| `0x54` | indoor → controller | Control acknowledgement | Raw | Clears sent requests for sender | No 2026-07-16 capture; tests/history only |
| `0x80` | outdoor → indoor | Unknown | Raw | None | All 5 files |
| `0x82` | outdoor → indoor | Unknown | Raw | None | All 5 files |
| `0x88` | outdoor → indoor | Unknown | Raw | None | 4 files |
| `0x8D` | outdoor → indoor or `0xF0` | Electrical telemetry | Decoded | Current, voltage, calculated power and integrated energy | All 5 files |
| `0x8F` | outdoor → indoor | Unknown | Raw | None | 4 files |
| `0xA9` | outdoor → indoor | Unknown | Raw | None | 4 files |
| `0xB0` | controller → indoor | Control request | Encode only | Target, mode, fan, power and swing writes | Tests/history; outgoing raw frames absent from capture set |
| `0xC0` | outdoor → indoor | Outdoor status/temperatures | Decoded | Outdoor temperature only | All 5 files |
| `0xC1` | outdoor → indoor | Outdoor sump temperature | Decoded | None | All 5 files |
| `0xC2` | outdoor → indoor | Unknown | Raw | None | All 5 files |
| `0xC3` | outdoor → indoor | Unknown | Raw | None | All 5 files |
| `0xC5` | outdoor → indoor | Unknown | Raw | None | 4 files |
| `0xC6` | outdoor → controller | Controller transmit opportunity/status | Decoded | Registration state and queued-control scheduling | All 5 files |
| `0xC9` | outdoor → indoor | Unknown | Raw | None | 4 files |
| `0xD1` | outdoor → broadcast; controller → outdoor | Registration traffic | Raw receive; encode registration | Keepalive trigger; controller registration | All 5 files for outdoor broadcast |
| `0xEF` | both indoor → outdoor and outdoor → indoor | Unknown | Raw | None | 4 files |
| `0xF0` | outdoor → indoor | Protection, frequency, fan and error status | Decoded | Error code only | 4 files |
| `0xF1` | outdoor → indoor | Four EEV values | Decoded | None | 4 files |
| `0xF3` | outdoor → indoor | Inverter/capacity/electrical telemetry | Decoded | None | 4 files |
| `0xF4` | outdoor → indoor | Unknown | Raw | None | 4 files |
| `0xF5` | outdoor → indoor | Unknown | Raw | None | 4 files |
| `0xF8` | outdoor → indoor | Unknown | Raw by design | None | 4 files |

Capture file counts are summarized here for readability. Exact file references and
field layouts are in the YAML specification.

## Decoded and transmitted commands

### `0x20` — indoor state/status

Direction in the available captures is `0x00` indoor → `0xC8` outdoor. The controlled
captures confirm changes in target temperature, operating mode, fan speed and swing.
The room-temperature byte changes independently from those control changes in the
capture set, supporting its interpretation as an indoor-unit measurement.

Payload:

| Byte | Bits | Field | Confidence | Current use |
|---:|---:|---|---|---|
| 4 | 7:0 | Target temperature, receive temperature encoding | Confirmed | Published; request matching |
| 5 | 7:0 | Room temperature, receive temperature encoding | Strong evidence | Published; copied into later `0xB0` |
| 6 | 7:0 | Indoor pipe/EVA-in temperature | Strong evidence | Published as indoor EVA-in |
| 7 | 7:3 | Wind direction | Confirmed for `0x1A`, `0x1B`, `0x1C`, `0x1F`; zero normalized to stop by code | Published as swing; request matching |
| 7 | 2:0 | Fan speed | Confirmed for auto, low and high in this capture set; medium/fresh from code/history | Published; request matching |
| 8 | 7 | Power | Strong evidence | Published; request matching |
| 8 | 5:0 | Operating mode | Confirmed for auto and cool in this capture set; other values from code/history | Published; request matching |
| 9 | 7:0 | Unknown | Unknown | Ignored |
| 10 | 7:0 | Unknown | Unknown | Ignored |
| 11 | 7:0 | Indoor pipe/EVA-out temperature | Strong evidence | Published as indoor EVA-out |

The implementation treats a matching `0x20` as a backup acknowledgement for a sent
`0xB0`. Matching excludes room and pipe temperatures and includes target, fan, mode,
power and swing. While a nonmatching request is pending, normal climate state is
suppressed, but pipe/EVA temperatures continue to be published.

Missing information:

- meaning of bytes 9 and 10;
- complete validation of Fahrenheit behavior on real hardware;
- complete mode and fan enum validation;
- whether byte 5 can ever represent an externally selected sensor on this F1/F2 bus.

### `0x54` — control acknowledgement

The implementation recognizes frames addressed to `0xD0` and removes every sent
request whose destination matches the acknowledgement sender. The payload is stored
raw and is not compared. The source comment says it repeats the sent control data, but
this is not demonstrated by the current capture set and is therefore a hypothesis.

Missing information:

- a raw capture paired with its exact `0xB0`;
- whether an acknowledgement identifies one request or a complete device state;
- payload layout and failure indications.

### `0xB0` — control request

This frame is generated by the repository from controller `0xD0` to an indoor address.

| Byte | Bits | Field | Confidence |
|---:|---:|---|---|
| 4 | 7:0 | Wind direction: stop `0x1F`, vertical `0x1A`, horizontal `0x1B`, four-way `0x1C` | Strong evidence; swing behavior is covered by history/tests |
| 5 | 7:0 | Room-temperature value copied from latest `0x20` | Strong evidence that copying is required for ordinary control; writable external-reference semantics are Unknown |
| 6 | 7:5 | Fan: auto `0x00`, low `0x40`, medium `0x80`, high/fresh `0xA0` | Strong evidence |
| 6 | 4:0 | Numeric target temperature | Confirmed by encoder tests and working control history |
| 7 | 7:0 | Requested mode: auto 0, cool 1, dry 2, fan 3, heat 4 | Strong evidence |
| 8 | 7:4 | Power/control prefix: off `0xC`, on `0xF` | Strong evidence |
| 8 | 3:0 | Controller scope: normal `0x4`; code notes individual `0x6` but never enables it | `0x4` strong evidence; `0x6` hypothesis |
| 9 | 7:0 | Constant `0x21` in current encoder | Strong evidence for current implementation; semantic meaning Unknown |
| 10–11 | 7:0 | Constant zero in current encoder | Strong evidence for current implementation; semantic meaning Unknown |

The `room_temperature` value is preservation state, not a public write parameter.
Repository history commit `e380738` introduced it with uncertainty, and the current
captures do not demonstrate external-temperature injection.

### `0xC0` — outdoor status

Direction is outdoor → indoor in all available captures.

| Byte | Bits | Implemented field | Confidence |
|---:|---:|---|---|
| 4 | 7:0 | Outdoor-unit operation mode | Hypothesis; numeric value decoded but enum meaning unvalidated |
| 5 | 7:0 | Unknown | Unknown |
| 6 | 7 | Four-way valve | Hypothesis |
| 6 | 5 | Hot-gas bypass | Hypothesis |
| 6 | 2 | Compressor | Hypothesis |
| 7 | 1:0 | Outdoor AC fan value | Hypothesis; code stores the two-bit value in `bool` |
| 8 | 7:0 | Outdoor temperature | Strong evidence; published and tested |
| 9 | 7:0 | Unknown | Unknown |
| 10 | 7:0 | Discharge temperature | Hypothesis |
| 11 | 7:0 | Condenser-mid temperature | Hypothesis |

Only outdoor temperature is exposed. Other semantic names originate in code/history
and lack controlled captures in this branch.

### `0xC1` — outdoor sump temperature

Byte 8 is decoded using the receive temperature representation and named
`outdoor_unit_sump_temp`. The field is not consumed or exposed. Its semantic meaning
is a hypothesis; the capture set does not contain a controlled sump-temperature test.

### `0xC6` — controller transmit opportunity

Available captures repeatedly show `0xC8` → `0xD0`, byte 4 equal to `0x01`. The
implementation marks the controller registered and schedules queued `0xB0` requests
only for that source, destination and nonzero byte.

Calling the field `control_status` is repository terminology. The demonstrated
behavior as a transmit opportunity following registration is strong evidence; the
meaning of values other than zero and one is Unknown.

### `0xD1` — registration traffic

Two forms are known:

- observed outdoor `0xC8` → broadcast `0xAD`, with byte 4 `0xFE`;
- generated controller `0xD0` → outdoor `0xC8`, with byte 4 `0xD2` and bytes 5–11 zero.

The implementation calls `0xD2` a controller device type. Operational registration is
supported by the subsequent `0xC6` traffic, but the complete command and device-type
registries are Unknown. The odd-byte keepalive condition applied to the broadcast
payload is explicitly described as unknown in source.

### `0x8D` — electrical telemetry

Direction is outdoor → indoor and outdoor → `0xF0` in the capture set.

| Byte | Field | Current formula | Confidence |
|---:|---|---|---|
| 8 | Inverter current | raw ÷ 10 before an additional entity filter | Hypothesis |
| 10 | Inverter voltage | raw × 2 V | Hypothesis |
| derived | Inverter power | decoded current × 0.1 × decoded voltage | Hypothesis |

The byte positions and formula are implemented and tested, but the repository contains
no controlled electrical measurement validating the scaling. Cumulative energy is not
a protocol field; it is locally integrated from calculated power.

### `0xF0` — outdoor protection and inverter status

| Byte | Bits | Implemented field | Confidence |
|---:|---:|---|---|
| 4 | 7 | Freeze protection | Hypothesis |
| 4 | 6 | Heating overload | Hypothesis |
| 4 | 5 | Defrost control | Hypothesis |
| 4 | 4 | Discharge protection | Hypothesis |
| 4 | 3 | Current control/limiting | Hypothesis |
| 5 | 7:0 | Inverter order frequency, Hz | Hypothesis |
| 6 | 7:0 | Inverter target frequency, Hz | Hypothesis |
| 7 | 7:0 | Inverter current frequency, Hz | Hypothesis |
| 8 | 1:0 | Outdoor BLDC fan value | Hypothesis; code stores it in `bool` |
| 9 | 7:0 | Unknown | Unknown |
| 10 | 7:0 | Outdoor error code | Strong evidence for byte position; code publishes it |
| 11 | 7:0 | Unknown | Unknown |

Only the error code is consumed.

### `0xF1` — EEV values

Bytes 4–11 are decoded as four big-endian 16-bit values named EEV A–D. The grouping is
implemented and unit-tested, but no controlled capture proves the valve mapping,
units or scaling. The field meanings are therefore hypotheses. No values are exposed.

### `0xF3` — inverter/capacity/electrical telemetry

| Byte | Implemented field | Current formula | Confidence |
|---:|---|---|---|
| 4 | Inverter maximum frequency | raw Hz | Hypothesis |
| 5 | Total capacity requirement | raw ÷ 10 kW | Hypothesis |
| 6–7 | Unknown | — | Unknown |
| 8 | Inverter current | raw ÷ 10 before an additional factor in calculated power | Hypothesis |
| 9 | Inverter voltage | raw × 2 V | Hypothesis |
| 10–11 | Unknown | — | Unknown |
| derived | Inverter power | decoded current × 0.1 × decoded voltage | Hypothesis |

Nothing from `0xF3` is consumed. Its voltage byte differs from `0x8D`; that difference
must remain explicit until validated.

### `0xF8`

`0xF8` is named in the enum but intentionally retained as raw data. The available
captures establish direction outdoor → indoor only. All payload semantics are Unknown.

## Observed raw commands

Commands `0x1C`, `0x21`, `0x23`, `0x24`, `0x25`, `0x28`, `0x2D`, `0x2F`, `0x40`,
`0x80`, `0x82`, `0x88`, `0x8F`, `0xA9`, `0xC2`, `0xC3`, `0xC5`, `0xC9`, `0xEF`,
`0xF4` and `0xF5` are present in the capture set but have no decoded fields. Their
payload bytes 4–11 remain Unknown. `0xEF` is observed in both directions; direction
must not be used to assign it an indoor-only or outdoor-only meaning.

## Specification-to-implementation comparison

### Decoded but previously undocumented

Before this inventory, the following layouts existed only in code/tests/history:

- all decoded `0xC0`, `0xC1`, `0xC6`, `0x8D`, `0xF0`, `0xF1` and `0xF3` fields;
- the full `0xB0` request layout;
- `0x54` queue behavior;
- the `0xD1` registration frame;
- the distinction between protocol power and locally integrated cumulative energy.

### Documented by this inventory but not semantically implemented

- all observed raw command IDs listed above;
- unknown bytes and bit ranges in partially decoded commands;
- the outdoor-to-broadcast form of `0xD1`;
- receiver `0xF0` for periodic `0x8D` traffic.

These entries record observations only; they do not propose decoders.

### Shared or coupled decoding logic

- `0x8D` and `0xF3` share the current, voltage and power arithmetic, while retaining
  command-local byte selection: voltage is byte 10 for `0x8D` and byte 9 for `0xF3`.
- Receive temperature decoding is shared across `0x20`, `0xC0` and `0xC1`, while the
  `0xB0` encoder uses command-specific direct numeric values through the same C++ type.
- Fan, mode and swing values have separate receive enums and request-encoding mapping
  functions. This is necessary because the wire representations differ, but the
  relationship currently lives only in C++.
- Request state matching repeats the selected `0x20` control fields instead of using a
  declarative list.

### Inconsistent or lossy naming/types

- `pipe_in`/`pipe_out` are exposed as `indoor_eva_in_temperature` and
  `indoor_eva_out_temperature`.
- `wind_direction` is converted to the public concept of swing.
- `outdoor_unit_ac_fan` and `outdoor_unit_bldc_fan` are declared as `bool` although
  two bits are decoded.
- `inverter_current_a` is published through an additional `0.1` entity filter, so the
  struct value and final entity value do not have the same effective scaling.
- `inverter_power_w` is calculated, not directly decoded.
- `outdoor_cumulative_energy` is locally integrated, not carried by `0x8D`.
- `Cmd54`, `CmdF8` and unknown commands use the same raw union member and expose
  exactly payload bytes 4–11.
- Receive temperatures are stored in an unsigned byte. `0xC0` compensates by casting
  the published outdoor temperature through `int8_t`, while `0x20` pipe temperatures
  do not. Negative-temperature behavior is therefore inconsistent between consumers.

### Remaining test and evidence limitations

- The NonNASA and NASA regression targets compile and pass. Capture-derived fixtures
  cover decoded `0x20`, `0xC0`, `0xC1`, `0xC6`, `0x8D`, `0xF0`, `0xF1` and `0xF3`
  values, but the capture corpus does not contain their original raw frames.
- No real captured `0x54`/`0xB0` pair validates acknowledgement payload correlation.
- No tests validate unknown/reserved bits remain semantically untouched.
- Capture-derived tests verify the current `0xC0`, `0xC1`, `0xF0`, `0xF1` and `0xF3`
  representation, but do not upgrade hypothesis-level meanings.
- `0x8D` tests assert the current implementation’s scaling without an independent
  measured-power fixture.
- A synthetic sentinel fixture verifies the different `0x8D` and `0xF3` voltage byte
  positions; it is not evidence that the scaling or units are correct.
- The negative `0x20` EVA-temperature test expects signed values, but the current
  receive-temperature type stores the decoded value as `uint8_t` and the `0x20`
  consumer does not perform the signed cast used by `0xC0`.
- Request edge-case tests feed `0xB0` frames to the generic decoder, which treats
  unrecognized command payloads as raw; this does not validate a `0xB0` decoder.
- No fixture parses every raw command ID present in the 2026-07-16 capture set.

## Required evidence before extending writes

Future write support must first add paired raw captures with a controlled action,
identify the responsible bus and sender, and demonstrate acknowledgement or resulting
state. Unknown or hypothesis fields in this inventory are not candidates for
speculative writes.
