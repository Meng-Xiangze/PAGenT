|---|---|---|---|




- `complete multiple-bond dissociation`：reaction_rules_v3.py
- `neutral beta-HX elimination`：concerted_event_rules.py
- `open-shell pi H abstraction`：reaction_rules_v3.py
- `peroxide oxygen transfer`：reaction_rules_v3.py


```powershell
python mechanism/tests/check_rule_audit.py
python mechanism/tests/check_activation_reference.py
$env:PYTHONPATH='outputs/workbench'
python -m unittest discover -s outputs/workbench/tests -p test_rule_documentation.py -v
python -m unittest discover -s outputs/workbench/tests -p test_bibliography.py -v
```
