import unittest
from scripts.verify import allowed_entry, validate_dependencies, validate_candidate_sources, validate_issue_map


class BootstrapTests(unittest.TestCase):
    def test_gitlink_only_at_expected_path_and_revision(self):
        pin = '6e8f9a860bcdd6a2c423473c12e745200688c633'
        self.assertTrue(allowed_entry('160000', '.agents/plugins/conductor', pin, pin))
        self.assertFalse(allowed_entry('160000', '.agents/plugins/unreviewed', pin, pin))
        self.assertFalse(allowed_entry('160000', '.agents/plugins/conductor', '0' * 40, pin))

    def test_data_and_unreviewed_binaries_are_rejected(self):
        for path in ('data/report.json', 'research/x.pdf', 'src/report.png', 'runs/a.json', 'nested/records/a.md', 'nested/.env', 'x.zip', '.git/config'):
            with self.subTest(path=path):
                self.assertFalse(allowed_entry('100644', path, '', ''))
        self.assertFalse(allowed_entry('120000', 'README.md', '', ''))
        self.assertTrue(allowed_entry('100644', 'research/sources.json', '', ''))

    def test_rust_source_and_root_lock_are_admitted_not_generated_data(self):
        for path in ('src/lib.rs', 'tests/scalar_metrics.rs', 'Cargo.lock', 'rust-toolchain.toml'):
            with self.subTest(path=path):
                self.assertTrue(allowed_entry('100644', path, '', ''))
        for path in ('target/debug/out.rs', 'data/report.rs', 'nested/Cargo.lock', 'runs/source.rs'):
            with self.subTest(path=path):
                self.assertFalse(allowed_entry('100644', path, '', ''))

    def test_dependency_graph_rejects_cycles_and_missing_tracks(self):
        for tracks in ([{'id':'A','depends_on':['B']}], [{'id':'A','depends_on':['B']},{'id':'B','depends_on':['A']}], [{'id':'A','depends_on':[]},{'id':'A','depends_on':[]}]):
            with self.subTest(tracks=tracks), self.assertRaises(ValueError):
                validate_dependencies(tracks)
        validate_dependencies([{'id':'A','depends_on':[]},{'id':'B','depends_on':['A']}])

    def test_candidates_cannot_silently_be_marked_admitted(self):
        source = {'id':'s','status':'candidate','rights':'unverified','clinical_use':'not_authorised','redistribution':'not_authorised','revision':None,'sha256':None}
        validate_candidate_sources([source])
        with self.assertRaises(ValueError):
            validate_candidate_sources([dict(source, clinical_use='authorised')])
        with self.assertRaises(ValueError):
            validate_candidate_sources([dict(source, status='admitted')])


    def test_issue_map_rejects_drift_and_duplicate_work_packages(self):
        from copy import deepcopy
        tracks = [{'id': 'T00', 'issue': 1, 'parent_issue': None, 'prs': []},
                  {'id': 'T01', 'issue': 3, 'parent_issue': 2, 'prs': []}]
        mapping = {'repository': 'edithatogo/oncoreg-nlp',
                   'parents': [{'issue': 1, 'linked_children': []},
                               {'issue': 2, 'linked_children': [3]}],
                   'work_packages': [
                       {'issue': 1, 'parent_issue': None, 'track_ids': ['T00'], 'prs': [],
                        'url': 'https://github.com/edithatogo/oncoreg-nlp/issues/1'},
                       {'issue': 3, 'parent_issue': 2, 'track_ids': ['T01'], 'prs': [],
                        'url': 'https://github.com/edithatogo/oncoreg-nlp/issues/3'}],
                   'observed_open_prs': []}
        validate_issue_map(tracks, mapping)
        for edit in (lambda m: m['work_packages'][1]['track_ids'].append('T00'),
                     lambda m: m['work_packages'][1].update(parent_issue=1),
                     lambda m: m['parents'][1]['linked_children'].clear(),
                     lambda m: m['work_packages'][1].update(prs=[999]),
                     lambda m: m['work_packages'].pop(),
                     lambda m: m['work_packages'][1].update(url='https://example.org/3')):
            candidate = deepcopy(mapping)
            edit(candidate)
            with self.assertRaises(ValueError):
                validate_issue_map(tracks, candidate)


if __name__ == '__main__':
    unittest.main()
