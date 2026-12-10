"""Stored results stay small, and older plain results still open."""
import gzip
import json
import tempfile
import unittest
from pathlib import Path

from polymer_pathway_ui.common import load_result, save_search_result, write
from data_home import default_data_dir, user_data_dir
from disk_backend.src.mechanism_io import verify_result
from disk_backend.src.mechanism_search import run_job
from polymer_pathway_ui.presentation import view


class StoredResult(unittest.TestCase):
    def test_existing_repository_folder_is_kept(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            legacy = root / 'work' / 'polymer_ui'
            legacy.mkdir(parents=True)
            self.assertEqual(default_data_dir(root), legacy.resolve())
            bare = root / 'empty-install'
            bare.mkdir()
            self.assertEqual(default_data_dir(bare), user_data_dir())

    def test_path_result_is_gzip_and_keeps_only_the_path(self):
        job = {'reactants': ['CCC', 'O'], 'target': {'smiles': 'C'}, 'conditions': {'enable_ionic': False},
               'search': {'budget': 20, 'depth': 3, 'local': 16, 'beam': 8, 'family_cap': 32,
                          'stop_after_paths': 1, 'time_budget_seconds': None}}
        full = run_job(job)
        self.assertGreater(len(full['network']['mixtures']), 1)
        self.assertIn('checkpoint', full)
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            target = save_search_result(full, directory)
            self.assertEqual(target.name, 'result.json.gz')
            self.assertFalse((directory / 'result.json').exists())
            stored = load_result(directory / 'result.json')
            self.assertNotIn('checkpoint', stored)
            kept = set(stored['network']['mixtures'])
            for path in full['paths']:
                cursor = path['node_id']
                while cursor:
                    self.assertIn(cursor, kept)
                    cursor = full['network']['mixtures'][cursor].get('parent')
            self.assertLessEqual(len(kept), len(full['network']['mixtures']))
            self.assertEqual(len(stored['paths']), len(full['paths']))
            verify_result(stored)
            rendered = view(stored)
            self.assertTrue(rendered['paths'])
            plain = {'schema_version': stored['schema_version'], 'kept': True}
            write(directory / 'older.json', plain)
            self.assertEqual(load_result(directory / 'older.json')['kept'], True)
            raw = json.dumps(plain).encode()
            with gzip.open(directory / 'older.json.gz', 'wb') as stream:
                stream.write(raw)
            self.assertEqual(load_result(directory / 'older.json.gz')['kept'], True)


if __name__ == '__main__':
    unittest.main()
