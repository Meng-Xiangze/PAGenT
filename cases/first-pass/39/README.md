# Case 39

[All questions](../README.md) · [Operation record](record.json)

**not_achievable** · unconfirmed · 9 requests

## Original question

Poly(vinyl acetate) (PVAc), repeating unit –CH2–CH(OCOCH3)–, is heated under nitrogen, with no O2, in the presence of a trace of acetic acid already formed. Propose a plausible elementary pathway that forms a C=C bond on the polymer backbone and releases a free acetic acid molecule, so that acetic acid is still present at the end.

## Starting pool

Submitted SMILES · `[*:1]CC([*:2])OC(C)=O.CC(=O)O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[O:3][C:4]([CH3:5])=[O:6]`

`[CH3:7][C:8](=[O:9])[O:10][H:11]`

### Modelling assumptions

The polymer is represented as one regular –CH2–CH(OCOCH3)– repeat period with two open backbone ports; the supplied trace acetic acid is represented by one separate acetic acid molecule.

Nitrogen is treated as an inert atmosphere and is not included as a reacting material; no O2 is supplied.

The newly formed backbone C=C motif is taken to be an internal –CH=CH– alkene of the vinyl-type backbone, with one hydrogen on each alkene carbon.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · C1–C2 1→2 · Break C2–O3 · Form O3–H11 · Break O10–H11 · Form O10–H18 · C1 implicit H 2→1

### Declared endpoint

- chain · `[#6;H1;D3]=[#6;H1;D3]`
- cleaved · `[CH1:1]-[O;X2:2]-[C](=O)C`
- free · `CC(=O)O`
- present · `CC(=O)O`

## Computation

no new calculation

## First answer

The mechanism itself was found and verified by the engine, but the locked endpoint cannot be confirmed because one recorded chain pattern is unrepairable.

What was verified (n = 2, one accepted elementary step, 2 chain expansions, 0 withdrawals, 3 rejected confirm_path calls):
- Step 1, primitive.cyclic_6center, 6-centre concerted: v1=1 (backbone CH2), v2=2 (backbone CH(OAc)), v3=3 (ester O), v4=11 (acid OH hydrogen of the trace acetic acid), v5=10 (acid OH oxygen), v6=H@1. Deltas accepted: C1–C2 1→2, C1–H 1→0, O10–H11 1→0, O10–H 1→1 (new), O3–H11 0→1, C2–O3 1→0. No charge, no unpaired electrons, closed shell throughout; element counts C10H16O6 before and after; molecules 2 → 3.
- Result in the pool: mol_3 is the polymer chain carrying an internal –CH=CH– unit (atoms 1,2, order 2; neighbours 16 and 24), mol_4 is the released acetic acid HO–C(=O)CH3 (atoms 3,11,4,5,6), mol_5 is the trace acetic acid regenerated with the transferred β-H (atoms 7,8,9,10,18) — so a free acetic acid is released and acetic acid is still present. confirm_path matched cleaved (broken bond 2–3), free CC(=O)O (1 → 2) and present CC(=O)O.

What blocks confirmation: the recorded chain requirement "[#6;H1;D3]=[#6;H1;D3]". A neutral alkene carbon bearing one hydrogen has exactly two heavy-atom neighbours (double bond plus one σ bond), so its degree is 2, not 3; a carbon with 1 H, degree 3 and a double bond would carry five valence electrons' worth of bonds and cannot exist. My recorded pattern therefore over-specifies the motif (my own recorded assumption states "one hydrogen on each alkene carbon"), and the only permitted refinement — adding an H count or a formal charge — cannot change a degree requirement. H→1 and charge changes leave it unsatisfiable, which the engine confirmed: missing ["chain [#6&H1&D3&H1]=[#6&H1&D3]"]. The correct pattern for the verified backbone alkene would be something like "[#6;H1;D2]=[#6;H1;D2]" (each alkene carbon: 1 H, degree 2), which describes exactly the atoms the engine built.

Undetermined/unchecked: no barrier or energetic ranking was computed for this Ei-type elimination (the medium is a bulk polymer with only a trace acid; the six-centre acetic-acid relay was chosen because a bare four-centre H/OAc transfer is tighter and the acid can both donate and accept a proton); the transfer of the β-H between the released acid and the carrier acid makes the two acid molecules indistinguishable, so whether the "trace" acid is literally the regenerated one cannot be distinguished structurally. Darkness was recorded (no photon dose) and no O2 was present, so no radical (ROO•/RO•) route was introduced.
