# UM982 reference-board interface coverage

The UM982 reference design now has all 28 J6 contacts indexed as `nexus-um982eb-reference-e97f207`. Its public contact table and configurable carrier geometry distinguish physical contact coverage and protocol capability. The full and centered connector populations have explicit exclusive operating profiles. [Reference J6 table](https://github.com/NexusCommons/UM982-Evaluation-Board/blob/e97f2071b056385f419c8e12b7e6285a4c6d446d/manufacturing/J6_pinout.csv)

## Connector populations

The documented full interface uses J6 positions 1–28. The centre 2×10 population retains physical positions 5–24. The contact numbers retain their original identities. [Carrier interface documentation](https://github.com/NexusCommons/UM982-Evaluation-Board/tree/e97f2071b056385f419c8e12b7e6285a4c6d446d/carrier-footprints)

| Source signal group | J6 positions | Contact coverage in centre 2×10 population |
| --- | --- | --- |
| UART1-labelled TX/RX | 15, 16 | Both retained |
| UART2-labelled TX/RX | 18, 19 | Both retained |
| UART3-labelled TX/RX | 13, 8 | Both retained |
| SPI-labelled MOSI/CS/CLK/MISO | 1, 2, 3, 7 | Only position 7 retained |
| SDA1_R/SCL1_R-labelled nets | 27, 28 | Both excluded |
| VIN and listed ground returns | 6 and 14/17/20/22 | Retained |

The table establishes contact availability from the published source map. Operating profiles still require the exact module/board revision, actual electrical conditioning, firmware configuration, supported messages and per-port performance.

## Source ambiguity to resolve

The CSV includes a column named `UB482 table wording`. Positions 27/28 use SDA1_R/SCL1_R net labels alongside TPO-/TPI- wording in that column. Establish which labels apply to the selected receiver and configuration before declaring an I2C offer. Group completeness, signal voltage, enabled protocol, available data fields and update/data-age limits require their own evidence.

The Unicore UM982eb CH R1.2 interface table identifies positions 25/26 as RTK/error status,27/28 as SDA/SCL,5 as external antenna-feed input and 6 as VIN. It explicitly conditions interface support on firmware. The record retains the legacy wording alongside these manufacturer observations. Reserved, SPI and I2C-labelled contacts use `SP-UNRESOLVED` while active function remains open. [Manufacturer interface table and power sections](https://www.unicorecomm.com/assets/upload/file/UM982eb_User_Manual_CH_R1_2.pdf).

The [transport and power coverage review](transport-and-power-coverage.md) records the 3.2–5 V eval-board VIN boundary, antenna-feed selection, UART grouping and the separate module/service-rate evidence needed for UFC coverage.

---

<sub>Supported by FortneyMFG</sub>
