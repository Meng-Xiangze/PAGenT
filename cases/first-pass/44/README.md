# Case 44

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 12 requests

## Original question

Consider polyethylene (PE) heated in air without irradiation. Propose a plausible sequence of elementary reactions that forms a hydroperoxide group (–OOH) on the polymer.

## Starting pool

Submitted SMILES · `[*:1]CC[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2]*`

`[O:3]=[O:4]` · X3Sigma_g-

### Modelling assumptions

The pool starts from an unoxidized linear PE segment; the hydroperoxide is the target product, not part of the initial structure. The drawn two-carbon window is a local segment around one CH2 site.

Air supplies triplet molecular oxygen, written as O=O; nitrogen and other air components are omitted as spectators. Additional O2 may be supplied as part of air.

Heating is thermal autoxidation without irradiation; no water or initiator is specified as supplied. Initiation by direct H abstraction from PE by triplet O2 is treated as the slow thermal entry step and is qualified as such.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O3–O4 2→1 · Form O3–H5 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O4 unpaired e⁻ 0→1 · O3–O4 triplet→∅

2. **Homolysis ↔ recombination** · Form C1–O6 · O6–O7 2→1 · C1 unpaired e⁻ 1→0 · O7 unpaired e⁻ 0→1 · O6–O7 triplet→∅

3. **Radical 3-centre relay** · Form O7–H10 · O7 unpaired e⁻ 1→0 · C8 implicit H 2→1 · C8 unpaired e⁻ 0→1

### Declared endpoint

- chain · `[C&H1]-[O&H0]-[O&H1]`

## Computation

no new calculation

## First answer

A plausible dark thermal autoxidation sequence is:

1. **Slow initiation by triplet O₂.**\
   Triplet O₂ (O3–O4, one unpaired electron on each oxygen) abstracts a hydrogen from a PE CH₂ carbon, C1. The C1–H bond breaks, O3–H forms, and O4 retains the radical:
   \[
   \ce{PE-CH2 + ^3O2 -> PE-CH^. + HOO^.}
   \]
   Engine record: C1 lost one H and gained one unpaired electron; O3 gained H; O4 remained radical.

2. **Peroxyl radical formation.**\
   The polymer carbon radical C1 captures a second triplet O₂ (O6–O7). A C1–O6 bond forms and O7 becomes the radical:
   \[
   \ce{PE-CH^. + O2 -> PE-CH(OO)^.}
   \]
   The recorded change is C1–O6 bond formation, C1 radical disappearance, and one unpaired electron left on O7.

3. **Hydroperoxide formation by intermolecular H transfer.**\
   The peroxyl radical O7• abstracts a hydrogen from a neighboring PE chain at C8:
   \[
   \ce{PE-CH(OO)^. + PE-CH2 -> PE-CH(OOH) + PE-CH^.}
   \]
   O7–H formation and C8–H cleavage install the hydroperoxide and leave a new carbon radical on the second chain.

The confirmed product motif is the hydroperoxide link **C1–O6–O7–H**, matched as `[C&H1]-[O&H0]-[O&H1]` at atoms **[1, 6, 7]**. Thus C1 bears one hydrogen and is bonded to O6–O7H.

**Bookkeeping and scope:** the engine accepted 3 steps, used 2 added supplies (one additional O₂ and one neighboring PE chain), performed 0 expansions and 0 withdrawals, and rejected 0 checked proposals. All three steps are linked to the final hydroperoxide. No polymer chain cleavage occurred; both open chain sites are retained. Charge remains zero, and HOO• plus the new carbon radical on the second chain remain as radical species.

**Qualification:** direct hydrogen abstraction from PE by triplet O₂ is a slow thermal initiation and is the weakest kinetic step absent an initiator; the engine verifies connectivity and electron bookkeeping, not a calculated barrier. Radical-pair spin coupling, cage escape, oxygen diffusion, condensed-phase effects, and the subsequent fate of HOO• and the new carbon radical were not verified.
