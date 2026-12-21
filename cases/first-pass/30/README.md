# Case 30

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 8 requests

## Original question

Consider bisphenol-A polycarbonate undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that cleaves a carbonate linkage and gives a polymer fragment bearing a phenoxide terminus.

## Starting pool

Submitted SMILES · `[*:1]Oc1ccc(cc1)C(C)(C)c1ccc(OC(=O)[*:2])cc1.[OH-].O`

Mapped structures in the initial material pool

`*[O:1][c:2]1[cH:3][cH:4][c:5]([C:8]([CH3:9])([CH3:10])[c:11]2[cH:12][cH:13][c:14]([O:15][C:16](*)=[O:17])[cH:18][cH:19]2)[cH:6][cH:7]1`

`[O-:20][H:22]`

`[O:21]([H:23])[H:24]`

### Modelling assumptions

The polymer is represented by one bisphenol-A polycarbonate repeat with two open continuation ports.

The alkaline aqueous medium is modeled with explicit hydroxide and water; no other reagents are specified.

A phenoxide terminus means a deprotonated phenolic oxygen at the cleaved chain end.

Carbonate cleavage is taken as acyl-O(aryl) scission by hydroxide, which can leave a phenoxide-terminated polymer fragment.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · C16–O17 2→1 · Form C16–O20 · O17 charge 0→-1 · O20 charge -1→0

2. **Closed-shell 3-centre relay** · Break O15–C16 · C16–O17 1→2 · O15 charge 0→-1 · O17 charge -1→0

### Declared endpoint

- cleaved · `[C:1](=O)(O)[O:2]c`
- chain · `[O&-]-c`

## Computation

no new calculation

## First answer

## Confirmed pathway — alkaline hydrolysis of a bisphenol-A polycarbonate carbonate linkage

The exploration was set up with one BPA-polycarbonate repeat written as `[*:1]Oc1ccc(cc1)C(C)(C)c1ccc(OC(=O)[*:2])cc1`, explicit hydroxide and one water, medium = water, and the requirement recorded as *cleave the carbonate linkage* and *leave a polymer fragment with a phenoxide terminus*. The carbonate carbon (C16) sat on an open port, so I first expanded the chain at s2 to obtain the real neighbouring arylate oxygen (O41) of the next unit; the complete linkage was then Ar(C14)–**O15–C16(=O17)–O41**–Ar(C40).

### Step 1 — nucleophilic addition of hydroxide to the carbonate carbon (committed)
`primitive.polar_3center_relay`, roles a = O20 (hydroxide), b = C16, c = O17.
- O20–C16 formed (0 → 1); C16=O17 lowered (2 → 1); charge O20 −1 → 0, O17 0 → −1.
- Product: the tetrahedral anionic intermediate Ar–O15–C16(O20H)(O17⁻)–O41–Ar. Lewis electrons 0 → 0 unpaired; |charge| sum stays 1; two molecules → one.

### Step 2 — collapse with acyl–O(aryl) scission (committed)
`primitive.polar_3center_relay`, roles a = O17 (alkoxide lone pair), b = C16, c = O15.
- O17 lone pair reforms C16=O17 (1 → 2); **O15–C16 broken (1 → 0)**; charge O17 −1 → 0, O15 0 → −1.
- Fragments: **mol_5** = the polymer fragment Ar(ring 2–7)–O15⁻, i.e. a genuine phenoxide terminus (O15⁻ attached to aromatic C14), still carrying its open port s1 at O1; **mol_6** = HO–C16(=O17)–O41–Ar–…, an aryl hydrogen carbonate with the next repeat and its open port at C33.

### Verification (confirm_path, path_id 884c8bf5e795)
- cleaved `[C:1](=O)(O)[O:2]c` → matched, broken bond **[15, 16]**, produced by step 2.
- chain `[O&-]-c` → matched, atoms **[14, 15]**.
- Operations: 2 steps, 1 chain expansion, 0 supplements, 0 withdrawals, 0 rejected step checks; both steps are linked to the products (product_steps [1, 2]); no unlinked cleavages.

### Unresolved points
- **Proton transfer was deliberately not coupled to the collapse.** In bulk water the departing aryloxide (conjugate acid pKa ≈ 10) is a good leaving group, so I treated formation of the ion pair and any subsequent proton shuttle as separate ionic events rather than a 4-centre relay. This is not engine-verified: the engine checks bonds, electron bookkeeping and the declared targets, not barriers. Had the leaving group been an alkoxide (a worse leaving group) I would have tested a water-assisted relay (cf. H1).
- **Fate of mol_6 is not verified here.** In real alkaline solution the aryl hydrogen carbonate would lose its O20–H proton and decarboxylate to CO₂ (trapped as bicarbonate/carbonate) plus a second aryloxide – an untested continuation, not part of the confirmed path. The water mol_3 is still present and unused.
- Acyl–O(aryl) cleavage was chosen over attack at, or cleavage of, the other arylate side (O41) only to keep the tracked ring in the phenoxide product; the two arylate oxygens are chemically equivalent in this model.
- No energetics were computed (no DFT); the sequence rests on the standard base-promoted acyl substitution mechanism, not on calculated barriers.
