# Rule-library revision — 2026-11-17

This update splits CO/peroxy oxygen transfer into radical addition and common beta scission, assigns bibliographic sources, uses a shared bibliography formatter, and provides concrete Chinese/English rule descriptions. It changes no unrelated UI features.

## Reproduce the targeted checks

From the repository root after installing the project dependencies:

```powershell
$env:PYTHONPATH='workbench;mechanism_agent;mechanism'
python -m unittest discover -s workbench/tests -p test_rule_documentation.py -q
python -m unittest discover -s workbench/tests -p test_bibliography.py -q
python -m unittest discover -s workbench/tests -p test_co_elementary_steps.py -q
```

CO + HO2 and CO + CH3OO searches used depth 2, expansion budget 40, beam 32, one requested path and the existing 120-second timeout. Both returned one two-step path with mapped replay passing. The compressed examples retain the selected events and their energies; the source receipt contains the bibliography and inspected abstracts.

## Chemical representation

1. ROO· + CO → RO–O–C·=O: O–O remains intact and the radical moves to carbonyl carbon.
2. RO–O–C·=O → RO· + CO2: common beta scission breaks O–O and forms the second C=O.

HO2 uses the same sequence with R = H. Oxygen-isotope tracking and closed-shell-peroxide negative controls are covered by the tests. Ordinary CO is neutral overall; the formal Lewis charge changes belong to its dedicated representation treatment.

## Sources

- Denisov, E. T.; Shestakov, A. F. Reactions of alkoxy and peroxy radicals with carbon monoxide. Kinetics and Catalysis, 2008, 49: 1–10. DOI: 10.1134/S0023158408010011. Addition followed by intermediate fragmentation.
- You, X.; Wang, H.; Goos, E.; Sung, C.-J.; Klippenstein, S. J. Reaction Kinetics of CO + HO2 → Products: Ab Initio Transition State Theory Study with Master Equation Modeling. Journal of Physical Chemistry A, 2007, 111: 4031–4042. DOI: 10.1021/jp067597a.
- Li et al. Reaction pathways and kinetics study on a syngas combustion system: CO + HO2 in an H2O environment. Physical Chemistry Chemical Physics, 2020, 22: 5797–5806. DOI: 10.1039/c9cp06642j.

Complete structured citations and their scope are stored in [rule_library.json](../../polymer_pathway_ui/rule_library.json). Bibliography metadata and chemical applicability are separate fields. No DFT calculation is run by these checks.

## Checks in this update

14 targeted tests passed: 6 bilingual documentation checks, 3 bibliography checks and 5 elementary CO-step checks. The targeted frontend built successfully against the existing repository frontend, with no other local UI features included.
