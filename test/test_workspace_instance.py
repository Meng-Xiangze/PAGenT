"""A workspace cannot be opened by two backend servers."""
from pathlib import Path
import tempfile
import unittest

from polymer_pathway_ui.instance import WorkspaceAlreadyRunning, announce_port, workspace_instance


class WorkspaceInstanceTests(unittest.TestCase):
    def test_same_workspace_refuses_even_with_another_port(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with workspace_instance(root) as owner:
                announce_port(owner, 8770)
                with self.assertRaises(WorkspaceAlreadyRunning) as held:
                    with workspace_instance(root):
                        self.fail('two backend owners')
                self.assertEqual(held.exception.port, 8770)
            with workspace_instance(root):
                pass

    def test_other_workspace_is_independent(self):
        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            with workspace_instance(Path(first)), workspace_instance(Path(second)):
                pass
