# 22 · Acid hydrolysis of MDI-based polyurethane

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 21](../21/README.md)  ·  [23 →](../23/README.md)

**Answered** · declared target matched · 11 requests

## Original question

Consider a polyurethane made from 4,4′-methylene diphenyl diisocyanate (MDI) and 1,4-butanediol undergoing hydrolysis in acidic aqueous solution. Propose a plausible sequence of elementary reactions that cleaves a urethane linkage.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible acid-catalyzed hydrolysis sequence was verified for the right-hand urethane linkage of the repeat unit, N13–C14(=O15)–O16–C17. The other urethane linkage, C1(=O2)–N3, was left intact.

### Accepted elementary sequence (4 steps)

1. **Carbonyl protonation.** Hydronium O27–H32 protonates the urethane carbonyl oxygen O15.\
   Changes: O15–H32 forms; O27–H32 breaks; O15 0 → +1; O27 +1 → 0.

2. **Nucleophilic water attack.** Water oxygen O26 attacks C14.\
   Changes: C14–O15 2 → 1; C14–O26 forms; O15 +1 → 0; O26 0 → +1. This gives the tetrahedral adduct.

3. **Proton-relayed collapse and C–N cleavage.** A six-center relay uses water O27 as carrier:\
   - C14–N13 breaks,\
   - C14–O15 becomes a double bond,\
   - H32 moves from O15 to O27, and\
   - H33 moves from O27 to N13.\
   Thus N13 becomes an amine (bonded to C12, H29, H33), and the original carbamate N13–C14 bond is cleaved. The other fragment is the protonated carbonic acid monoester O26H₂⁺–C14(=O15)–O16–chain.

4. **Deprotonation/regeneration of acid.** Water O27 removes H30 from O26, giving neutral HO–C14(=O15)–O16–chain and regenerating hydronium O27H₃⁺. The C14–N13 bond remains cleaved.

Net for the selected linkage:

$$
\mathrm{R{-}NH{-}C(=O){-}O{-}R' + H_2O \rightarrow R{-}NH_2 + HO{-}C(=O){-}O{-}R'}
$$

### Verification and limits

- **Operations:** 4 accepted steps, 0 expansions, 0 supplements, 0 withdrawals, 0 rejected step checks.
- **Endpoint:** confirmed; the declared cleavage of `[NH:1][C:2](=O)O` matched broken bond **N13–C14 at step 3**.
- **Chain result:** the polymer repeat is split into an amine-terminated MDI/aryl fragment and a carbonic-acid-monoester-terminated butanediol fragment; the acid catalyst is regenerated.
- **Not executed/checked:** subsequent decarboxylation of HO–C(=O)–O–chain to CO₂ plus an alcohol was not included, because the locked endpoint required cleavage of the urethane linkage only. No barrier calculation or exclusion of alternative mechanisms was performed; the engine checked atom/charge bookkeeping and the declared structural cleavage.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]C(=O)Nc1ccc(Cc2ccc(NC(=O)OCCCCO[*:2])cc2)cc1.O.[OH3+]`

Mapped structures in the initial material pool

`*[C:1](=[O:2])[N:3]([c:4]1[cH:5][cH:6][c:7]([CH2:8][c:9]2[cH:10][cH:11][c:12]([N:13]([C:14](=[O:15])[O:16][CH2:17][CH2:18][CH2:19][CH2:20][O:21]*)[H:29])[cH:22][cH:23]2)[cH:24][cH:25]1)[H:28]`

`[O:26]([H:30])[H:31]`

`[O+:27]([H:32])([H:33])[H:34]`

### Modelling assumptions

The polymer is a linear alternating MDI/1,4-butanediol polyurethane; one complete repeat contains one MDI residue and one butanediol residue, hence two urethane groups.

Acidic aqueous solution is represented by bulk water plus one hydronium ion as the acid/proton source.

The required urethane cleavage is interpreted as hydrolytic cleavage of the carbamate C–N bond, followed by decarboxylation of the carbamic acid; no named final products are locked.

### Declared endpoint

- cleaved · `[NH:1][C:2](=O)O`

### Event ledger

1. **Closed-shell 3-centre relay** · Form O15–H32 · Break O27–H32 · O15 charge 0→1 · O27 charge 1→0
2. **Closed-shell 3-centre relay** · C14–O15 2→1 · Form C14–O26 · O15 charge 1→0 · O26 charge 0→1
3. **6-centre cyclic concerted** · Break N13–C14 · Form N13–H33 · C14–O15 1→2 · Break O15–H32 · Form O27–H32 · Break O27–H33
4. **Closed-shell 3-centre relay** · Break O26–H30 · Form O27–H30 · O26 charge 1→0 · O27 charge 0→1

</details>
