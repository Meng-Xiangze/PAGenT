# 93 · Polyethylene crosslinking and hydrogen evolution

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 92](../92/README.md)  ·  [94 →](../94/README.md)

**Answered** · declared target matched · 20 requests

## Original question

Polyethylene is exposed to gamma irradiation under nitrogen in the absence of oxygen. Propose a plausible reaction pathway accounting for both hydrogen gas evolution and a covalent crosslink between two different polymer chains.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible gamma-radiolysis route in oxygen-free polyethylene is:

1. **Radiolytic C–H ionization on chain 1**\
   Gamma energy ejects an electron from a C–H bond. In the tracked model, C1 loses its H7 partner:
   $$
   \ce{-chain-CH2- ->[-e^-] -chain-CH^+ - + H^.}
   $$
   The emitted electron is then captured by the C1 carbocation, giving a **chain-1 carbon-centered macroradical** and leaving both chain and electron account neutral.
   - C1 gained one unpaired electron and returned to charge 0.
   - H7 carries one unpaired electron.

2. **The same ionization/electron-capture sequence on chain 2**\
   A C–H bond at C5 is ionized, producing H8• and a chain-2 carbocation; capture of that emitted electron gives a **chain-2 macroradical** at C5.

3. **Hydrogen gas formation**\
   The two independent hydrogen atoms combine:
   $$
   \ce{H^. + H^. -> H2}
   $$
   In the pool this forms the H7–H8 bond, giving free [H][H]. This is the verified source of hydrogen gas evolution.

4. **Interchain crosslinking**\
   The two macroradicals on separate chains recombine:
   $$
   \ce{chain1-C^. + ^.C-chain2 -> chain1-C-C-chain2}
   $$
   This forms the new C1–C5 covalent bond. Both carbon atoms retain one hydrogen, and each remains embedded in its original polymer chain, giving a genuine interchain crosslink rather than a chain-end connection.

**Verified atom changes:** C1–H7 and C5–H8 are cleaved; H7–H8 is formed as H2; and C1–C5 is formed between the two chains. The confirmed crosslinked motif includes atoms C1, C2, C3, C5, C6 and C9. All radiation-emitted electrons were consumed, leaving zero remaining electrons.

**Scope:** This is a bond/electron-bookkeeping and structural verification, not a calculated barrier, dose-yield model or product distribution. The pool models two finite polyethylene segments with open continuations; nitrogen is inert and no oxygen chemistry is included. The model also assumes local electron capture neutralizes the transient carbocations; geminate recombination versus charge separation would require additional kinetic or medium-specific information. One pending crosslink proposal was **withdrawn only to expand the second chain at the attachment carbon** before rechecking; no step-checks were rejected.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1][CH2:1][CH2:2][*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2]*`

### Modelling assumptions

Polyethylene is modeled as the regular linear repeat [-CH2-CH2-] with open chain continuations; molecular weight and chain-length distribution are unspecified.

Gamma irradiation under nitrogen is interpreted as homolytic C-H scission generating carbon-centered macroradicals and H atoms; nitrogen is treated as inert and no oxygen is present.

Hydrogen gas evolution is interpreted as combination of two H atoms to H2, and interchain crosslinking as combination of macroradicals from two different polymer chains.

No dose, yield, kinetics, or radiation-chemical product distribution is specified.

### Declared endpoint

- cleaved · `[C:1]-[#1:2]`
- cleaved · `[C:1]-[#1:2]`
- free · `[H][H]`
- chain · `[C&H1:1](-[C&H1:2](-[C:5])-[C:6])(-[C:3])-[C:4]`

### Event ledger

1. **Ionization · e⁻ out** · C1 implicit H 2→1 · C1 charge 0→1 · H7 unpaired e⁻ 0→1
2. **Electron capture · e⁻ in** · Electron from step 1 · C1 charge 1→0 · C1 unpaired e⁻ 0→1
3. **Ionization · e⁻ out** · C5 implicit H 2→1 · C5 charge 0→1 · H8 unpaired e⁻ 0→1
4. **Electron capture · e⁻ in** · Electron from step 3 · C5 charge 1→0 · C5 unpaired e⁻ 0→1
5. **Homolysis ↔ recombination** · Form H7–H8 · H7 unpaired e⁻ 1→0 · H8 unpaired e⁻ 1→0
6. **Homolysis ↔ recombination** · Form C1–C5 · C1 unpaired e⁻ 1→0 · C5 unpaired e⁻ 1→0

</details>
