<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# AgOpenNexus Board Capability Index

Source-backed per-pin capabilities of agricultural controller boards, including autosteer, rate and section control.

The catalog contains 11 board designs, 27 connectors and 282 indexed connector positions. Each record preserves exact revision, source baseline, assembly conditions, alternative modes, shared resources and unresolved limits. A separate [source census](site/census.html) tracks 24 source leads with explicit review states.

The current expansion adds 107 contacts across the RelayDriver5 collection, SwitchBox2, SwitchBox3 and a standalone diyAutoSteer archive. [Reviewed source identities and power boundaries](docs/relay-switch-autosteer-coverage.md) preserve archive/version discrepancies, external-driver requirements and ground-closing switch logic. [Transport and power coverage observations](docs/transport-and-power-coverage.md) distinguish configured bus rates, receiver service rates and assembly power boundaries for UFC selection.

Open [the offline browser](site/index.html) after cloning or downloading this repository. It includes searchable records, source-linked pin tables and capability-box pinouts generated with the existing engineering-standards renderer.

Capability Contracts owns the shared registry and contract behavior. `data/capabilities.json` is a locked compatibility snapshot. Both indexes consume the same exact contracts bundle. [Contract integration and profile queries](docs/capability-contracts.md)

## Validate and regenerate

```powershell
git clone https://github.com/FortneyManufacturingLLC/engineering-standards ../engineering-standards
git -C ../engineering-standards checkout fc4b09088cfddfeaf1175a99adefa9a0dd2ecce2
python tools/catalog.py --standards ../engineering-standards
python tools/catalog.py --standards ../engineering-standards --check
python -m unittest discover -s tools -p 'test_*.py'
```

`tools/standards.json` pins the renderer source. Generation rejects a different commit or locally modified renderer. Numerical order is used while physical viewing captions remain unresolved.

## Add a record

Add exact identity and source provenance before assigning electrical roles. Give every numeric claim its source semantics and conditions. Preserve unknown quantities as null. Run validation, tests and generation, then commit the data and generated site together.

Read [the data contract and coverage workflow](docs/data-model.md) and [the research backlog](docs/coverage-backlog.md).

Initial records carry source-reviewed or candidate evidence states. Assembly qualification requires an explicit test-backed evidence contract. Current tools present factual observations and open questions for engineering review.

## License

Documentation and data use CC-BY-SA-4.0. Tools use GPL-3.0-only. Third-party source designs and manufacturer literature retain their original rights and attribution. Original manufacturer PDFs and source-board images are linked through provenance records.

---

<sub>Supported by FortneyMFG</sub>
