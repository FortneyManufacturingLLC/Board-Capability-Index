# Relay, operator-switch and standalone autosteer coverage

This pass adds four source-reviewed board records, 13 connector maps and 107 numbered contacts. The full catalog now has 11 designs, 27 connectors and 282 contacts. All assembly profiles retain unknown qualification.

## Exact source identity

RelayDriver5 is a repository collection name. Its reviewed PDF title is RelayDriver1, dated 2021-02-15. J1 exposes ground, nominal 3.3 V logic supply and SDA/SCL. J2 exposes sixteen PCA9535 I/O contacts, two grounds and a shared 5 V rail. J3 connects ground and that same5V rail. These signal contacts connect directly to expander pins. External relay hardware supplies the coil-driving circuitry and determines field-load ratings, polarity and protection. The 5 V rail's source direction and current envelope remain unresolved. [Immutable source collection](https://github.com/AgOpenGPS-Official/Rate_Control/tree/4c3933daf50ff783478453acdddedc1778007b5d/RelayDriver5)

SwitchBox2 indexes the power connector and all 30 numbered Nano socket contacts from the schematic dated 2021-11-26. Power enters through 1N4007 D1 into Nano +5V pin 27. Nano VIN pin 30 is marked no-connect. The external power connector has no specified operating voltage. S1–S4, Auto, the two Master throws and the two Rate throws close directly to ground. Input pull-ups, inactive levels and firmware interpretation require qualification. Source no-connect observations describe board routing, while installed module circuitry requires its own evidence. [Immutable SwitchBox2 sources](https://github.com/AgOpenGPS-Official/Rate_Control/tree/4c3933daf50ff783478453acdddedc1778007b5d/SwitchBox/SwitchBox2)

SwitchBox3 indexes J1 and both 15-position module sockets. Nominal 12 V input passes1N5408 D1 into mEZD71201A RG1. The schematic names RG1 without an explicit output-voltage annotation, so J3.4's operating voltage and current remain unknown. Eight section closures, Master On/Off, Rate Up/Down and Auto are grounded switch signals. R1/R2 provide 10 kohm pull-ups for Section 1/2 at J3.5/J3.6. The remaining signals require module and firmware pull-up evidence. Exact socket numbering is preserved without assigning unreviewed GPIO aliases. [Immutable SwitchBox3 sources](https://github.com/AgOpenGPS-Official/Rate_Control/tree/4c3933daf50ff783478453acdddedc1778007b5d/SwitchBox/SwitchBox3)

The outer AutoSteerPCBv2_Original ZIP contains AutoSteerPCBv4_Original members. The actual schematic title is diyAutoSteer, dated 2019-05-30 with a 2019-08-25 print timestamp. This record indexes the exact members while version equivalence remains open. MOTOR contacts1/2/3 reach Nano D4/D3/D9 through 330 ohm R11/R10/R14, respectively. MOTOR.4 is common ground. An external power driver must establish motor supply, load and protection. [Immutable autosteer archive](https://github.com/AgOpenGPS-Official/Boards/blob/c8a3da731059fe27af254af68d6dc0db7dc03939/Misc/PCB/AutoSteerPCBv2_Original.zip)

The archive WAS connector reaches ADS1115 A0/A1 through 1 kohm resistors, with ADC-side capacitors. Sense Low also has 330 ohm to ground, making sensor loading and common-mode range explicit qualification concerns. Sensor power comes from a separate 7805 IC2. REMOTE, IMP and STEER pull 4N33 LED cathodes to ground, with LED anodes supplied through 1 kohm from the +15V-labelled rail. Their third contacts share that rail through 0 ohm R8. Source voltage, continuous current and transient limits remain unknown. Shared ground prevents treating the complete interface as galvanically isolated. Board records retain archive SHA-256 and exact extracted-member SHA-256 identities. [Immutable autosteer archive](https://github.com/AgOpenGPS-Official/Boards/blob/c8a3da731059fe27af254af68d6dc0db7dc03939/Misc/PCB/AutoSteerPCBv2_Original.zip)

## Remaining source leads

The thirteen remaining leads retain discovered-unreviewed state. Artifact availability was checked against the existing immutable official Boards tree. Availability establishes the next source to inspect. It does not establish pin semantics or assembly equivalence.

| Lead | Artifact and remaining review |
| --- | --- |
| Kaupoi v4.1 | ZIP archive exists. Extract and inspect member identity, schematic and native nets. |
| AIO Micro v2.5 collection | Three fabrication artifacts name Micro V2.4. BOM, placement and Gerber archive need exact schematic correspondence before capability attribution. |
| AIO Standard v2.5 collection | Three fabrication artifacts name Dual GPS V5 v2.4 AMPSEAL. Revision and schematic correspondence remain open. |
| Steer Motor Board | Three fabrication artifacts name Micro V3.0 Ampseal Basic Motor. Schematic/net semantics and load conditioning remain open. |
| Current Panda collection | Panda Schematic.pdf exists. Exact pin review remains pending. |
| v2.5 Panda collection | Separate Schematic_PANDA_USB_UDP.pdf and fabrication archive exist. Equivalence to the current Panda schematic has not been asserted. |
| ADS-MCP v0.3 | Schematic dated 2024-03-28 and fabrication artifacts dated 2024-02-05 exist. Review amplifier, ADC, jumper and variant correspondence. |
| Waveshare machine | README lead exists. Exact hardware connector and firmware mapping remain pending. |
| Machine USB | MachineUSB_Schematic.png exists. Exact connector and conditioning review remains pending. |
| MTZ ESP32 | Pinout PDF exists. Correlate pinout with installed board and firmware before capability claims. |
| BuckWheat Micro F9P | Schematic dated 2023-02-25 and manufacturing sources exist. Exact pin and receiver/power review remain pending. |
| Universal carrier | NexusCommons source lies outside the official Boards tree. Review the already pinned carrier matrix and source separately. |
| CRSF receiver bay | NexusCommons source lies outside the official Boards tree. Review its already pinned README, hardware identity and connector evidence separately. |

The two Panda collections are separate leads. No duplicate disposition is claimed from similar names. Connector viewing direction, bus/update timing, concurrent power envelopes and installed firmware remain assembly-level work throughout this catalog.
