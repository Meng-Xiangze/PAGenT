# Case 71

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

Consider a polybutadiene chain reacting with singlet molecular oxygen (¹O₂). Singlet oxygen is in unlimited supply. Propose a plausible elementary pathway that forms an allylic hydroperoxide on the chain.

## Starting pool

Submitted SMILES · `[*:1][CH2:1][CH:2]=[CH:3][CH2:4][*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]=[CH:3][CH2:4]*`

`[O:5]=[O:6]` · a1Delta_g

### Modelling assumptions

The polybutadiene is 1,4-regular, repeat unit -CH2-CH=CH-CH2-; one repeat is drawn as the window with open continuation sites s1 and s2, and the C-C inter-unit bond is supplied by chain expansion.

The stated 1O2 is singlet molecular oxygen in the a1Delta_g state; unlimited supply as stated.

No light, solvent, temperature, radical initiator or catalyst was stated, so none is assumed.

The one-oxygen-atom-plus-OOH outcome implies the O-O linkage of 1O2 is kept as the peroxo O-O bond of the hydroperoxide (no O-O scission); the ene reaction is judged plausible as a concerted step.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · C1–C2 1→2 · C2–C3 2→1 · Form C3–O5 · O5–O6 2→1 · Form O6–H7 · C1 implicit H 2→1 · O5–O6 a1Delta_g→∅

### Declared endpoint

- chain · `[C&H1](-[O&H0]-[O&H1])-[C&H1]=[C&H1]`

## Computation

no new calculation

## First answer

## Proposed pathway: concerted ene reaction with singlet oxygen

The verified elementary step is a **concerted 6-membered cyclic ene reaction** between the allylic C–H of a 1,4-polybutadiene repeat unit and singlet molecular oxygen (`a1Delta_g`). No radical or ionic intermediate is generated.

**Numbered atoms in the step** (from the material pool):

- C1 (allylic CH₂) — H7
- C2 (CH) = C3 (CH) — alkene of the repeat
- O5–O6 — the two oxygen atoms of ¹O₂, with O5 becoming the proximal (C-bound) oxygen

**Bond changes in the single elementary step**

| Change | Transformation |
|---|---|
| C1–C2 | single → double |
| C2=C3 | double → single |
| C3···O5 | new σ bond formed |
| O5=O6 | double → single (O–O retained) |
| O6···H7 | new O–H bond formed |
| C1–H7 | broken |

Electron bookkeeping: broken 1 σ + 2 π; formed 2 σ + 1 π. All atoms are neutral closed-shell singlets throughout; the O–O linkage of ¹O₂ is retained as the peroxo bond of the hydroperoxide.

**Product on the chain**

The repeat unit becomes `–CH(OOH)–CH=CH–CH₂–`, i.e. C3 bears the –O–O–H group, C2=C3 has shifted to C1=C2, and the chain continuations at s1 (C1) and s2 (C4) are preserved. This is the allylic hydroperoxide required by the question, and the endpoint check on the chain motif passed.

**Status and limits**

- All 1 elementary step was accepted; path `a8d07e26fad9` is confirmed with one matched chain check and no expansions, supplements, or withdrawals.
- The engine verified connectivity, atom/charge balance, closed-shell electron bookkeeping, the `a1Delta_g` oxygen term, and the declared endpoint. It does not establish a barrier or rate; no light, solvent, temperature, or initiator was assumed. The proposal is plausible on mechanistic/topological grounds as the standard singlet-oxygen ene reaction, not on a computed activation energy.
