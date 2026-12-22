# 83 · Superoxide protonation by PLA

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 82](../82/README.md)  ·  [84 →](../84/README.md)

**Answered** · declared target matched · 7 requests

## Original question

Consider a polylactic acid (PLA) chain with a carboxylic acid chain end (–COOH), in contact with superoxide anion (O₂•⁻). Superoxide anion is in unlimited supply. Propose a plausible elementary pathway that forms the hydroperoxyl radical (HOO•). The hydroperoxyl radical must be present at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## What was built and verified

The starting pool was one PLA chain window — `[*:1]O[CH](CH3)C(=O)[OH:7]` — plus separately written superoxide `[O-:8][O:9]`. The pool expanded the carboxylic acid O–H into an explicit hydrogen, **H10** on O7, and numbered the heavy atoms: C5 is the carbonyl carbon, O6 carbonyl oxygen, O7 the hydroxyl/carboxyl oxygen; O8 is the anionic oxygen (charge −1) and O9 the radical oxygen (one unpaired electron) of superoxide.

**One elementary step** was checked and committed (`check_steps` → `commit_step`, accepted step 1). Rule: `primitive.polar_3center_relay`, direction forward, roles a = O8 (proton-pair acceptor), b = H10 (the transferred proton), c = O7 (donor oxygen).

Verified atom-level edits (open-chain 3-centre TS; no ring formed or opened):

| edit | before | after |
|---|---|---|
| O7–H10 bond order | 1 | 0 (broken) |
| O8–H10 bond order | 0 | 1 (formed) |
| formal charge O7 | 0 | −1 |
| formal charge O8 | −1 | 0 |
| unpaired electrons | 1 total (on O9) | 1 total (still on O9) |

So the net process is a **Brønsted proton transfer**, not a redox step: superoxide uses a lone pair on O8 to take the proton; the electron stays on the distal oxygen O9. Products (after the step):

- **PLA chain with a carboxylate terminus**: `[*:1]OCH(CH3)C(=O)[O-:7]` — chain intact, open site s1 unchanged, O7 now anionic.
- **Hydroperoxyl radical**: H10–O8–O9 with one unpaired electron on O9, i.e. `[O]O` (HOO•), net neutral.

`confirm_path` on the same path returned **confirmed = true**: the endpoint requirement "forms the hydroperoxyl radical (HOO•)" matched species `[O]O` built from atoms 8 and 9 (before 0, after 1), and that product is fed by the committed step 1. Operation counts: **steps 1, expansions 0, supplements 0, withdrawals 0, rejected step checks 0**; no unlinked cleavages, no unlinked photon steps, no across-unit edits. No call was rejected or withdrawn in this exploration, so nothing in the record is a discarded proposal.

## Why this step is plausible

- Superoxide's conjugate acid, HOO•, has pKa ≈ 4.8, while a neutral carboxylic acid such as the PLA terminus (lactic acid, pKa ≈ 3.9) is the stronger acid. Proton transfer from –COOH to O2•− to give carboxylate + HOO• is therefore mildly exergonic (K of order 10 in bulk water with these approximate literature pKa values); in a low-polarity polymer environment the process would likely be an encounter/tight-ion-pair transfer, and the medium is what would set the actual driving force. Numbers here are literature pKa estimates, not a calculation I ran.
- It is a single concerted proton shuttle at an uncharged/charged oxygen pair — the shortest correct elementary description; no O–O bond is touched and no H-atom or electron transfer from the carbon chain is needed.
- Superoxide is in excess by the stated conditions, so additional O2•− can keep deprotonating other chain ends; the HOO• formed persists as a radical (it is not consumed further in this step).

## What remains unchecked

- **No barrier was computed.** The engine verified bonds, electron and charge bookkeeping, TS topology (open-chain 3-centre) and the declared endpoint only; feasibility/kinetics were not numerically tested, and no local DFT was requested here.
- **Medium and ion pairing** (whether the carboxylate stays a contact ion pair with the chain end, or whether the released HOO•/carboxylate pair separates) were not modelled; the pKa-based driving force is an estimate for water and would need to be re-judged in a polymer matrix.
- **A multi-water relay** (analogous to the glycerol/water relays in the comparison data, e.g. H1) could provide an alternative lower-barrier route in a hydrated medium; that alternative was not tested, and its absence from this path is not evidence that it is disfavoured — the engine did not exclude any untried route.
- The initial tactic/length of the PLA chain and the open site s1 are unspecified and were not altered.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1][O:2][CH:3]([CH3:4])[C:5](=[O:6])[OH:7].[O-:8][O:9]`

Mapped structures in the initial material pool

`*[O:2][CH:3]([CH3:4])[C:5](=[O:6])[O:7][H:10]`

`[O-:8][O:9]`

### Modelling assumptions

The drawn PLA window contains one terminal lactic-acid repeat and an open continuation at the ether oxygen; tacticity and chain length are unspecified.

Superoxide anion is supplied in excess and is represented as the doublet O2•−.

The pathway is interpreted as proton transfer from the terminal carboxylic acid to superoxide, giving the PLA carboxylate and HOO•.

No solvent, illumination, or separate neutral O2 supply is imposed beyond the stated superoxide.

### Declared endpoint

- free · `[O][OH]`

### Event ledger

1. **Closed-shell 3-centre relay** · Break O7–H10 · Form O8–H10 · O7 charge 0→-1 · O8 charge -1→0

</details>
