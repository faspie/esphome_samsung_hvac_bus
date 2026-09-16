# Samsung document corpus index

## Method and citation convention

The original table covers every PDF found under `reference/samsung/manuals/` on
2026-07-29: **26 PDFs / 1,474 PDF pages**. On 2026-07-30 the live official
[Samsung HVAC Downloads](https://www.samsunghvac.com/downloads) catalog was audited
separately. That audit traversed **104 Controls product pages**, found **379 unique
official files**, downloaded **211 English or multilingual candidate PDFs**, then
added **35 Software/Service candidates** (with duplicates retained only once on
disk). The final deduplicated expanded corpus contains **243 PDFs**; full-text search
produced 124 documents with at least one controller,
temperature, addressing, discovery, initialization, or bus-topology hit. The local
expanded corpus is deliberately ignored by Git because Samsung manuals must not be
redistributed. The evidence summary is in
[`external-room-temperature-research.md`](external-room-temperature-research.md#evidence-obtained-from-official-samsung-hvac-downloads).

Both corpora were searched page by page for protocol, controller, gateway,
addressing, diagnostics, and temperature evidence.
Scores mean: 0 = no useful evidence; 5 = directly changes the protocol or external
temperature investigation. “PDF p.” is the physical PDF page, which is used
throughout this research because several files have different printed page numbers.

| File | Title / type | Publication / revision | Product family / hardware | Relevance | Why |
|---|---|---|---|---:|---|
| `Classic_Service_Manual_AQV09-12.pdf` | AQV09/12 service manual | 2007, modified 2010 | Classic RAC indoor/outdoor units | 2 | Sensor inventory, resistance checks, error meanings; no bus mapping (PDF pp. 11, 44, 58-61). |
| `Classic_Service_Manual_AQV18-24.pdf` | AQV18/24 service manual | 2007, modified 2010 | Classic RAC indoor/outdoor units | 2 | Independent confirmation of room, coil, outdoor, and discharge thermistors (PDF pp. 11, 43, 56-59). |
| `Hold_register.pdf` | Cyclogic Modbus Interface Module Register Map - read holding registers | 2016-09-27 | Five Samsung IDUs, Modbus gateway | 5 | Direct read map for set, room, and duct discharge temperatures plus mode/fan/swing (PDF pp. 1-2). |
| `MIM-H03_Installation_Manual.pdf` | MIM-H03 Wi-Fi kit installation manual | Web export dated 2026; source manual revision not stated | MIM-H03, F1/F2, V1/V2, MIM-A00 | 4 | Shows an official F1/F2 client, discovery/rescan, 16-IDU topology, and central-control gate (PDF pp. 6-9). |
| `MRW-TAU_Instllatin+Manual_DB68-12294A-00_L03_230201-D03_Multi+Language.pdf` | MRW-TAU external room sensor installation manual | DB68-12294A-00, 2023-02-01 | MRW-TAU and supported indoor units | 5 | Direct evidence that an optional analog room sensor can replace/reroute ROOM TH, with model/software gating (PDF pp. 1-2). |
| `MWR-WE13_INSTALLATION+MANUAL_DB68-07634A-01_ENGLISH_200928.pdf` | MWR-WE13 wired controller installation manual | DB68-07634A-01, 2020-09-28 | MWR-WE13, IDU/ERV, COM1/COM2 | 5 | Controller hierarchy, COM1/COM2 topology, addressing, sensor monitoring and correction (PDF pp. 6, 8-10, 17-19). |
| `MWR-WE13_USER+MANUAL_DB68-07635A-00_English.pdf` | MWR-WE13 user manual | DB68-07635A-00 | MWR-WE13 | 2 | User-visible control surface; little packet evidence (PDF pp. 8-13). |
| `MWR-WH00+User+manual_English.pdf` | MWR-WH00 user manual | revision not stated | MWR-WH00 | 2 | Confirms user functions and displayed temperature context but not transport semantics (PDF pp. 5-12). |
| `MWR-WH00_Inst+Manual_DB98-31218A-07_200929_ENGLISH.pdf` | MWR-WH00 installation/service manual | DB98-31218A-07, 2020-09-29 | MWR-WH00, IDUs, COM1/COM2 | 5 | Best Samsung source for controller sensor selection, averaging, hierarchy, errors, and service data (PDF pp. 4-14, 18-29). |
| `MWR-WH00_Installation_Manual.pdf` | MWR-WH00 installation manual | DB98-31219A, 2009/2010 | MWR-WH00, IDUs, COM1/COM2 | 5 | Independent earlier edition confirming the WH00 topology and sensor switches (PDF pp. 4-13). |
| `Preset_register.pdf` | Cyclogic Modbus Interface Module Register Map - preset single register | 2016-09-27 | Five Samsung IDUs, Modbus gateway | 5 | Direct write map; critically, room temperature is absent while set/discharge values are writable (PDF pp. 1-2). |
| `SB2021-0001_Service+Bulletin_Programming+ODU+EEPROMs_03192021.pdf` | Service bulletin: programming ODU EEPROMs | 2021-03-19 | Samsung ODU service tool | 1 | Confirms configuration ownership and service programming, not temperature or bus fields (PDF pp. 1-6). |
| `SB2021-0002_Error+History+Retrieval_08112021.pdf` | Service bulletin: error history retrieval | 2021-08-11 | RAC service diagnostics | 1 | Confirms persistent diagnostic history access, not protocol layout (PDF p. 1). |
| `SB2023-0001+Duct+S+with+MIM-A60UN_06222023.pdf` | Service bulletin: Duct S with MIM-A60UN | 2023-06-22 | Duct S, MIM-A60UN | 2 | Shows gateway/option-module compatibility is firmware/model dependent (PDF pp. 1-2). |
| `Service_Guide_E121_C121_Indoor_Room_Thermistor_Error_02052025.pdf` | E121/C121 service guide | 2025-02-05 | Indoor ROOM TH circuit | 4 | Direct, current definition of the indoor room thermistor as a distinct diagnostic sensor (PDF p. 1). |
| `Service_Guide_E145_C145_Indoor_Outlet2_Temp_Sensor_Error_03172025.pdf` | E145/C145 service guide | 2025-03-17 | Indoor outlet-2 sensor | 3 | Proves some IDUs contain a second heat-exchanger outlet sensor (PDF p. 1). |
| `Service_Guide_E147_C147_Indoor_Inlet2_Temp_Sensor_Pipe_03172025.pdf` | E147/C147 service guide | 2025-03-17 | Indoor inlet-2 sensor | 3 | Proves some IDUs contain a second heat-exchanger inlet sensor (PDF p. 1). |
| `Service_Manual_FJM_AJ0B_AC-00261E_2021.pdf` | FJM service manual | AC-00261E, 2021 | AJ0B FJM indoor/outdoor systems | 4 | Rich multi-sensor/error inventory and option/controller architecture (PDF pp. 38-44, 89-104, 126-135). |
| `Service_Manual_Smart_Whisper_AR09-24_KSWSJWK_2016.pdf` | Smart Whisper RAC service manual | 2016 | AR09-24 KSWSJWK | 4 | Closest board-family evidence for ROOM TH, EVA-in, outdoor and discharge sensors (PDF pp. 9-12, 78-91, 113-124). |
| `Service_Manual_Whisper_WiFi_AR09-24_HSFSJWK.pdf` | Whisper Wi-Fi RAC service manual | revision not stated | AR09-24 HSFSJWK, Wi-Fi option | 4 | Independent sensor inventory plus Wi-Fi/controller board architecture (PDF pp. 9-12, 96-108, 126-141). |
| `Service_Manual_Wind-Free_AR18-24_MSWXCWK.pdf` | Wind-Free RAC service manual | revision not stated | AR18-24 MSWXCWK | 3 | Confirms later RAC terminology and ROOM TH/EVA/outdoor/discharge diagnostics (PDF pp. 10-13, 87-104, 111-124). |
| `Servicemanual-Avant-09-24-RAC-eng.pdf` | Avant RAC service manual | 2019-10-28 | AR09-24 Avant RAC | 3 | Confirms C121/C221/C231/C251 sensor separation in a later RAC family (PDF pp. 9-12, 74-83). |
| `User-Manual-IN770SAMxxxO000_1.03.pdf` | Intesis Samsung NASA gateway user manual | v1.0.3, 2023-07-20 | IN770 gateway; NASA to Modbus/KNX/BACnet/IP | 5 | Explicit scan/polling behavior and externally exposed NASA variables, including writable KNX ambient temperature (PDF pp. 6-7, 24-43). |
| `[TDB]+2019+SAC+Control+System+Guide+for+NA+(Letter)+Ver.2.4_190725.pdf` | Samsung SAC Control System Guide | v2.4, 2019-07-25 | RAC/FJM/DVM controllers and MIM modules | 4 | Broad product/protocol-generation and controller/gateway topology cross-check (PDF pp. 14-35, 82-119, 184-213). |
| `service-manual-cebu-2020-arxxtxfya.pdf` | Cebu RAC service manual | 2020 family; PDF produced 2023 | ARxxTXFYA | 3 | Independent C121/C122/C123/C221/C231/C251 sensor/error model (PDF pp. 9-12, 58-63). |
| `user-manual-inmbssam001r100.pdf` | Intesis Samsung NASA to Modbus RTU gateway manual | r1.2, 2019-04 | INMBSSAM001R100, one NASA IDU | 5 | Strongest corpus evidence: distinguishes control reference, return sensor, writable external reference, and real setpoint (PDF pp. 8-12). |

## Corpus quality notes

- The two WH00 installation manuals substantially overlap. They are independent
  editions, not independent product mechanisms.
- `Hold_register.pdf` and `Preset_register.pdf` are two views of one Cyclogic map;
  their read/write asymmetry is useful, but they are not independent vendors.
- The two Intesis manuals cover different gateway products. They are third-party
  observations of Samsung NASA behavior, not Samsung packet specifications.
- No PDF defines a NonNASA frame, command number, byte offset, checksum, or Cmd20.
  Any such mapping remains capture-derived.
