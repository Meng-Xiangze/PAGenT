# 43 · Polybutadiene scission with acetic acid

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 42](../42/README.md)  ·  [44 →](../44/README.md)

**Answered** · declared target matched · 10 requests

## Original question

1,4-Polybutadiene, repeating unit –CH2–CH=CH–CH2–, is in contact with a trace of acetic acid, in the dark, under anaerobic conditions. Propose a plausible elementary pathway in which acetic acid catalyzes chain scission of the polybutadiene backbone.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible, engine-verified catalytic pathway is **acid-promoted allylic β-scission** of the CH₂–CH₂ inter-unit junction. The numbered exploration confirmed the required backbone cleavage and regeneration of acetic acid.

### Elementary pathway

Using the expanded chain numbering, the cleaved junction is C1–C13, both CH₂ atoms of the inter-unit bond.

1. **Protonation of the backbone alkene**\
   Acetic acid transfers H9 from O8 to C3. The C2=C3 π bond becomes the C2–C3 single bond, placing positive charge at C2 and leaving acetate at O8:
   $$
   \mathrm{ROOH + C2{=}C3 \longrightarrow ROO^- + C2^+-C3H}
   $$
   This is a rare, unfavorable pre-equilibrium for a weak acid such as acetic acid; it is best regarded as a contact ion pair rather than freely dissociated ions.

2. **β-Scission of the C1–C13 junction — the chain-scission step**\
   The C1–C13 σ pair forms the C1=C2 π bond, cleaving C1–C13 and shifting positive charge to the allylic C13:
   $$
   \mathrm{C2^+-C1-C13 \longrightarrow C2{=}C1 + C13^+}
   $$
   This is the verified broken bond, [1,13].

3. **Allylic deprotonation and catalyst regeneration**\
   Acetate abstracts H14 from C12. The electron pair forms C11=C12 while the existing C10=C11 π bond shifts to C10=C13, neutralizing the allylic carbocation and regenerating acetic acid. The cleaved end becomes a conjugated diene:
   $$
   \mathrm{C13^+-C10{=}C11-C12H \longrightarrow C13{=}C10-C11{=}C12 + AcOH}
   $$

### Engine result

The confirmed path contains **3 committed elementary steps**, **1 chain expansion**, **0 added supplies**, **0 withdrawals**, and **0 rejected step checks**. It verified:

- cleavage of a CH₂–CH₂ bond, specifically C1–C13;
- retention/regeneration of one molecule of acetic acid, CC(=O)O;
- closed-shell, radical-free bookkeeping throughout;
- no photons, oxygen, or external oxidant.

### Qualifications

No barriers were calculated. The rate-limiting issue is likely the very small equilibrium concentration of the protonated alkene/carboxylate contact pair in weakly acidic, nonpolar polymer material; local ion-pair stabilization could matter. The engine verified connectivity and electron bookkeeping, not kinetic accessibility. This is therefore a mechanistically plausible route, not proof that it dominates over untested alternatives.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CC=CC[*:2].CC(=O)O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]=[CH:3][CH2:4]*`

`[CH3:5][C:6](=[O:7])[O:8][H:9]`

### Modelling assumptions

The 1,4-polybutadiene is a regular linear chain with unspecified cis/trans alkene geometry; the catalytic cleavage pathway does not require a particular geometry.

The polymer phase contains no oxygen, water, radical initiator, or light; acetic acid is the only added acid and is regenerated.

Trace acetic acid may form a rare contact ion pair with a backbone alkene; no stronger acid is assumed.

### Declared endpoint

- cleaved · `[CH2:1]-[CH2:2]`
- present · `CC(=O)O`

### Event ledger

1. **Closed-shell 3-centre relay** · C2–C3 2→1 · Form C3–H9 · Break O8–H9 · C2 charge 0→1 · O8 charge 0→-1
2. **Closed-shell 3-centre relay** · C1–C2 1→2 · Break C1–C13 · C2 charge 1→0 · C13 charge 0→1
3. **Closed-shell 3-centre relay** · Form O8–H14 · C10–C11 2→1 · C10–C13 1→2 · C11–C12 1→2 · O8 charge -1→0 · C12 implicit H 2→1 · C13 charge 1→0

</details>
