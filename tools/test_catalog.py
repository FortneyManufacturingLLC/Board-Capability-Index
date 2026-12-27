# SPDX-License-Identifier: GPL-3.0-only
"""Regression checks for sourced pin and electrical claims."""
import copy
import json
import unittest

import catalog


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.kind = 'boards' if (catalog.ROOT / 'data/boards.json').exists() else 'equipment'
        self.records = catalog.load(catalog.ROOT / f'data/{self.kind}.json')['records']
        registry = 'data/capabilities.json' if self.kind == 'boards' else 'reference/capabilities.json'
        self.registry = catalog.load(catalog.ROOT / registry)

    def test_current_catalog(self):
        catalog.validate(self.records, self.registry, self.kind)

    def test_duplicate_record(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate record'):
            catalog.validate(self.records + [self.records[0]], self.registry, self.kind)

    def test_unknown_capability(self):
        records = copy.deepcopy(self.records)
        if self.kind == 'boards':
            records[0]['connector']['pins'][0]['capabilities'] = ['MISSING']
        else:
            records[0]['requirements'][0]['capability'] = 'MISSING'
        with self.assertRaisesRegex(ValueError, 'Unknown .* capability'):
            catalog.validate(records, self.registry, self.kind)

    def test_claim_needs_source(self):
        parameter = dict(name='current', value=3, unit='A', kind='continuous', conditions='bench', source_ids=[])
        with self.assertRaisesRegex(ValueError, 'requires a source'):
            catalog.validate_parameters([parameter], set())

    def test_invalid_ranges_and_units(self):
        for value, unit in [([3, 1], 'A'), (2, 'V')]:
            with self.subTest(value=value, unit=unit):
                parameter = dict(name='current', value=value, unit=unit, kind='nominal', conditions='source condition', source_ids=['a'])
                with self.assertRaises(ValueError):
                    catalog.validate_parameters([parameter], {'a'})

    def test_unknown_retains_null(self):
        parameter = dict(name='current', value=None, unit='A', kind='unknown', conditions='not established', source_ids=[])
        catalog.validate_parameters([parameter], set())
        parameter['value'] = 0
        with self.assertRaisesRegex(ValueError, 'Unknown parameter'):
            catalog.validate_parameters([parameter], set())

    def test_missing_source(self):
        parameter = dict(name='current', value=1, unit='A', kind='nominal', conditions='test', source_ids=['missing'])
        with self.assertRaisesRegex(ValueError, 'Unknown parameter source'):
            catalog.validate_parameters([parameter], {'a'})

    def test_board_positions_or_equipment_status(self):
        records = copy.deepcopy(self.records)
        if self.kind == 'boards':
            records[0]['connector']['pins'].pop()
            expected = 'Incomplete connector'
        else:
            records[0]['status'] = 'qualified'
            expected = 'qualification requires'
        with self.assertRaisesRegex(ValueError, expected):
            catalog.validate(records, self.registry, self.kind)

    def test_source_review_does_not_become_verification(self):
        if self.kind == 'boards':
            records = copy.deepcopy(self.records)
            records[0]['evidence_status'] = 'verified'
            with self.assertRaisesRegex(ValueError, 'qualification status'):
                catalog.validate(records, self.registry, self.kind)
        else:
            self.assertTrue(all(r['status'] == 'candidate' for r in self.records))

    def test_browser_payload_escapes_script_boundary(self):
        # The same literal substitution used by the generator prevents data escaping its JSON script.
        value = json.dumps({'title': '</script><img src=x>'}).replace('<', '\\u003c')
        self.assertNotIn('</script>', value)
        self.assertEqual(json.loads(value)['title'], '</script><img src=x>')


class BoardConnectorTests(unittest.TestCase):
    def setUp(self):
        self.records = catalog.load(catalog.ROOT / 'data/boards.json')['records']
        self.registry = catalog.load(catalog.ROOT / 'data/capabilities.json')
        self.board = next(r for r in self.records if r['id'] == 'agopengps-rate-rc12-3')

    def test_auxiliary_connector_cannot_lose_position(self):
        self.board['auxiliary_connectors'][0]['pins'].pop()
        with self.assertRaisesRegex(ValueError, 'Incomplete connector'):
            catalog.validate(self.records, self.registry, 'boards')

    def test_connector_identity_is_unique(self):
        self.board['auxiliary_connectors'][0]['id'] = self.board['connector']['id']
        with self.assertRaisesRegex(ValueError, 'Duplicate connector'):
            catalog.validate(self.records, self.registry, 'boards')

    def test_group_resolves_its_own_connector(self):
        self.board['capability_groups'][0]['pins'] = [1, 2, 6]
        with self.assertRaisesRegex(ValueError, 'Invalid group members'):
            catalog.validate(self.records, self.registry, 'boards')

    def test_rc12_relay_bank_matches_reviewed_native_nets(self):
        relay = self.board['auxiliary_connectors'][0]
        labels = {p['pin']: p['label'] for p in relay['pins']}
        expected = {3: 'GPB0', 4: 'GPA7', 5: 'GPB1', 6: 'GPA6', 7: 'GPB2', 8: 'GPA5', 9: 'GPB3', 10: 'GPA4', 11: 'GPB4', 12: 'GPA3', 13: 'GPB5', 14: 'GPA2', 15: 'GPB6', 16: 'GPA1', 17: 'GPB7', 18: 'GPA0'}
        self.assertEqual({p: labels[p] for p in expected}, expected)
        self.assertTrue(all(p['capabilities'] == ['IO-LOGIC'] for p in relay['pins'][2:18]))

    def test_relaydriver_collection_preserves_reverse_bank_and_logic_boundary(self):
        board = next(r for r in self.records if r['id'] == 'agopengps-relaydriver5-source-relaydriver1')
        relay = board['auxiliary_connectors'][0]
        labels = {p['pin']: p['label'] for p in relay['pins']}
        self.assertEqual([labels[n] for n in range(3, 11)], [f'IO0_{n}' for n in range(7, -1, -1)])
        self.assertEqual([labels[n] for n in range(11, 19)], [f'IO1_{n}' for n in range(8)])
        self.assertTrue(all(p['capabilities'] == ['IO-LOGIC'] for p in relay['pins'][2:18]))
        self.assertIn('RelayDriver1', board['version'])

    def test_switchbox2_power_feeds_plus5v_and_vin_is_unconnected(self):
        board = next(r for r in self.records if r['id'] == 'agopengps-switchbox2-source-20211126')
        socket = {p['pin']: p for p in board['auxiliary_connectors'][0]['pins']}
        self.assertEqual(socket[27]['capabilities'], ['PS-SUPPLY-OUT'])
        self.assertEqual(socket[30]['capabilities'], ['SP-NOT-CONNECTED'])
        voltage = board['connector']['pins'][0]['parameters'][0]
        self.assertEqual(voltage['name'], 'supply_voltage')
        self.assertIsNone(voltage['value'])

    def test_standalone_autosteer_keeps_external_driver_and_source_net_mapping(self):
        board = next(r for r in self.records if r['id'] == 'agopengps-diyautosteer-archive-20190530')
        motor = board['connector']['pins']
        self.assertEqual([p['label'] for p in motor], ['Dir1', 'PWM1', 'PWM2', 'Gnd'])
        self.assertEqual([p['schematic_net'] for p in motor], ['N$19', 'N$17', 'N$21', 'GND'])
        for pin, target in zip(motor[:3], ['D4', 'D3', 'D9']):
            self.assertIn(target, pin['fact'])
            self.assertIsNone(pin['parameters'][0]['value'])
        self.assertEqual(motor[0]['capabilities'], ['DO-DIRECTION-LOGIC'])

    def test_discovery_cannot_claim_missing_pin_index(self):
        discovery = catalog.load(catalog.ROOT / 'data/discovery.json')
        catalog.validate_discovery(discovery, self.records)
        discovery['records'][0]['indexed_record_id'] = 'missing-board'
        with self.assertRaisesRegex(ValueError, 'Invalid discovery reference'):
            catalog.validate_discovery(discovery, self.records)

    def test_um982_center_population_keeps_original_contact_numbers(self):
        board = next(record for record in self.records if record['id'] == 'nexus-um982eb-reference-e97f207')
        contract = board['capability_contract']
        selected = next(profile for profile in contract['operating_profiles'] if profile['id'] == 'center-2x10')
        offers = [offer for offer in contract['offers'] if offer['id'] in selected['offer_ids']]
        contacts = {int(offer['endpoint'].split('.')[1]) for offer in offers if '.group.' not in offer['endpoint']}
        self.assertEqual(contacts, set(range(5, 25)))
        uart_groups = [offer for offer in offers if offer['capability'] == 'PI-UART']
        self.assertEqual(len(uart_groups), 3)
        for group in uart_groups:
            self.assertTrue(all(5 <= int(member.split('.')[1]) <= 24 for member in group['attributes']['member_contacts']))
        result = catalog.CONTRACTS.validate_selection(contract, ['center-2x10', 'full-2x14'])
        self.assertEqual(result['status'], 'invalid')

    def test_um982_antenna_feed_is_an_input_and_reserved_contacts_stay_unresolved(self):
        board = next(record for record in self.records if record['id'] == 'nexus-um982eb-reference-e97f207')
        pins = {pin['pin']: pin for pin in board['connector']['pins']}
        self.assertEqual(pins[5]['capabilities'], ['PS-POWER-IN'])
        self.assertEqual(pins[6]['parameters'][0]['value'], [3.2, 5])
        for number in [1, 2, 3, 4, 7, 10, 12, 24, 27, 28]:
            self.assertEqual(pins[number]['capabilities'], ['SP-UNRESOLVED'])

    def test_triple_can_brand_profiles_preserve_distinct_bus_rates(self):
        board = next(record for record in self.records if record['id'] == 'agopengps-teensy-triple-can-schematic-v1')
        contract = board['capability_contract']
        for profile_id, expected in [('firmware-other-brands', [250000, 250000, 250000]), ('firmware-brand5', [500000, 250000, 250000])]:
            selected = next(profile for profile in contract['operating_profiles'] if profile['id'] == profile_id)
            offers = [offer for offer in contract['offers'] if offer['id'] in selected['offer_ids'] and offer['capability'] == 'PI-CAN']
            self.assertEqual([offer['metrics'][0]['minimum'] for offer in offers], expected)
            self.assertTrue(all(offer['metrics'][1]['mode'] == 'unknown' for offer in offers))
        result = catalog.CONTRACTS.validate_selection(contract, ['firmware-other-brands', 'firmware-brand5'])
        self.assertEqual(result['status'], 'invalid')


if __name__ == '__main__':
    unittest.main()
