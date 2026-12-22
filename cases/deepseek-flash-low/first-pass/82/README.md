# 82 · Photoinduced superoxide formation by a PE ketone

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 81](../81/README.md)  ·  [83 →](../83/README.md)

**Answered** · declared target matched · 7 requests

## Original question

A polyethylene chain containing one isolated in-chain ketone group, –CH2–C(=O)–CH2–, is irradiated with UV light in air. Oxygen is in unlimited supply. Propose a plausible elementary pathway that forms superoxide anion (O₂•⁻). The superoxide anion must be present at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Proposed pathway

**Path ID `00eb44d38126` — confirmed; superoxide endpoint verified.**

A minimal local model of the in-chain ketone was used: open polyethylene chain atoms C1–C2–C3(=O4)–C5–C6, plus triplet O₂ (O7–O8, unlimited supply). The verified steps are:

1. **Photoexcitation of the ketone — `n→π*`**\
   One UV photon excites the C3=O4 carbonyl chromophore. The engine records `photo.absorb` at sites 3 and 4 (`n_pi`); σ connectivity is unchanged, and the excited carbonyl is prepared as the reactive state.\
   *Operation 1, accepted.*

2. **Single-electron transfer from excited ketone to O₂**\
   Using the excited carbonyl site, one electron transfers from O4 to O7 of triplet O₂. The verified atom changes are:
   - O4: formal charge 0 → +1; unpaired electron 1 → 0.
   - O7: formal charge 0 → −1.
   - O8: unpaired electron 0 → 1.
   - The O7–O8 unit ends with **one O–O single bond**, O7⁻ closed-shell and O8• radical: `[O−][O•]`, one resonance form of superoxide, **O₂•⁻**.
   - C3 remains a radical centre, so the polyethylene-derived fragment is the charge-balancing radical cation.

   *Operation 2, accepted.*

Final pool contains two molecules: the modified polyethylene window (net charge +1, C3 radical, O4⁺) and **O7(−1)–O8(radical)** (net charge −1, one unpaired electron). `confirm_path` matched the required free species **`[O][O-]`** and returned `confirmed: true`. There were **2 accepted steps, 0 expansions, 0 supplements, 0 withdrawals, 0 rejected step checks**.

## Caveats

- The ketone/oxygen pair becomes a **charge-separated contact/cage ion pair**; in nonpolar polyethylene, free O₂•⁻ is not expected to persist indefinitely without stabilization. The engine verifies connectivity and charge/electron bookkeeping, not ion-pair dissociation or lifetime.
- Spin coupling between the two doublet fragments was left unassigned; a triplet-coupled pair is spin-consistent with singlet excited ketone plus triplet O₂, but the engine does not verify spin dynamics.
- `confirm_path` records one photon and verifies the structural path; it explicitly does **not** verify absolute photon-energy sufficiency or the physical electronic evolution. Excitation is treated as a local ketone `n→π*` event; no barrier or excited-state lifetime is established.
- Alternative routes such as Norrish cleavage followed by peroxyl chemistry were not tested and are not excluded by this result.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*]CCC(=O)CC[*].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][C:3](=[O:4])[CH2:5][CH2:6]*`

`[O:7]=[O:8]` · X3Sigma_g-

### Modelling assumptions

The drawn window is the smallest convenient local model of a polyethylene chain containing one isolated –CH2–C(=O)–CH2– ketone; both ends remain open polymer continuations.

Air is modeled as unlimited triplet dioxygen, written O=O; no bulk solvent or pH condition is supplied.

UV illumination is taken to excite the ketone chromophore; the surrounding polyethylene is otherwise chemically ordinary saturated hydrocarbon.

### Declared endpoint

- free · `[O-][O]`

### Event ledger

1. **hν · Absorption · n→π*** · ground → S* · 3, 4
2. **Single-electron transfer** · Excitation from step 1 · O7–O8 2→1 · O4 charge 0→1 · O4 unpaired e⁻ 1→0 · O7 charge 0→-1 · O8 unpaired e⁻ 0→1 · O7–O8 triplet→∅

</details>
