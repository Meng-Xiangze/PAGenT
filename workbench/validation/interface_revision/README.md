# Interface revision

- Brand signature: Polymer Ageing Genome / Generation Toolkits; Polymer Agent.
- 37 bilingual rule entries include simple reaction schemes and concrete descriptions. Chinese wording was reviewed with the configured DeepSeek model, followed by manual correction of mechanism scope and sulfur terminology. ROO·, HOO·, ROOH and HOOH remain distinct.
- Built-in cards and AI drafts share reaction schemes, names, descriptions, applicability, mechanism notes and references. Incomplete AI display fields are rejected before saving.
- Overview cards compare recorded reactants and products with reaction arrows and mixture plus signs, showing retained polymer fragments and released targets.
- Mechanism diagrams and exported pathway figures omit bond-energy labels. Energy data and the separate energy view are retained.

Reproduce from the repository root after installation:

```powershell
$env:PYTHONPATH='workbench;mechanism_agent;mechanism'
python -m unittest discover -s workbench/tests -p test_rule_documentation.py -q
python -m unittest discover -s workbench/tests -p test_mechanism_display.py -q
```

The chemistry rules and search budgets are unchanged. Model API secrets, raw model context, user sessions and temporary files are excluded.

Checks: 6 rule-documentation tests and 16 mechanism-display tests passed against the staged package. The repository frontend built successfully.
