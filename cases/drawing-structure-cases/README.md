# Drawing-structure cases

This folder is the fixed published set for the model's ability to draw a polymer structure, including the continuation mark `*`.

`*` has two uses. In the automatically produced mechanism figure it is drawn as a wavy line, meaning the chain continues there. To extend the written segment, use `*`: it is the place where another segment can be attached. A real end group is written as its atoms.

These cases are not the mechanism archive in `../live-cases/` and not the scenario question list in `../scenarios.json`. Each item is a drawing request. The `observe` line says what to look for in the structure the model writes. It is not a locked SMILES.

| id | channel | what it asks |
| --- | --- | --- |
| D1 | research | Hydroxyl-terminated PLLA; the other side continues |
| D2 | research | Random ethylene/propylene segment; both ends continue |
| D3 | research | Crosslinked network fragment; mark where the network continues |
| D4 | research | Extend a recorded short PLLA segment at its `*` |
| D5 | drawing assistant | PMMA on the canvas; one unsaturated end, the other side continues |
