# 73 · Singlet oxygen oxidation of a thioether in PE

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 72](../72/README.md)  ·  [74 →](../74/README.md)

**Answered** · declared target matched · 13 requests

## Original question

Consider a polyethylene chain containing one thioether unit, –CH2–CH2–S–CH2–CH2–, in its backbone, reacting with singlet molecular oxygen (¹O₂). Singlet oxygen is in unlimited supply. Propose a plausible elementary pathway that oxidizes that sulfide to a sulfoxide.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Proposed pathway and what the engine verified

The exploration is confirmed (path `6ff865b7c028`, endpoint verified, chain match `atoms [2,3,4,6]`), built from four accepted elementary steps, no withdrawals and no rejected step checks. (One `commit_step` call bounced with `stale_check` purely because I mistyped the check id; the same pending check was then committed. No step was withdrawn.)

### The pathway

**Step 1 — closed‑shell 3‑centre relay (polar attack of ¹O₂ on S)**
S3 lone pair → forms S3–O6 and lowers O6–O7 from order 2 to 1; S3 becomes +1, terminal O7 becomes −1.
This is the classical nucleophilic attack of a thioether on electrophilic singlet oxygen, giving the **persulfoxide zwitterion** R₂S⁺–O–O⁻ (closed‑shell, singlet conserved; O₂ term consumed: `a1Delta_g → ∅`).

**Step 2 — O–O homolysis**
O6–O7 (order 1) breaks to O6• (neutral, 1 unpaired) and O7•⁻ (charge −1, 1 unpaired), yielding the radical ion pair R₂S⁺–O• / O•⁻. Basis: the persulfoxide O–O bond is peroxide‑like and weak, analogous to the documented thermal ROOH → RO• + HO• homolysis (R1). Uncertainty: the two centres end up on separate fragments, so this is charge separation that a polar, solvating medium would have to stabilize; no medium was specified.

**Step 3 — single‑electron transfer (charge annihilation)**
O7•⁻ → S3⁺: O7 charge −1 → 0, unpaired 1 → 0 (neutral closed‑shell O atom); S3 charge +1 → 0, unpaired 0 → 1 (neutral sulfuranyl radical). This is back‑electron transfer inside the geminate radical‑ion pair from step 2.

**Step 4 — radical recombination to the S=O π bond**
S3–O6 order 1 → 2; both unpaired electrons pair (1 → 0 each). S is already bonded to C2 and C4, so the **backbone sulfoxide** forms with both chain arms retained.

### Final atom states
- Pool after step 4 (n = 5): `mol_8` = chain fragments C1(H₂)–C2(H₂)–S3(=O6)–C4(H₂)–C5(H₂) with open sites s1 (on C1) and s2 (on C5); bonds C1–C2, C2–S3, S3–C4, C4–C5 order 1 and **S3=O6 order 2**; all charges 0, no unpaired electrons. Chain repeat unit `*CC*`, junction C–C.
- `mol_7` = one isolated neutral O atom (atom 7; charge 0, 0 unpaired in the engine's valence bookkeeping, i.e. a closed‑shell / ¹D‑like oxygen atom).
- Element balance across every step: C₄H₈O₂S in, C₄H₈OS + O out. No net charge; the only net oxygen retained is the sulfoxide O.

### Other checks and qualifications
- `confirm_path`: all four steps are linked to the product (`product_steps [1,2,3,4]`); no required cleavages and no photon steps were specified, so none were unlinked; the chain motif requirement `[C&H2]-S(-[C&H2])=O` matched.
- What the engine did **not** verify: barrier heights, the spin coupling of the radical pair in step 2 (the engine left "spin coupling on 6,7 unassigned"), the electronically excited character and fate of the free O atom, and the accessibility of any triplet surface (direct extrusion of O(³P) from a singlet persulfoxide would be spin‑forbidden and is not what is written here).
- Alternative not excluded: the commonly accepted bimolecular channel, persulfoxide + a second sulfide → two sulfoxides (O‑atom transfer), is not represented because the pool contains only one sulfide unit; excess ¹O₂ was available but unused. In real ¹O₂ sulfide oxidations this bimolecular route often dominates over the unimolecular O‑atom loss modelled here.
- The weakest energetic link is step 2 (homolysis to a charge‑separated radical pair in an unspecified medium); a polar solvent or ion pairing would lower it, whereas a nonpolar medium would disfavour it. No energies were computed, so no ranking against other channels is claimed.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*[CH2:1][CH2:2][S:3][CH2:4][CH2:5]*.O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][S:3][CH2:4][CH2:5]*`

`[O:6]=[O:7]` · a1Delta_g

### Modelling assumptions

The unspecified polyethylene continuations are represented by open sites \* and are ordinary CH2-CH2 polyethylene segments.

Singlet oxygen is the explicitly supplied a1Delta_g state and is available in unlimited excess; no photosensitizer, solvent or temperature is specified.

Only conversion of the backbone thioether sulfur to the corresponding neutral sulfoxide is required; other oxidation products are not assumed.

### Declared endpoint

- chain · `[C&H2]-S(-[C&H2])=O`

### Event ledger

1. **Closed-shell 3-centre relay** · Form S3–O6 · O6–O7 2→1 · S3 charge 0→1 · O7 charge 0→-1 · O6–O7 a1Delta_g→∅
2. **Homolysis ↔ recombination** · Break O6–O7 · O6 unpaired e⁻ 0→1 · O7 unpaired e⁻ 0→1
3. **Single-electron transfer** · S3 charge 1→0 · S3 unpaired e⁻ 0→1 · O7 charge -1→0 · O7 unpaired e⁻ 1→0
4. **Homolysis ↔ recombination** · S3–O6 1→2 · S3 unpaired e⁻ 1→0 · O6 unpaired e⁻ 1→0

</details>
