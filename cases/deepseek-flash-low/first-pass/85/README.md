# 85 · Hydrogen donation from BHT to a PE peroxyl radical

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 84](../84/README.md)  ·  [86 →](../86/README.md)

**Answered** · declared target matched · 5 requests

## Original question

A polyethylene chain bears a secondary peroxyl radical, –CH2–CH(OO·)–CH2–, and 2,6-di-tert-butyl-4-methylphenol is present in unlimited supply, in the dark, in air. Propose a plausible elementary pathway by which the chain peroxyl radical is converted to a secondary hydroperoxide group, –CH2–CH(OOH)–CH2–, and 2,6-di-tert-butyl-4-methylphenol is converted to the corresponding phenoxyl radical.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible single elementary step is direct formal H-atom transfer (a three-centre radical relay) from the phenolic O–H of 2,6-di-tert-butyl-4-methylphenol to the terminal oxygen of the chain peroxyl radical:

$$
\ce{ROO^. + ArOH -> ROOH + ArO^.}
$$

The verified atom-level change is:

- The terminal peroxyl oxygen **O4** gains the phenolic hydrogen **H24**, forming **O4–H24**; O4 loses its unpaired electron.
- The phenolic oxygen **O15** loses **H24**, breaking **O15–H24**; O15 acquires the unpaired electron.
- The chain connectivity is retained: the local segment becomes\
  $`\ce{-CH2-CH(O-O-H)-CH2-}`$, i.e. the secondary hydroperoxide.
- The aryl framework remains otherwise unchanged, giving the corresponding 2,6-di-tert-butyl-4-methylphenoxyl radical.
- Charge and total unpaired-electron count are conserved. Triplet dioxygen is not consumed, and no photon is involved, consistent with dark conditions in air.

This is the expected chain-breaking antioxidant step: the weak phenolic O–H bond supplies a hydrogen atom to the peroxyl radical, and the resulting phenoxyl radical is resonance-stabilized. The engine confirmed the structural endpoint and traceback, but it did not establish a barrier; this proposal does not exclude other elementary H-transfer routes or subsequent phenoxyl-radical reactions.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*]CC([O][O])C[*].Cc1cc(C(C)(C)C)c(O)c(C(C)(C)C)c1.O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]([O:3][O:4])[CH2:5]*`

`[CH3:6][c:7]1[cH:8][c:9]([C:10]([CH3:11])([CH3:12])[CH3:13])[c:14]([O:15][H:24])[c:16]([C:17]([CH3:18])([CH3:19])[CH3:20])[cH:21]1`

`[O:22]=[O:23]` · X3Sigma_g-

### Modelling assumptions

The written polymer window uses two open continuations and represents a local –CH2–CH(OO·)–CH2– segment of an otherwise regular polyethylene chain.

The supplied phenol is available in excess, so one equivalent may be consumed in the elementary step while additional equivalents remain available.

Air is represented as triplet O2; no water or other reagent is introduced.

The peroxyl radical is represented as an alkyl–O–O· with the terminal oxygen carrying one unpaired electron.

Dark conditions exclude photoexcitation of oxygen or the phenol.

### Declared endpoint

- chain · `[C&H2]-[C&H1](-O-[O&H1])-[C&H2]`
- free · `Cc1cc(C(C)(C)C)c([O])c(C(C)(C)C)c1`
- cleaved · `[c:1]-[O:2]-[H:3]`

### Event ledger

1. **Radical 3-centre relay** · Form O4–H24 · Break O15–H24 · O4 unpaired e⁻ 1→0 · O15 unpaired e⁻ 0→1

</details>
