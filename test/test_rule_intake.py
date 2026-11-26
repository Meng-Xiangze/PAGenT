"""Added literature and user rules share one standard and the existing template."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from disk_backend.src.rule_intake import (
    DISABLED_RULE_MESSAGE,
    assess,
    enabled_engine_rules,
    engine_rule,
    set_enabled,
    standard_limits,
    standard_prompt,
    store_record,
    template_key,
    write_records,
)
import mechanism_api as api

CITE = (
    "Woodward, R. B.; Hoffmann, R. Angew. Chem. Int. Ed. Engl. 1969, 8, 781-853. "
    "DOI 10.1002/anie.196907811"
)
LABEL = "user-asserted, not literature-verified"


def _opening():
    return {
        "id": "user.cyclobutene_opening",
        "description": "Cyclobutene opens to butadiene in one electrocyclic step.",
        "template": {
            "name": "cyclobutene electrocyclic opening",
            "condition": "thermal",
            "reactant_smarts": ["[CH:1]1=[CH:2][CH2:3][CH2:4]1"],
            "bond_edits": [
                {"labels": [1, 2], "before": 2, "after": 1},
                {"labels": [2, 3], "before": 1, "after": 2},
                {"labels": [3, 4], "before": 1, "after": 0},
                {"labels": [1, 4], "before": 1, "after": 2},
            ],
            "atom_edits": [],
        },
        "citations": [CITE],
        "test_reactants": ["C1=CCC1"],
        "expected_products": ["C=CC=C"],
    }


def _lumped():
    return {
        "id": "user.butane_two_breaks",
        "description": "Butane breaks two carbon-carbon bonds in one template.",
        "template": {
            "name": "lumped butane cleavage",
            "condition": "thermal",
            "reactant_smarts": ["[CH3:1][CH2:2][CH2:3][CH3:4]"],
            "bond_edits": [
                {"labels": [1, 2], "before": 1, "after": 0},
                {"labels": [3, 4], "before": 1, "after": 0},
            ],
            "atom_edits": [
                {"label": index, "field": "radicals", "before": 0, "after": 1}
                for index in (1, 2, 3, 4)
            ],
        },
        "citations": [CITE],
        "test_reactants": ["CCCC"],
        "expected_products": ["[CH3]", "C=C", "[CH3]"],
    }


def _search(reactant, target, rules):
    return api.run_task({
        "reactants": [reactant],
        "target": {"smiles": target, "scope": "molecule"},
        "custom_rules": rules,
        "search": {"depth": 1, "budget": 4, "stop_after_paths": 1},
    })


class RuleIntake(unittest.TestCase):
    def test_standard_is_what_the_model_and_checker_share(self):
        limits = standard_limits()
        self.assertEqual(limits["max_transition_ring"], 7)
        self.assertEqual(limits["provenance_label_user"], LABEL)
        prose = standard_prompt()
        self.assertIn("A ring of 8 or more is rejected", prose)
        self.assertNotIn("```standard", prose)
        from polymer_mechanism_agent.prompts import localized_tools
        from polymer_mechanism_agent.session import tool_definitions
        for language in ("en", "zh"):
            tool = next(item["function"] for item in localized_tools(tool_definitions({"language": language}), language)
                        if item["function"]["name"] == "propose_added_rule")
            self.assertIn(prose, tool["description"])

    def test_literature_rule_is_used_and_can_be_left_out(self):
        checked = assess(_opening(), "literature")
        self.assertTrue(checked["ok"], checked["errors"])
        self.assertEqual(checked["record"]["kind"], "literature")
        rule = engine_rule(checked["record"])
        found = _search("C1=CCC1", "C=CC=C", [rule])
        missed = _search("C1=CCC1", "C=CC=C", [])
        used = [event for event in found["network"]["events"].values() if event.get("rule_id") == rule["id"]]
        self.assertEqual(len(found["paths"]), 1)
        self.assertEqual(used[0]["added_rule_kind"], "literature")
        self.assertEqual(len(missed["paths"]), 0)
        with tempfile.TemporaryDirectory() as temporary:
            previous = os.environ.get("POLYMER_UI_DATA")
            os.environ["POLYMER_UI_DATA"] = temporary
            try:
                store_record(checked["record"])
                self.assertEqual([item["id"] for item in enabled_engine_rules()], [rule["id"]])
                from polymer_mechanism_agent.session import execute
                session = {"language": "en"}
                args = {
                    "material": None,
                    "target_smiles": "C=CC=C",
                    "photons": 0,
                    "reactants": [{"smiles": "C1=CCC1", "count": 1, "role": "reactant"}],
                    "research_scope": "other",
                    "depth": 1,
                    "thermal": True,
                }
                import json
                with_rule = execute(temporary, session, "build_search_task", args, "with")
                self.assertTrue(with_rule.get("validated"), with_rule)
                included = json.loads(Path(session["job_path"]).read_text(encoding="utf-8"))
                self.assertIn(rule["id"], [item["id"] for item in included.get("custom_rules", [])])
                self.assertTrue(included.get("include_added_rules"))
                without = execute(temporary, session, "build_search_task", {**args, "use_added_rules": False}, "without")
                self.assertTrue(without.get("validated"), without)
                excluded = json.loads(Path(session["job_path"]).read_text(encoding="utf-8"))
                self.assertNotIn(rule["id"], [item["id"] for item in excluded.get("custom_rules", [])])
                self.assertFalse(excluded.get("include_added_rules"))
            finally:
                if previous is None:
                    os.environ.pop("POLYMER_UI_DATA", None)
                else:
                    os.environ["POLYMER_UI_DATA"] = previous

    def test_lumped_rule_is_rejected_for_literature(self):
        checked = assess(_lumped(), "literature")
        self.assertFalse(checked["ok"])
        self.assertTrue(any("elementary" in error or "lumps" in error for error in checked["errors"]))
        self.assertIsNone(checked["record"])

    def test_user_rule_warns_and_is_labelled(self):
        payload = _lumped()
        payload["citations"] = []
        checked = assess(payload, "user")
        self.assertTrue(checked["ok"], checked["errors"])
        self.assertEqual(checked["record"]["kind"], "user")
        self.assertTrue(checked["warnings"])
        rule = engine_rule(checked["record"])
        found = _search("CCCC", "C=C", [rule])
        missed = _search("CCCC", "C=C", [])
        used = [event for event in found["network"]["events"].values() if event.get("rule_id") == rule["id"]]
        self.assertEqual(used[0]["provenance_label"], LABEL)
        self.assertEqual(len(missed["paths"]), 0)
        from polymer_pathway_ui.exporter import report
        from polymer_pathway_ui.presentation import view
        markdown, document = report(view(found), {"status": "passed"}, "en", {})
        self.assertIn(LABEL, markdown)
        self.assertIn(LABEL, document)

    def _relabelled(self):
        import copy
        import re
        data = copy.deepcopy(_opening())
        data["id"] = "user.cyclobutene_opening_again"
        data["template"]["name"] = "same opening under another id"
        shift = 10

        def bump(text):
            return re.sub(r":(\d+)", lambda match: ":" + str(int(match.group(1)) + shift), text)

        data["template"]["reactant_smarts"] = [bump(text) for text in data["template"]["reactant_smarts"]]
        for edit in data["template"]["bond_edits"]:
            edit["labels"] = [label + shift for label in reversed(edit["labels"])]
        data["template"]["bond_edits"].reverse()
        return data

    def test_every_session_proposes_until_the_user_confirms(self):
        from polymer_mechanism_agent.session import _propose_added_rule
        proposal = _opening()
        with tempfile.TemporaryDirectory() as temporary:
            previous = os.environ.get("POLYMER_UI_DATA")
            os.environ["POLYMER_UI_DATA"] = temporary
            try:
                for intake in (False, True):
                    session = {"language": "en", "rule_intake": intake}
                    result = _propose_added_rule(session, proposal)
                    self.assertEqual(result["status"], "ready_to_confirm", result)
                    self.assertFalse(result["stored"])
                    self.assertEqual(session["pending_added_rule"]["id"], proposal["id"])
                    self.assertEqual(len(list(Path(temporary).glob("added_rules.json"))), 0)
                saved = store_record(session["pending_added_rule"])
                self.assertEqual(saved["id"], proposal["id"])
                self.assertEqual([item["id"] for item in enabled_engine_rules()], [proposal["id"]])
            finally:
                if previous is None:
                    os.environ.pop("POLYMER_UI_DATA", None)
                else:
                    os.environ["POLYMER_UI_DATA"] = previous

    def test_a_disabled_rule_blocks_an_equivalent_replacement(self):
        from polymer_mechanism_agent.session import _propose_added_rule, execute
        checked = assess(_opening(), "auto")
        replacement = self._relabelled()
        self.assertEqual(template_key(checked["record"]["template"]), template_key(assess(replacement, "auto")["record"]["template"]))
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "added_rules.json"
            store_record(checked["record"], path)
            disabled = set_enabled(checked["record"]["id"], False, path)
            previous = os.environ.get("POLYMER_UI_DATA")
            os.environ["POLYMER_UI_DATA"] = temporary
            try:
                session = {"language": "en"}
                refused = _propose_added_rule(session, replacement)
                self.assertEqual(refused["message"], DISABLED_RULE_MESSAGE)
                self.assertFalse(refused["stored"])
                self.assertNotIn("pending_added_rule", session)
                with self.assertRaises(ValueError) as caught:
                    store_record(assess(replacement, "auto")["record"], path)
                self.assertEqual(str(caught.exception), DISABLED_RULE_MESSAGE)
                sneaked = assess(replacement, "auto")["record"]
                sneaked["enabled"] = True
                write_records([disabled, sneaked], path)
                self.assertEqual(enabled_engine_rules(path), [])
                args = {
                    "material": None,
                    "target_smiles": "C=CC=C",
                    "photons": 0,
                    "reactants": [{"smiles": "C1=CCC1", "count": 1, "role": "reactant"}],
                    "research_scope": "other",
                    "depth": 1,
                    "thermal": True,
                }
                built = execute(temporary, session, "build_search_task", args, "without-replacement")
                self.assertTrue(built.get("validated"), built)
                job = __import__("json").loads(Path(session["job_path"]).read_text(encoding="utf-8"))
                self.assertEqual(job.get("custom_rules") or [], [])
            finally:
                if previous is None:
                    os.environ.pop("POLYMER_UI_DATA", None)
                else:
                    os.environ["POLYMER_UI_DATA"] = previous

    def test_task_snapshot_keeps_added_rules_after_a_library_toggle(self):
        checked = assess(_opening(), "literature")
        self.assertTrue(checked["ok"], checked["errors"])
        rule_id = checked["record"]["id"]
        args = {
            "material": None,
            "target_smiles": "C=CC=C",
            "photons": 0,
            "reactants": [{"smiles": "C1=CCC1", "count": 1, "role": "reactant"}],
            "research_scope": "other",
            "depth": 1,
            "thermal": True,
        }
        with tempfile.TemporaryDirectory() as temporary:
            previous = os.environ.get("POLYMER_UI_DATA")
            os.environ["POLYMER_UI_DATA"] = temporary
            try:
                store_record(checked["record"])
                from polymer_mechanism_agent.session import ask, execute
                from polymer_mechanism_agent.store import read
                from disk_backend.src.rule_intake import added_rule_snapshot
                self.assertEqual(added_rule_snapshot({}), [rule_id])
                settings = ({"api_format": "chat", "base_url": "http://unused"}, "test-key")
                with patch("polymer_mechanism_agent.connection.api_settings", return_value=settings), patch("openai.OpenAI"), patch(
                    "polymer_mechanism_agent.provider.invoke", return_value=({"role": "assistant", "content": "Noted."}, {})
                ):
                    ask("Find a pathway.", temporary, language="en")
                state = read(Path(temporary) / "session.json")
                self.assertEqual(state["enabled_added_rule_ids"], [rule_id])
                set_enabled(rule_id, False)
                self.assertEqual(added_rule_snapshot({}), [])
                self.assertEqual(added_rule_snapshot(state), [rule_id])
                kept = execute(temporary, state, "build_search_task", args, "kept")
                self.assertTrue(kept.get("validated"), kept)
                job = json.loads(Path(state["job_path"]).read_text(encoding="utf-8"))
                self.assertIn(rule_id, [item["id"] for item in job.get("custom_rules", [])])
                fresh = {"language": "en"}
                without = execute(temporary, fresh, "build_search_task", args, "fresh")
                self.assertTrue(without.get("validated"), without)
                later = json.loads(Path(fresh["job_path"]).read_text(encoding="utf-8"))
                self.assertNotIn(rule_id, [item["id"] for item in later.get("custom_rules") or []])
                from polymer_pathway_ui.worker import task_added_rules
                self.assertEqual([item["id"] for item in task_added_rules(state)], [rule_id])
                self.assertEqual(task_added_rules({"enabled_added_rule_ids": []}), [])
            finally:
                if previous is None:
                    os.environ.pop("POLYMER_UI_DATA", None)
                else:
                    os.environ["POLYMER_UI_DATA"] = previous

    def test_library_can_turn_a_stored_rule_off(self):
        checked = assess(_opening(), "auto")
        self.assertEqual(checked["record"]["kind"], "literature")
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "added_rules.json"
            store_record(checked["record"], path)
            self.assertEqual(len(enabled_engine_rules(path)), 1)
            set_enabled(checked["record"]["id"], False, path)
            self.assertEqual(enabled_engine_rules(path), [])
            self.assertEqual(enabled_engine_rules(path, ids=[checked["record"]["id"]]), [])
