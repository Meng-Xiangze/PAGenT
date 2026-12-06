# Live cases

Each case folder stores only two files. Nothing else is stored there.

- `session.json` is one JSON object. It is the conversation itself.
- `decisions.jsonl` is one JSON object per line. It is the run log beside that conversation.

The record can be traced from these two files alone. Do not add a README, a verified-run record, an engine result, a mechanism page, a screenshot, or a runner script to the folder. `[01-pe-radical-co2](01-pe-radical-co2/)`, `[02-ipp-ketone-end](02-ipp-ketone-end/)`, `[03-ps-styrene](03-ps-styrene/)`, `[04-plla-lactide](04-plla-lactide/)`, `[05-pet-terephthalic-acid](05-pet-terephthalic-acid/)`, `[06-pe-backbone-alkene](06-pe-backbone-alkene/)`, `[07-pp-backbone-alkene](07-pp-backbone-alkene/)`, `[08-pmma-mma](08-pmma-mma/)`, `[09-pmma-radical-mma](09-pmma-radical-mma/)`, `[10-pvc-hcl](10-pvc-hcl/)`, `[11-ptfe-tfe](11-ptfe-tfe/)`, `[12-disulfide-ss](12-disulfide-ss/)`, `[13-pe-hydroperoxide](13-pe-hydroperoxide/)`, `[14-pdms-formaldehyde](14-pdms-formaldehyde/)`, `[15-pmma-photo-mma](15-pmma-photo-mma/)`, `[16-pet-tpa](16-pet-tpa/)`, `[17-pla-lactic-acid](17-pla-lactic-acid/)`, `[18-pa6-amide](18-pa6-amide/)`, `[19-pu-urethane](19-pu-urethane/)`, `[20-pdms-sio](20-pdms-sio/)`, `[21-pla-lactate](21-pla-lactate/)`, `[22-pet-terephthalate](22-pet-terephthalate/)`, `[23-bpa-pc-phenoxide](23-bpa-pc-phenoxide/)`, `[24-pbat-carboxylate](24-pbat-carboxylate/)`, `[25-pbd-hydroperoxide](25-pbd-hydroperoxide/)`, `[26-pe-endoperoxide](26-pe-endoperoxide/)`, `[27-pvc-alkene](27-pvc-alkene/)`, `[28-pvac-acetic-acid](28-pvac-acetic-acid/)`, `[29-pe-norrish-ii](29-pe-norrish-ii/)`, and `[30-pdms-silanolate](30-pdms-silanolate/)` are stored in this format. Cases `31` through `82` below still have the earlier files until they are replaced the same way.

Cases `01` through `05` used model `deepseek-flash`, with thinking enabled and reasoning effort `low`. Every `research_api` line in their `decisions.jsonl` files has `"model": "deepseek-flash"` and `"reasoning_effort": "low"`. The files have no separate thinking on/off field. Each of those calls has `reasoning_tokens` greater than 0.

Cases `06` through `10` used model `deepseek-flash`, with thinking enabled and reasoning effort `low`. Every `research_api` line in their `decisions.jsonl` files has `"model": "deepseek-flash"` and `"reasoning_effort": "low"`. The files have no separate thinking on/off field. One call in `06` has `reasoning_tokens` 0; every other call in these five runs has `reasoning_tokens` greater than 0.

Cases `06` through `10` were run on code `3405221`.

Cases `11` through `15` used model `deepseek-flash`, with thinking enabled and reasoning effort `low`. Every `research_api` line in their `decisions.jsonl` files has `"model": "deepseek-flash"` and `"reasoning_effort": "low"`. The files have no separate thinking on/off field. Each of those calls has `reasoning_tokens` greater than 0.

Cases `11` through `15` were run on code `f722423`.

Cases `16` through `20` used model `deepseek-flash`, with thinking enabled and reasoning effort `low`. Every `research_api` line in their `decisions.jsonl` files has `"model": "deepseek-flash"` and `"reasoning_effort": "low"`. The files have no separate thinking on/off field. Each of those calls has `reasoning_tokens` greater than 0.

Cases `16` through `20` were run on code `f722423`.

Cases `21` through `25` used model `deepseek-flash`, with thinking enabled and reasoning effort `low`. Every `research_api` line in their `decisions.jsonl` files has `"model": "deepseek-flash"` and `"reasoning_effort": "low"`. The files have no separate thinking on/off field. Each of those calls has `reasoning_tokens` greater than 0.

Cases `21` through `25` were run on code `7edbfff`.

Cases `26` through `30` used model `deepseek-flash`, with thinking enabled and reasoning effort `low`. Every `research_api` line in their `decisions.jsonl` files has `"model": "deepseek-flash"` and `"reasoning_effort": "low"`. The files have no separate thinking on/off field. Each of those calls has `reasoning_tokens` greater than 0, except one call in `30`, which has `"reasoning_tokens": 0`.

Cases `26` through `30` were run on code `e610e16`.

## What `session.json` stores

The object uses `"schema": "mechanism-generation-session-v1"`. The fields that carry the run are:

| Field | What it stores |
| --- | --- |
| `last_user_text` | The user prompt. `question` may be `null`; the same prompt is `messages[0]`. |
| `messages` | The full conversation in order: the user prompt, each model reply, each tool receipt. |
| `journal` | Every tool call, keyed by `call_id`. This holds what the model submitted and the complete receipt, including the pool after that call. |
| `material_pool` | The pool at the end of the run. |
| `n` | The step number at the end. It starts at 1 once the structure is defined and increases by 1 only when a step is accepted. |
| `model_conditions` | Conditions recorded for the run, for example `{"light": "dark", "max_photons": 0}`. |
| `status` | How the run ended, for example `reported`. |
| `api_calls` | How many times the model was called. |
| `language`, `api_format` | Language of the run, and the API format. |
| `turn_started` | Unix time when the user prompt was recorded. |
| `report` | The model's final written report. |

There is no separate total wall-clock field. Wall clock is the last message `created_at` minus the first message `created_at`. `turn_started` is that same start. `journal` `started_at` / `completed_at` cover only the tool's own execution, not the wait for the model.

A user message:

```json
{
  "role": "user",
  "content": "Consider polyethylene (PE) in air, without irradiation. Assume a carbon-centered radical is already present at an internal site on the PE backbone. Starting from that radical, propose a plausible reaction pathway that ultimately releases carbon dioxide (CO₂).",
  "created_at": 1796320911.4352772
}
```

A `journal` entry for a chemical step. The model submits only `rule_id` and `atom_roles`. It does not submit a bond-change table. `model_tool` is the name the model called. `tool` is the internal name.

```json
{
  "status": "complete",
  "tool": "verify_step",
  "model_tool": "check_steps",
  "arguments": {
    "rule_id": "radical.H_atom_abstraction",
    "atom_roles": {"a": 7, "b": 9}
  },
  "started_at": 1796320971.1858335,
  "completed_at": 1796320971.1885018
}
```

On success the `result` is `accepted`, `n` increases, and the result contains the complete `pool` plus `replaced`. Existing atom numbers do not change. A new atom, including a hydrogen the tool must write as `[H]`, is assigned the next number by the pool. If an open site number moved, `from_open_sites` records `was` / `now`. From that same step, after `*CCC(OO·)CC*` abstracted a hydrogen from another chain:

```json
{
  "status": "accepted",
  "n": 3,
  "rule_id": "radical.H_atom_abstraction",
  "atom_roles": {"a": 7, "b": 9},
  "replaced": {
    "consumed_mol_ids": ["mol_3", "mol_4"],
    "new_molecules": [
      {
        "mol_id": "mol_5",
        "atoms": [1, 2, 3, 4, 5, 6, 7, 12],
        "from_open_sites": [
          {"was": "s1", "atom": 1, "now": "s1"},
          {"was": "s2", "atom": 5, "now": "s2"}
        ],
        "open_sites": ["s1", "s2"],
        "new_atoms": [12]
      }
    ]
  }
}
```

That `result` also contains the complete `pool`. The new hydrogen is atom 12, bonded to oxygen 7. It is a numbered atom because it now sits on oxygen. Hydrogen that stays on carbon remains that carbon's `hydrogen` count, not a numbered atom. `*` is not an atom. An open continuation is an open site on a real atom. The hydroperoxide piece after that step:

```json
{
  "mol_id": "mol_5",
  "atoms": [
    {"number": 1, "element": "C", "formal_charge": 0, "unpaired_electrons": 0, "hydrogen": 2},
    {"number": 2, "element": "C", "formal_charge": 0, "unpaired_electrons": 0, "hydrogen": 2},
    {"number": 3, "element": "C", "formal_charge": 0, "unpaired_electrons": 0, "hydrogen": 1},
    {"number": 4, "element": "C", "formal_charge": 0, "unpaired_electrons": 0, "hydrogen": 2},
    {"number": 5, "element": "C", "formal_charge": 0, "unpaired_electrons": 0, "hydrogen": 2},
    {"number": 6, "element": "O", "formal_charge": 0, "unpaired_electrons": 0, "hydrogen": 0},
    {"number": 7, "element": "O", "formal_charge": 0, "unpaired_electrons": 0, "hydrogen": 0},
    {"number": 12, "element": "H", "formal_charge": 0, "unpaired_electrons": 0, "hydrogen": 0}
  ],
  "bonds": [
    {"atoms": [1, 2], "order": 1},
    {"atoms": [2, 3], "order": 1},
    {"atoms": [3, 4], "order": 1},
    {"atoms": [3, 6], "order": 1},
    {"atoms": [4, 5], "order": 1},
    {"atoms": [6, 7], "order": 1},
    {"atoms": [7, 12], "order": 1}
  ],
  "open_sites": [{"site": "s1", "atom": 1}, {"site": "s2", "atom": 5}]
}
```

On failure the result keeps the original pool, `n` does not change, and every error is in the receipt. The defined structure for this case was `*CC[CH]CC*.O=O`: carbon 3 is the radical, oxygens 6 and 7 are triplet O₂, sites `s1` at atom 1 and `s2` at atom 5.

The final report and the stepwise drawings are also in this file. The model calls `draw`. The journal records it as `tool` `draw_chemistry` and `model_tool` `draw`. The arguments are `reactants`, `products`, and `caption`, all as written SMILES. The result is `status` `drawn`, `basis` `illustration`, `reaction_verified` `false`, and `chemical_drawing` of the form `{"kind": "reaction", "reactants": [...], "products": [...], "caption": "..."}`. A drawing does not change the pool or `n`.

## What `decisions.jsonl` stores

One object per line, appended in time order. It is not a second copy of the conversation.

`kind: "research_api"` is written after each model call. It stores the time, model, API format, reasoning effort, and token usage. It does not store the prompt, the reply, or the tool arguments.

```json
{
  "time": 1796384530.4346237,
  "kind": "research_api",
  "model": "deepseek-flash",
  "api_format": "chat",
  "reasoning_effort": "low",
  "usage": {
    "completion_tokens": 12832,
    "prompt_tokens": 22660,
    "total_tokens": 35492,
    "completion_tokens_details": {"reasoning_tokens": 12575}
  }
}
```

`kind: "research_tool"` is written after each tool returns. `call_id` matches the `journal` key. `result` is the same receipt as in `session.json`. It does not store the model's arguments.

```json
{
  "time": 1796320964.7838132,
  "kind": "research_tool",
  "call_id": "call_00_q0E9ZFtx3NguF16ItTxa5366",
  "tool": "define_structure"
}
```

The examples above are from `01-pe-radical-co2`, trimmed. The files themselves are complete. In that run the first user message is at 1796384460.1514053 and the final report is at 1796384599.1606843. `n` is 10. `api_calls` is 21. `status` is `reported`.

## Earlier archive

These 82 runs are the published record for all 54 cells of the polymer × degradation-mode matrix. Six of those cells are negative, control, or boundary records: `54`, `56`, `66`, `67`, `68`, and `69`. Cases `54`, `56`, `66`, and `68` store no elementary pathway. Cases `67` and `69` store a graph that does not carry out the acid chemistry named in the prompt; the notes below record what each graph contains. The remaining runs store a replayed pathway (`generation_reviewed`). Some cells have more than one archived run. This list is separate from the scenario question list in `../scenarios.md` and from the earlier catalog in `../deepseek-cases.md`.

Cases `31` through `82` still contain the earlier `README.md`, `verified-run.json`, and, where a pathway was stored, `result.json.gz` and `mechanism.html`. Cases `54`, `56`, and `66` contain `README.md` and `verified-run.json` only. Case `68` contains `README.md`, `verified-run.json`, and `result.json.gz`, and it has no `mechanism.html`. Cases `01` through `30` no longer have those files.

## Grey cells

`54` ends `not_achievable`: oxygen-free PVC pyrolysis does not reach free phosgene. `56` is the dry BPA-polycarbonate photo-Fries control and ends `no_hit` (no proton source, no accepted pathway). `66` ends `not_achievable`: saturated polyethylene in aqueous base, in the dark and without oxygen, has no alkaline hydrolytic scission. The published polycarbonate records in this archive are `23` (alkaline hydrolysis), `55` (photo-Fries with a proton source), and `56` (dry photo-Fries control).

`67-pe-acid-autocatalytic-infeasible` asked for acid-autocatalytic backbone scission of saturated polyethylene with a trace of acetic acid or HCl, in the dark, under anaerobic conditions, at mild to moderate temperature. The stored graph is an unflagged 5-step thermal radical cascade: `radical.sigma_homolysis`, `radical.H_atom_abstraction`, `radical.acyloxy_decarboxylation`, `radical.H_atom_abstraction`, `radical.beta_scission` (three polymer-window expansions sit beside those steps). The stored net bond-enthalpy change is +333 kJ/mol (`net_dH_bond_kJ_mol` and `net_dH_state_aware_kJ_mol`; no DFT). Photons are 0. Acetic acid is consumed and is absent at the end. HCl takes no chemical step and is still present at the end. Run status is `generation_reviewed`. The exported report notes that initiation is high-barrier homolysis rather than an acid-catalysed event, that HCl has no acid-specific step, and that the acid is not restored. It does not call the cascade unrealistic, and it does not close the case as infeasible.

`68-pbd-alkaline-hydrolysis-infeasible` is a clean negative. Run status is `reported`. The verified-run step list is empty (0 elementary steps). `result.json.gz` has 0 paths and stopped on `wall_time_budget`. There is no `mechanism.html`. The written report concludes that a 1,4-polybutadiene backbone of only C–C and C=C bonds cannot undergo alkaline hydrolytic scission to alcohol or carboxylate ends under aqueous base, in the dark, without oxygen, at mild hydrolysis temperature. The verification replay covers the search dump (1202 events, 0 paths), not an accepted mechanism.

`69-pbd-acid-autocatalytic-control` is a report-versus-graph mismatch. The written report says the chain cut would be β-scission of a backbone carbenium ion, that this step is not in the built-in library, and that thermal σ-homolysis is not acid-catalysed and was not the route used. The stored graph is a 2-step thermal radical scission: `radical.sigma_homolysis`, then `radical.H_atom_abstraction` (three window expansions sit beside those steps). The stored net bond-enthalpy change is +348 kJ/mol. Photons are 0. HCl is idle: it takes no chemical step and is still present at the end. Run status is `generation_reviewed`.

## Disulfide photohomolysis

`78-polydisulfide-photo-homolysis` (archived run `aade2bd9fe0d`, commit `563c274`) passed cleanly in one step after the S–S photohomolysis chromophore rule was added. The stored step is `photo.absorption.disulfide` (`photon_absorption`), with `photons=1` and 0 `verify_step` rejections. One `submit_mechanism` was accepted.

## Cellulose repeat

Cases `64`, `80`, `81`, and `82` use the β-(1→4) D-glucopyranose repeat `OC[C@H]1O[C@@H](O[*:1])[C@H](O)[C@@H](O)C1[*:2]`. Case `52` uses the same β-(1→4) connectivity with stereochemistry left unspecified: `OCC1OC(O[*:1])C(O)C(O)C1[*:2]`. Case `64` is inert thermal 1,2-dehydration across C5–C6 on the stereospecific repeat. The verified alkene is the exocyclic `C5=CH2` on that ring, and water is released.

## Catalog

| # | Folder | Subject |
| --- | --- | --- |
| 01 | [01-pe-radical-co2](01-pe-radical-co2/) | CO₂ from an internal polyethylene radical in the dark |
| 02 | [02-ipp-ketone-end](02-ipp-ketone-end/) | Thermal oxidation of isotactic polypropylene |
| 03 | [03-ps-styrene](03-ps-styrene/) | Thermal release of styrene from polystyrene |
| 04 | [04-plla-lactide](04-plla-lactide/) | Stepwise thermal release of (S,S)-L-lactide from PLLA |
| 05 | [05-pet-terephthalic-acid](05-pet-terephthalic-acid/) | Photo-oxidative release of terephthalic acid from PET |
| 06 | [06-pe-backbone-alkene](06-pe-backbone-alkene/) | Thermal formation of a backbone double bond in polyethylene |
| 07 | [07-pp-backbone-alkene](07-pp-backbone-alkene/) | Thermal formation of a backbone double bond in polypropylene |
| 08 | [08-pmma-mma](08-pmma-mma/) | Thermal release of methyl methacrylate from PMMA |
| 09 | [09-pmma-radical-mma](09-pmma-radical-mma/) | Thermal backbone cleavage of PMMA and release of MMA |
| 10 | [10-pvc-hcl](10-pvc-hcl/) | Thermal dehydrochlorination of PVC releasing HCl |
| 11 | [11-ptfe-tfe](11-ptfe-tfe/) | Thermal depolymerization of PTFE releasing tetrafluoroethylene |
| 12 | [12-disulfide-ss](12-disulfide-ss/) | Thermal cleavage of a backbone disulfide to thiyl radicals |
| 13 | [13-pe-hydroperoxide](13-pe-hydroperoxide/) | Thermo-oxidative formation of a backbone hydroperoxide on polyethylene |
| 14 | [14-pdms-formaldehyde](14-pdms-formaldehyde/) | Thermo-oxidative release of formaldehyde from poly(dimethylsiloxane) |
| 15 | [15-pmma-photo-mma](15-pmma-photo-mma/) | Photochemical release of methyl methacrylate from poly(methyl methacrylate) |
| 16 | [16-pet-tpa](16-pet-tpa/) | Photo-oxidative release of terephthalic acid from poly(ethylene terephthalate), including a Norrish type I cleavage |
| 17 | [17-pla-lactic-acid](17-pla-lactic-acid/) | Acid-catalyzed hydrolysis of poly(lactic acid) to free lactic acid |
| 18 | [18-pa6-amide](18-pa6-amide/) | Acid-catalyzed hydrolysis of a nylon 6 (PA6) backbone amide |
| 19 | [19-pu-urethane](19-pu-urethane/) | Acid-catalyzed hydrolysis of a urethane linkage in a polyurethane made from MDI and 1,4-butanediol |
| 20 | [20-pdms-sio](20-pdms-sio/) | Acid-catalyzed hydrolysis of a PDMS backbone Si–O bond |
| 21 | [21-pla-lactate](21-pla-lactate/) | Alkaline hydrolysis of poly(lactic acid) to free lactate |
| 22 | [22-pet-terephthalate](22-pet-terephthalate/) | Alkaline hydrolysis of poly(ethylene terephthalate) to free terephthalate |
| 23 | [23-bpa-pc-phenoxide](23-bpa-pc-phenoxide/) | Alkaline hydrolysis of bisphenol-A polycarbonate to a phenoxide terminus |
| 24 | [24-pbat-carboxylate](24-pbat-carboxylate/) | Alkaline hydrolysis of a PBAT backbone ester to a carboxylate terminus and a hydroxyl terminus |
| 25 | [25-pbd-hydroperoxide](25-pbd-hydroperoxide/) | Singlet-oxygen ene reaction on a polybutadiene chain to a chain-bound allylic hydroperoxide |
| 26 | [26-pe-endoperoxide](26-pe-endoperoxide/) | Cyclic endoperoxide from singlet oxygen and one conjugated diene unit in a polyethylene chain |
| 27 | [27-pvc-alkene](27-pvc-alkene/) | Formation of a backbone double bond in moist, alkaline PVC |
| 28 | [28-pvac-acetic-acid](28-pvac-acetic-acid/) | Thermal release of acetic acid from poly(vinyl acetate) |
| 29 | [29-pe-norrish-ii](29-pe-norrish-ii/) | Norrish type II scission of a polyethylene ketone |
| 30 | [30-pdms-silanolate](30-pdms-silanolate/) | Alkaline hydrolysis of PDMS to silanolate or silanol chain ends |
| 31 | [31-thioether-singlet-oxygen-sulfoxide](31-thioether-singlet-oxygen-sulfoxide/) | Singlet-oxygen oxidation of a backbone thioether to a sulfoxide |
| 32 | [32-pe-humid-air-carboxylic-acid](32-pe-humid-air-carboxylic-acid/) | Carboxylic acid from hydroperoxidized polyethylene in humid air |
| 33 | [33-polyene-ring-or-h2](33-polyene-ring-or-h2/) | Ring closure or hydrogen release from a conjugated polyene |
| 34 | [34-pe-ketone-norrish-i-scission](34-pe-ketone-norrish-i-scission/) | Norrish type I scission of a polyethylene ketone |
| 35 | [35-pvc-hcl-autocatalytic-zip](35-pvc-hcl-autocatalytic-zip/) | Hydrogen chloride lengthening a conjugated polyene on PVC |
| 36 | [36-cellulose-acetate-vinegar-syndrome](36-cellulose-acetate-vinegar-syndrome/) | Acetic acid cleaving another acetate group on cellulose acetate |
| 37 | [37-pet-carboxyl-autocatalytic-hydrolysis](37-pet-carboxyl-autocatalytic-hydrolysis/) | PET ester cleavage led by an existing carboxylic-acid end |
| 38 | [38-pe-infectious-hydroperoxide](38-pe-infectious-hydroperoxide/) | A polyethylene hydroperoxide formed beside a small-molecule hydroperoxide |
| 39 | [39-nylon6-acetic-acid-cross-infection](39-nylon6-acetic-acid-cross-infection/) | Acetic-acid cleavage of a nylon-6 amide in moist air |
| 40 | [40-pbd-ozone-aldehyde-end](40-pbd-ozone-aldehyde-end/) | Ozone cleavage of polybutadiene to an aldehyde chain end |
| 41 | [41-pom-acid-formaldehyde](41-pom-acid-formaldehyde/) | Acid-catalyzed release of formaldehyde from a polyoxymethylene hemiacetal end |
| 42 | [42-pp-thermo-oxidation-tertiary-hydroperoxide](42-pp-thermo-oxidation-tertiary-hydroperoxide/) | Thermo-oxidative formation of a tertiary hydroperoxide on polypropylene |
| 43 | [43-ps-photo-oxidation-benzylic-hydroperoxide](43-ps-photo-oxidation-benzylic-hydroperoxide/) | Photo-oxidative formation of a benzylic hydroperoxide on polystyrene |
| 44 | [44-pva-thermal-dehydration](44-pva-thermal-dehydration/) | Thermal dehydration of poly(vinyl alcohol) |
| 45 | [45-nr-thermo-oxidation-allylic-hydroperoxide](45-nr-thermo-oxidation-allylic-hydroperoxide/) | Thermo-oxidative formation of an allylic hydroperoxide on natural rubber |
| 46 | [46-peo-thermo-oxidation-alpha-alkoxy-hydroperoxide](46-peo-thermo-oxidation-alpha-alkoxy-hydroperoxide/) | Thermo-oxidative formation of an α-alkoxy hydroperoxide on poly(ethylene oxide) |
| 47 | [47-pla-thermo-oxidation-methine-hydroperoxide](47-pla-thermo-oxidation-methine-hydroperoxide/) | Thermo-oxidative formation of a methine hydroperoxide on PLA |
| 48 | [48-pa66-alkaline-hydrolysis](48-pa66-alkaline-hydrolysis/) | Alkaline hydrolysis of nylon 6,6 to a carboxylate chain end |
| 49 | [49-pet-thermal-vinyl-ester-end](49-pet-thermal-vinyl-ester-end/) | Anaerobic thermal scission of PET to a vinyl ester end and a carboxylic acid end |
| 50 | [50-pu-thermal-isocyanate-release](50-pu-thermal-isocyanate-release/) | Thermal dissociation of a polyurethane linkage to isocyanate and alcohol ends |
| 51 | [51-pmma-alkaline-hydrolysis-methanol](51-pmma-alkaline-hydrolysis-methanol/) | Alkaline hydrolysis of PMMA side-chain esters to methanol |
| 52 | [52-cellulose-acid-glycosidic-hydrolysis](52-cellulose-acid-glycosidic-hydrolysis/) | Acid hydrolysis of a cellulose glycosidic bond |
| 53 | [53-pp-hydroxyl-radical-scission](53-pp-hydroxyl-radical-scission/) | Hydroxyl-radical attack on polypropylene leading to chain scission |
| 54 | [54-pvc-anaerobic-phosgene-infeasible](54-pvc-anaerobic-phosgene-infeasible/) | No route from oxygen-free PVC pyrolysis to phosgene |
| 55 | [55-bpa-pc-photo-fries-acidic-water](55-bpa-pc-photo-fries-acidic-water/) | Photo-Fries rearrangement of BPA polycarbonate with a proton source present |
| 56 | [56-bpa-pc-photo-fries-dry-control](56-bpa-pc-photo-fries-dry-control/) | Photo-Fries rearrangement of dry BPA polycarbonate with no proton source (control) |
| 57 | [57-pvdf-thermal-hf](57-pvdf-thermal-hf/) | Thermal release of hydrogen fluoride from PVDF |
| 58 | [58-pan-ia-thermal-nitrile-cyclization](58-pan-ia-thermal-nitrile-cyclization/) | Itaconic acid-initiated nitrile cyclization in an acrylonitrile–itaconic acid copolymer |
| 59 | [59-pvc-thermo-oxidation-hydroperoxide](59-pvc-thermo-oxidation-hydroperoxide/) | Thermo-oxidative formation of a backbone hydroperoxide on PVC |
| 60 | [60-pa6-thermo-oxidation-hydroperoxide](60-pa6-thermo-oxidation-hydroperoxide/) | Thermo-oxidative formation of an N-vicinal hydroperoxide on polyamide 6 |
| 61 | [61-pmma-thermo-oxidation-hydroperoxide](61-pmma-thermo-oxidation-hydroperoxide/) | Thermo-oxidative formation of a hydroperoxide on PMMA |
| 62 | [62-pet-hydroxyl-radical-scission](62-pet-hydroxyl-radical-scission/) | Hydroxyl-radical-initiated oxidative chain scission of PET |
| 63 | [63-peo-thermal-scission](63-peo-thermal-scission/) | Inert thermal radical chain scission of poly(ethylene oxide) |
| 64 | [64-cellulose-thermal-dehydration](64-cellulose-thermal-dehydration/) | Inert thermal dehydration of β-(1→4)-cellulose to an unsaturated anhydroglucose ring |
| 65 | [65-nr-photo-oxidation-hydroperoxide](65-nr-photo-oxidation-hydroperoxide/) | Photo-oxidative formation of an allylic hydroperoxide on natural rubber |
| 66 | [66-pe-alkaline-hydrolysis-infeasible](66-pe-alkaline-hydrolysis-infeasible/) | Negative control: alkaline hydrolytic chain scission of saturated polyethylene |
| 67 | [67-pe-acid-autocatalytic-infeasible](67-pe-acid-autocatalytic-infeasible/) | Acid-autocatalytic backbone scission of saturated polyethylene |
| 68 | [68-pbd-alkaline-hydrolysis-infeasible](68-pbd-alkaline-hydrolysis-infeasible/) | Alkaline hydrolytic backbone scission of 1,4-polybutadiene |
| 69 | [69-pbd-acid-autocatalytic-control](69-pbd-acid-autocatalytic-control/) | Acid-autocatalytic degradation of 1,4-polybutadiene |
| 70 | [70-pvc-photo-dehydrochlorination](70-pvc-photo-dehydrochlorination/) | UV photolysis of PVC to HCl and a backbone alkene |
| 71 | [71-pvc-hydroxyl-radical-oxidation](71-pvc-hydroxyl-radical-oxidation/) | Hydroxyl-radical oxidation of PVC to a backbone hydroperoxide |
| 72 | [72-pvac-acetic-acid-autocatalysis](72-pvac-acetic-acid-autocatalysis/) | Acetic-acid-assisted deacetylation of PVAc |
| 73 | [73-pmma-hydroxyl-radical-scission](73-pmma-hydroxyl-radical-scission/) | Hydroxyl-radical oxidation or scission of PMMA |
| 74 | [74-pa6-hydroxyl-radical-oxidation](74-pa6-hydroxyl-radical-oxidation/) | Hydroxyl-radical formation of an N-vicinal hydroperoxide on PA6 |
| 75 | [75-peo-photo-oxidation-hydroperoxide](75-peo-photo-oxidation-hydroperoxide/) | Photo-oxidative formation of an α-ether hydroperoxide on PEO |
| 76 | [76-pom-acid-hydrolysis-formaldehyde](76-pom-acid-hydrolysis-formaldehyde/) | Acid hydrolysis of POM to free formaldehyde |
| 77 | [77-peo-hydroxyl-radical-scission](77-peo-hydroxyl-radical-scission/) | Hydroxyl-radical oxidation or scission of PEO |
| 78 | [78-polydisulfide-photo-homolysis](78-polydisulfide-photo-homolysis/) | UV photohomolysis of an aliphatic polydisulfide to thiyl ends |
| 79 | [79-pdms-acid-autocatalytic-cleavage](79-pdms-acid-autocatalytic-cleavage/) | Acid-catalyzed siloxane cleavage of PDMS with catalyst regeneration |
| 80 | [80-cellulose-thermo-oxidation-hydroperoxide](80-cellulose-thermo-oxidation-hydroperoxide/) | Thermo-oxidative formation of a ring-carbon hydroperoxide on β-(1→4)-cellulose |
| 81 | [81-cellulose-photo-oxidation-hydroperoxide](81-cellulose-photo-oxidation-hydroperoxide/) | Photo-oxidative formation of a ring-carbon hydroperoxide on β-(1→4)-cellulose |
| 82 | [82-cellulose-hydroxyl-radical-oxidation](82-cellulose-hydroxyl-radical-oxidation/) | Hydroxyl-radical oxidation of β-(1→4)-cellulose |
