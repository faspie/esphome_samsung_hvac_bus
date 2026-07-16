# Samsung NonNASA Capture Set

## Test system

Indoor unit:
- Samsung AR09MXPDAWKNEU

Outdoor unit:
- Samsung AR09MXPDAWKXEU

Protocol:
- NonNASA

Addresses:
- Indoor: 0x00
- Outdoor: 0xC8

Hardware:
- ESP32 M5Stack Atom Lite
- M5Stack RS485 Base
- ESPHome 2026.7.0
- UART 9600 8E1

## Capture overview

01-baseline-auto-16c.txt
Baseline after controller registration.

02-ha-target-20c.txt
Target temperature changed from 16 °C to 20 °C using Home Assistant.

03-ir-remote-target-16c.txt
Target temperature changed back to 16 °C using the Samsung IR remote.

04-fan-test-auto-mode.txt
Initial fan-mode experiment while the unit was still in AUTO mode.

05-cool-fan-auto-low-high.txt
Controlled experiment:
- AUTO mode
- COOL mode
- Fan AUTO
- Fan LOW
- Fan HIGH

## Purpose

These captures are intended for protocol analysis of the Samsung NonNASA F1/F2 bus,
with particular focus on future support for an external room-temperature source.
