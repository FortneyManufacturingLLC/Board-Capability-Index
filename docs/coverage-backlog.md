# Initial coverage and next research

The catalog indexes 11 designs and 282 connector positions across 27 connectors. Four main 23-position field connectors contribute 92 positions. RC12-3 contributes 47 positions across five connectors. The Triple CAN schematic contributes eight positions across four connectors, and the UM982eb reference adds all 28 J6 contacts. RelayDriver5 collection adds 26 positions across 3 connectors, SwitchBox2 adds 32 across 2, SwitchBox3 adds 32 across 3, and the standalone diyAutoSteer archive adds 17 across 5.

| Design | Source baseline | Reviewed scope |
| --- | --- | --- |
| AIO v4.5 Standard | AgOpenGPS-Official/Boards `c8a3da731059fe27af254af68d6dc0db7dc03939` | J2 AMPSEAL |
| AIO v4.5 Micro | Same commit | J2 AMPSEAL |
| RC11-2 | AgOpenGPS-Official/Rate_Control `4c3933daf50ff783478453acdddedc1778007b5d` | J12 AMPSEAL |
| RC15 | Same commit | J2 AMPSEAL, both published section modes |
| RC12-3 | Same commit | J6 field14, J7 relay-logic20, J9 motor-control5, J5/J4 motor-control4 each |
| Teensy 4.1 Triple CAN schematic REV1.0 | Official Boards commit above, filename CAN Ver2 | P1/P2/P3 differential pairs and P6 power input |
| RelayDriver5 collection, RelayDriver1 titled PDF | Official Rate_Control commit above | J1 host4, J2 relay logic20, J3 rail2 |
| SwitchBox2 | Same commit | J1 power2 and A1 Nano socket30 |
| SwitchBox3 | Same commit | J1 power2 and J2/J3 socket15 each |
| diyAutoSteer archive | Official Boards commit above, outer ZIP named v2, members named v4 | MOTOR4, WAS4, REMOTE3, IMP3, STEER3 |
| UM982eb reference reconstruction | NexusCommons/UM982-Evaluation-Board `e97f2071b056385f419c8e12b7e6285a4c6d446d` plus Unicore UM982eb CH R1.2 | J6 full28 and centered20-contact population |

Connector mating-face versus wire-side captions remain unresolved. The UI therefore presents numerical pin order. Pin orientation must be confirmed before producing wiring harness instructions.

RC15 publishes 14 single section outputs or seven paired outputs. Reviewed firmware at SK21/AOG_RC `40c741f2f1238a98d281eaf955860207ace72bd4`, `Relays.ino` case 5, handles eight logical section states. The records preserve both the published map and this implementation discrepancy. Its 3.6 A peak annotation lacks duration, temperature and channel/system allocation.

AIO Standard and Micro have byte-identical source pinout images, while their release-note lock-current claims differ. Both source drawings label pin 6 LOCK/RIGHT, while the reviewed schematics connect RIGHT. The extra LOCK interpretation remains open.

## Expand the board census

The [source census](../site/census.html) records 24 leads from the official AgOpenGPS snapshots and the Nexus Commons hardware projects. Eleven have partial pin indexes. Thirteen await identity and pin review, including Kaupoi, older AIO collections, Panda and analog adapters, machine-module leads and the carrier/CRSF reference designs. The latest [source review](relay-switch-autosteer-coverage.md) records artifact availability and unresolved identity for these remaining leads. Exact hardware identity and duplicate/archive equivalence remain open.

The [UM982 interface coverage note](um982-interface-coverage.md) begins the next integration pass, retaining J6 contact numbering, connector-population limits and the source's unresolved receiver/protocol labels.

RC12-3 J7 exposes logic-level expander pins and supply rails to external relay electronics. Native PCB nets cross-check the visually reviewed source PDF. Its even-numbered GPA bank runs in reverse order, while the odd-numbered GPB bank runs forward. The two motor-control channels are duplicated across J9 and J5/J4. External driver and relay assemblies determine the field-load envelope.

## Complete each assembly

Review auxiliary connectors, serial/IMU/GNSS interfaces, alternative connector populations and power paths. Record actual installed driver/transceiver options and matching firmware. Establish continuous and concurrent-load envelopes through assembly-level evidence.

## Expand the equipment census

Priorities include additional electric steering motors and wheel drives, hydraulic steering valves, engage valves, pressure/current kickout sensors, work switches, flowmeters, section valves, regulating valves and pump drivers. Exact ordering codes, connectors and harness diagrams must accompany electrical requirements. The equipment catalog includes a Phidgets motor, HydraForce coil options and two exact Honeywell RTY wheel-angle sensor candidates. Sensor/actuator installation and controller-specific compatibility remain qualification work.
