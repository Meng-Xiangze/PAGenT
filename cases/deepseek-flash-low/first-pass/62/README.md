# 62 · UV-induced HCl elimination from PVC

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 61](../61/README.md)  ·  [63 →](../63/README.md)

**Answered** · declared target matched · 7 requests

## Original question

Poly(vinyl chloride) (PVC), repeating unit –CH2–CHCl–, is irradiated with UV light under nitrogen, with no O2. Propose a plausible elementary pathway that releases hydrogen chloride (HCl) and leaves a C=C bond on the PVC backbone.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Proposed pathway (verified in the model)

**Step 1 — absorption (1 photon).** `photo.absorb`, `transition = sigma_sigma`, on the C–Cl bond (atoms C2–Cl3) of the repeat unit –CH₂–CHCl–. In this engine's bookkeeping a σ excitation retains the σ connectivity and the closed-shell singlet; it records an active excitation localized on C2/Cl3. Absorbed photons recorded: 1.

**Step 2 — concerted four-centre elimination carrying the excitation.** Rule `primitive.cyclic_4center`, roles in ring order v1 = H on the CH₂ carbon (C1), v2 = Cl3, v3 = C2 (the CHCl carbon), v4 = C1. Verified atom changes:

| Bond | Change |
|---|---|
| C1–C2 | 1 → 2 (backbone C=C formed) |
| C1–H(v1) | 1 → 0 (β-H removed from CH₂) |
| C2–Cl3 | 1 → 0 (C–Cl cleaved) |
| Cl3–H(v1) | 0 → 1 (HCl formed) |

Bookkeeping reported by the engine: 2 σ broken, 1 σ + 1 π formed; unpaired electrons 0 → 0; net charge 0 → 0; 1 molecule → 2 molecules. Products: a –CH=CH– backbone unit (C1, C2, both H₁, double bond, chain open sites s1/s2 retained, i.e. the chain is not cut) plus a free HCl molecule (Cl3–H4). The active excitation from step 1 was attached to sites 2,3, both of which take part in this step, and the photon state is consumed (photo.after = null).

**Endpoint check (confirmed).** Cleaved: the C(H)–Cl adjacency of the –CH(Cl)– carbon is gone (the engine maps this to the broken C–Cl bond). Chain: `[C&H1]=[C&H1]` matched on atoms 1–2. Free: HCl matched (0 → 1 copy). No unlinked cleavages or photons. Operations: 2 accepted steps, 0 expansions, 0 supplies, 0 withdrawals, 0 rejected checks.

## What is and is not established

- The engine verified connectivity, electron/charge bookkeeping, the link from the photon step into the product, and the target motifs. It did **not** verify the spectroscopy or the excited-state energy surface (`absorption_verified: false`, `electronic_evolution_verified: false`). Whether the particular UV photon energy really populates the C–Cl σ→σ* state is a chemical assumption, not a checked result.
- No barrier was computed (no DFT job was run). The only geometry datum is a sampled-conformer C1···Cl3 distance of ~2.7 Å, which shows the four ring atoms can approach, not that the barrier is low. Analogy to known photodehydrochlorination cannot by itself establish a barrier.
- A stepwise alternative — C–Cl homolysis to a carbon radical + Cl•, H abstraction from the CH₂ by Cl•, then radical recombination to C=C — is the common textbook picture for this system and is **not** excluded by this exercise; it was simply not tested hereand would require its own spin/radical bookkeeping.
- Assumptions carried: regular head-to-tail –CH₂–CHCl– chain, unspecified stereochemistry, one repeat unit is representative, inert N₂ (no O₂), gas medium; each repeat unit can react independently this way, so the result applies locally to the backbone.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CC(Cl)[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[Cl:3]`

### Modelling assumptions

The PVC is treated as a regular linear head-to-tail –CH2–CHCl– chain with unspecified stereochemistry; one repeat period is sufficient.

UV light and nitrogen are energy/inert-atmosphere conditions; no O2 or other reactant is supplied.

The requested HCl is recorded as a free product, and the polymer C=C is recorded as a local required backbone motif.

### Declared endpoint

- cleaved · `[C&H1:1](-[Cl:2])-[C:3]-[#1:4]`
- chain · `[C&H1]=[C&H1]`
- free · `[H]Cl`

### Event ledger

1. **hν · Absorption · σ→σ*** · ground → S* · 2, 3
2. **4-centre cyclic concerted** · Excitation from step 1 · C1–C2 1→2 · Break C2–Cl3 · Form Cl3–H4 · C1 implicit H 2→1

</details>
