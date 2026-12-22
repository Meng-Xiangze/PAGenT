# 25 · Formaldehyde release from a POM hemiacetal end

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 24](../24/README.md)  ·  [26 →](../26/README.md)

**Answered** · declared target matched · 10 requests

## Original question

A polyoxymethylene chain ends in a hemiacetal –CH2OH group and is in contact with a trace of acid and water. Propose a plausible elementary pathway by which this chain end releases formaldehyde.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Proposed pathway (verified in the pool)

**Starting pool** (mapped): `[*:1]CH₂¹–O²–CH₂³–O⁴H⁷` (hemiacetal-terminated POM chain), one water `O⁵H₂`, and `H₃O⁺` (`O⁶`, H10/11/12) as the generic trace acid.

**Step 1 – protonate the ether oxygen of the hemiacetal (3-centre proton relay).**
Hydrogen H10 is transferred from H₃O⁺ (O6) to the chain oxygen O2: O6–H10 1→0, O2–H10 0→1; O6 +1→0, O2 0→+1. The chain now carries a protonated ether oxygen, `chain–CH₂–O(H)⁺–CH₂OH`, i.e. the chain oxygen has become a good `ROH` leaving group; the acid is now expelled as H₂O.

**Step 2 – C–O cleavage with C=O formation (the formaldehyde-releasing step).**
A lone pair on the hemiacetal OH oxygen O4 closes to form a π bond to C3 while the C3–O2 σ bond breaks: C3–O4 1→2, C3–O2 1→0; O4 0→+1, O2 +1→0. Products: the shortened chain `chain–CH₂–O²H¹⁰` (open site s1 retained — the chain keeps its continuation, one CH₂O unit shorter and again ending in a `–O–CH₂–OH` hemiacetal end) plus protonated formaldehyde `[CH₂=OH]⁺` (C3, O4, H7). This is the verified cleavage: the endpoint's `[CH₂:1]([OH])–[O:2]` bond (pool atoms 2–3) is gone after this step, and the formaldehyde carbon leaves as its own fragment.

**Step 3 – deprotonate the protonated formaldehyde (proton relay to water).**
H7 moves from O4 to the water O6: O4–H7 1→0, O6–H7 0→1; O4 +1→0, O6 0→+1. Products: neutral formaldehyde `CH₂=O` (atoms 3–4) and regenerated H₃O⁺. The separate water O5·2 is untouched.

**Net change:** `…–O–CH₂–O–CH₂OH → …–O–CH₂–OH + CH₂O`, with the acid catalyst restored (water enters only as proton acceptor). Path confirmed: 3 accepted steps, 0 expansions, 0 supplies, 0 withdrawals; one check was rejected for *ambiguous direction* only and was resubmitted with `direction: forward` (not a chemical rejection). Both endpoint requirements matched (cleaved at step 2 on bond 2–3; `C=O` present 0→1 at step 3).

## Caveats
- The engine checks bonds, electron and charge bookkeeping and endpoint topology; it does not establish barriers or exclude alternatives.
- I chose protonation of the ether oxygen because it directly makes ROH the leaving group. Protonation of the OH oxygen instead would give an oxocarbenium species that water re-attacks to regenerate the hemiacetal; whether a discrete oxocarbenium is populated in this medium is unverified.
- Because the shortened chain end is again a hemiacetal, repeated cycles of the same sequence would unzip the chain stepwise; only this single event was traced here.
- The acid is modelled as generic H₃O⁺, and no bulk aqueous medium, concentration or kinetics was specified.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]COCO.O.[OH3+]`

Mapped structures in the initial material pool

`*[CH2:1][O:2][CH2:3][O:4][H:7]`

`[O:5]([H:8])[H:9]`

`[O+:6]([H:10])([H:11])[H:12]`

### Modelling assumptions

The polymer is taken as a regular linear polyoxymethylene chain with an unspecified-length continuation at the marked open site.

The hemiacetal chain end is represented as ...-O-CH2-OH.

The unspecified trace acid is represented generically as hydronium ion, and trace water is represented by one explicit water molecule; no bulk aqueous medium is assumed.

No specific acid identity, concentration, water activity, or stereochemistry is specified.

### Declared endpoint

- cleaved · `[CH2:1]([OH])-[O:2]`
- free · `C=O`

### Event ledger

1. **Closed-shell 3-centre relay** · Form O2–H10 · Break O6–H10 · O2 charge 0→1 · O6 charge 1→0
2. **Closed-shell 3-centre relay** · Break O2–C3 · C3–O4 1→2 · O2 charge 1→0 · O4 charge 0→1
3. **Closed-shell 3-centre relay** · Break O4–H7 · Form O6–H7 · O4 charge 1→0 · O6 charge 0→1

</details>
