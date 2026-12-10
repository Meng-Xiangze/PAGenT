# Intake rule standard

This is the only rule standard. The checker reads the `standard` block below. When you propose a rule, follow this prose. A rule the checker does not accept is not stored.

An added rule is one local reaction the built-in set does not already contain. It uses the same template as every other added rule: mapped SMARTS, bond edits, and atom edits. There is no second reaction engine.

## What you must send

- `id`: `user.` followed by a short snake_case name.
- `description`: one or two plain sentences saying what the step does.
- `template`:
  - `name`: a short name.
  - `condition`: `thermal`.
  - `reactant_smarts`: one or two SMARTS patterns. Each pattern is one connected piece. Every atom has its own positive map number (`[CH2:1]`), and the numbers are not reused.
  - `bond_edits`: each edit is `{labels: [a, b], before, after}` with bond orders 0, 1, 2, or 3. `before` is the bond on the reactant. `after` is the bond on the product. 0 means no bond.
  - `atom_edits`: each edit is `{label, field, before, after}`. `field` is `charge` or `radicals`. Use an empty list when no atom changes charge or radical count.
  - `oxygen_edits` (optional): each edit is `{label, before, after}` on an oxygen atom of O2. `before` is the term that O2 must have (`X3Sigma_g-`, `a1Delta_g`, or `b1Sigma_g+`). `after` is the term of the O2 that holds this label after the step. Use `null` for either side you do not set. An O2 with no term is X3Sigma_g-.
- `test_reactants`: one small molecule, or two, as SMILES.
- `expected_products`: the SMILES the step must produce from that test. List each product molecule.
- `citations`: a DOI or a full reference for each source. Use an empty list only when you are not claiming a literature rule.

## One elementary step

A literature rule is one elementary step: one transition state, not several reactions written as one.

The checker counts the bonds whose order changes.

- Those bond changes must belong to one reaction, not two reactions placed in the same template.
- A ring that the step needs as its transition-state ring can have at most 7 atoms. A ring of 8 or more is rejected.
- Do not use a polymer trick. No dummy atom (`*`), no atomic number 0, no open continuation port, and no dot that glues two pieces into one pattern.

A step that only breaks one bond, or that moves one atom between two sites, is the usual case. A concerted step is allowed when every bond change sits on one ring of 7 atoms or fewer. Two separate bond breaks that are not on one such ring are a lumped multi-step change. Do not send those as a literature rule.

The products must contain the same atoms as the reactants. The total charge does not change.

## The test

The checker runs your template on `test_reactants`. It accepts the proposal only when that run produces `expected_products`. A description of the reaction is not a substitute for this test. Acceptance still does not save the rule.

## Literature or user

A literature rule needs a citation and must pass the elementary-step check. You find the citation yourself, from computational or experimental work on that one step. If this session has a web search tool, you may use it. If it does not, still fill in the citation. The program checks that the field is present. It does not look the paper up.

A user rule is one the user asserts. It can be unpublished, and it does not have to be elementary. It still has to parse, stay atom- and charge-balanced, and fire on the test. If it fails the elementary-step check, the program keeps it and warns. The step is marked user-asserted, not literature-verified.

In the rule-library chat, say what you found. The program chooses literature when the elementary check passes and a citation is present. Otherwise it chooses user and shows the warning.

In every session, research or rule-intake, `propose_added_rule` only prepares the rule. The workbench shows the proposal and the check. The user confirms or discards it. Nothing is saved before that confirmation.

If the user has disabled an added rule, do not submit that reaction again under a new id. The checker treats two templates as the same after canonicalisation (atom maps and SMARTS writing order do not matter). It replies that the user turned that rule off, and it does not save or apply an equivalent replacement on a task.

```standard
{
  "id_pattern": "^user\\.[a-z][a-z0-9_]{0,80}$",
  "conditions": ["thermal"],
  "reactant_pattern_min": 1,
  "reactant_pattern_max": 2,
  "bond_orders": [0, 1, 2, 3],
  "atom_fields": ["charge", "radicals"],
  "oxygen_terms": ["X3Sigma_g-", "a1Delta_g", "b1Sigma_g+"],
  "max_transition_ring": 7,
  "max_acyclic_bond_changes": 3,
  "forbidden_smarts_markers": ["*", "[#0]", "."],
  "literature_requires_citation": true,
  "literature_requires_elementary": true,
  "user_elementary_failure": "warning",
  "provenance_label_user": "user-asserted, not literature-verified"
}
```
