"""Local workspace behaviour without a model or a worker."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from fastapi import HTTPException

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'workbench'))
from polymer_pathway_ui import common, server


class WorkspaceTests(unittest.TestCase):
    def test_short_file_lock_does_not_erase_progress(self):
        with patch.object(Path, 'read_text', side_effect=[PermissionError(), '{"step":3}']):
            self.assertEqual(common.read('task.json', {}), {'step': 3})
        with patch.object(Path, 'read_text', side_effect=PermissionError()), patch.object(common.time, 'sleep'):
            with self.assertRaises(common.WorkspaceBusy):
                common.read('task.json', {})

    def test_workspace_drafts_and_language_are_independent_of_port(self):
        with TemporaryDirectory() as tmp, patch.object(server, 'DATA', Path(tmp)):
            server.save_preferences({'polymer-language': 'en', 'pagen-new-draft': 'Material'})
            server.save_preferences({'pagen-draft-0123456789ab': 'Reply'})
            server.save_preferences({'pagen-new-draft': None})
            with self.assertRaises(HTTPException):
                server.save_preferences({'api_key': 'rejected'})
            self.assertEqual(common.read(server.DATA / 'preferences.json'),
                             {'polymer-language': 'en', 'pagen-draft-0123456789ab': 'Reply'})
            with patch.object(server, 'DATA', Path(tmp) / 'other'):
                self.assertEqual(server.preferences().body, b'{"values":{}}')
