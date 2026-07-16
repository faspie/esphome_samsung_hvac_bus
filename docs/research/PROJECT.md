# External Room Temperature Support

## Hardware

- Samsung AR09MXPDAWKNEU
- Outdoor AR09MXPDAWKXEU
- NonNASA protocol
- Indoor address: 0x00
- Outdoor address: 0xC8
- ESP32 Atom Lite
- RS485 Base

## Current Status

Communication works.

Reading and writing of climate parameters works.

## Long-term Goal

Inject an external room temperature into the Samsung controller.

Samsung shall continue to control:

- compressor
- inverter
- fan speed
- defrost
- protection algorithms

No Home Assistant thermostat replacement.

## Research Questions

- Does NonNASA support an external room temperature?
- Is such functionality already documented?
- Where should it be implemented?
- Can it be implemented in a generic way suitable for upstream?
