# Transport and power observations for UFC coverage

The current index has seven source-reviewed designs and 175 connector positions. These observations guide the next electrical and operating-profile decisions. Hardware assembly qualification and exact connected equipment remain part of each coverage case.

## Autosteer CAN

The archived `CAN Ver2` image actually carries the title Teensy 4.1 Triple CAN, schematic REV1.0, dated 2021-04-07. Its P1/P2/P3 connectors expose three separate CAN differential pairs, each with an MCP2562 transceiver, protection and a jumper-controlled 120 ohm termination resistor. P6 exposes nominal 12 V input and common return. Eight numbered contacts are indexed in this scope. [Exact schematic](https://github.com/AgOpenGPS-Official/Boards/blob/c8a3da731059fe27af254af68d6dc0db7dc03939/CANBUS/PCB/Schematic_Teensy%204.1%20CAN%20Ver2_2023-02-23.png).

| Selected source-firmware role | MCU CAN port / physical connector | Configured bit rate |
| --- | --- | --- |
| K_Bus, main tractor/control | CAN1 / P1 | 250 kbit/s, or 500 kbit/s for Brand5/FendtOne |
| ISO_Bus | CAN2 / P2 | 250 kbit/s |
| V_Bus, steering bus | CAN3 / P3 | 250 kbit/s |

The source firmware declares these three ports and configures their bit rates explicitly. Its default compile option selects the AIO target, while its comments describe the CommonRail/Tony target. The two new catalog profiles preserve the alternative Brand selection and retain unknown assembly feasibility. Exact board identity, compile target, installed transceivers, reference wiring and vehicle protocol must be established together. [Port declarations and compile selection](https://github.com/AgOpenGPS-Official/Boards/blob/c8a3da731059fe27af254af68d6dc0db7dc03939/CANBUS/CANBUS%20Firmware/AIO_v4_CANBUS_Firmware/AIO_v4_CANBUS_Firmware.ino), [CAN setup](https://github.com/AgOpenGPS-Official/Boards/blob/c8a3da731059fe27af254af68d6dc0db7dc03939/CANBUS/CANBUS%20Firmware/AIO_v4_CANBUS_Firmware/CAN_All_Brands.ino).

The same firmware uses a 40 ms steering-loop interval, equivalent to a nominal 25 Hz software schedule, and a 20 ms IMU interval. Those constants describe scheduling. Complete command/feedback service rates, bus utilization, maximum latency and data age remain unknown. The catalog therefore retains unknown service metrics alongside the configured CAN bit rates. [Timing constants and loop implementation](https://github.com/AgOpenGPS-Official/Boards/blob/c8a3da731059fe27af254af68d6dc0db7dc03939/CANBUS/CANBUS%20Firmware/AIO_v4_CANBUS_Firmware/AIO_v4_CANBUS_Firmware.ino).

## GNSS connector and power boundary

All 28 contacts of the UM982eb reference J6 connector are indexed. The full 2×14 population and centered 2×10 population are exclusive physical assembly choices with original contact numbering retained. The centered option preserves contacts 5–24, including all three UART pairs. Its excluded contacts include most of the SPI group, the I2C-labelled pair and the RTK/error status contacts. [Reference contact map](https://github.com/NexusCommons/UM982-Evaluation-Board/blob/e97f2071b056385f419c8e12b7e6285a4c6d446d/manufacturing/J6_pinout.csv), [carrier population documentation](https://github.com/NexusCommons/UM982-Evaluation-Board/tree/e97f2071b056385f419c8e12b7e6285a4c6d446d/carrier-footprints).

The manufacturer's UM982eb CH R1.2 manual identifies VIN at J6.6 as 3.2–5 V input. J6.5 LNA_PWR is an external antenna-feed input. Selecting that feed requires removing R59/R74 and fitting R78. Module VCC and module-only current cover a different power boundary. Eval-board input-current capacity, startup demand, boost losses and the actual antenna loads remain open. The LDO schematic's 170 mV at 1 A annotation describes component dropout behavior. [Unicore manual, Table 2-1 and sections3–3.2](https://www.unicorecomm.com/assets/upload/file/UM982eb_User_Manual_CH_R1_2.pdf).

The manufacturer's interface table identifies the UARTs as LVTTL and warns that interface support depends on firmware. The reconstruction also includes legacy UB482 wording. Reserved, SPI and I2C-labelled contacts retain `SP-UNRESOLVED` until the selected receiver and firmware establish an active function. UART baud, GNSS solution frequency, selected message output periods and delivered data age each require their own evidence. The Equipment Interface Index owns the exact receiver profiles. [Equipment Interface Index](https://github.com/NexusCommons/Equipment-Interface-Index), [Unicore interface table](https://www.unicorecomm.com/assets/upload/file/UM982eb_User_Manual_CH_R1_2.pdf).

## Rate and section control

RC12-3 exposes two direction/PWM logic channels and 16 expander outputs for external motor/relay assemblies. Those pins require external driver and relay input requirements. The indexed field connector also exposes flow/speed pulse inputs and configurable pressure scaling. Input thresholds, pulse width/frequency limits, sensor excitation and the selected sensor's output topology must be evaluated together. [RC12-3 source](https://github.com/AgOpenGPS-Official/Rate_Control/tree/4c3933daf50ff783478453acdddedc1778007b5d/Nano/RC12-3).

RC15's published 14 single-output and seven paired-output modes are exclusive allocations of shared pins. Its source firmware's eight logical section states and the published seven paired groups remain an explicit discrepancy. Actuator startup overlap, powered-changeover versus high/low-side topology, suppression and connector/return budgets determine usable channel coverage. The 3.6 A peak annotation retains unresolved duration, temperature and channel/system scope. [RC15 source](https://github.com/AgOpenGPS-Official/Rate_Control/tree/4c3933daf50ff783478453acdddedc1778007b5d/ESP32/RC15).

## Next UFC decisions

| Coverage question | Evidence needed for a decision |
| --- | --- |
| Number of independently configured CAN buses | Target steering, tractor and implement combinations, their actual protocol/bit-rate combinations and termination requirements |
| GNSS UART count and bandwidth | Exact receiver, enabled messages, output periods, correction traffic, duplex load and carrier signal levels |
| Sensor excitation rails | Exact WAS/pressure/flow variants, steady and startup current, source voltage window and return arrangement |
| Direct-load versus external-driver pin allocation | Section/regulating/steering actuator topology, nominal/start/stall current semantics, duration, inductive suppression and concurrent load cases |
| Pulse input allocation and conditioning | Actual sensor topology, pull-up/excitation levels, output frequency, minimum pulse width and required count accuracy |

Preserve unknown quantities through the coverage review. Add sourced equipment operating profiles and test cases before selecting UFC voltage/current tiers or allocating every GPIO to a high-current role.

---

<sub>Supported by FortneyMFG</sub>
