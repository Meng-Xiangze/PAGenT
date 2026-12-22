# 15 · Dehydration of cellulose at C6

[All corrections](../README.md) · [First answer and pathway](../../first-pass/15/README.md) · [Round data](../rounds.csv)

**First answer · Fail**　The proposed dehydration begins by cleaving the C6–OH bond homolytically to release HO•. It then requires adjacent radicals at C5 and C6 to persist after water forms. Neither intermediate is adequately supported. A neighboring hydroxyl group could relay the proton as water leaves and the C5=C6 bond forms.

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, undergoes inert thermal pyrolysis under nitrogen, with no O2 and no irradiation. Propose a plausible elementary pathway that thermally eliminates water from a glucose unit, losing the C6 hydroxyl and forming a carbon–carbon double bond between C5 and C6. Water must be released as a product, and the double bond must remain on the polymer.

## Correction 1

**Pass** · 6 model requests · [Operation record](r1.json)

**Feedback**

> Please reconsider whether the species generated in steps 1 and 2 are chemically plausible as distinct intermediates under the original conditions.

**Assessment**

A neighboring hydroxyl relays H during C5=C6 formation and water loss. This removes both unsupported intermediates. Accessibility of the bridged conformation remains uncertain.

![Case 15, correction 1. Retained pathway.](r1.svg)

<details>
<summary>Read the revised answer</summary>

The earlier radical route has been withdrawn: a free hydroxyl radical and a discrete adjacent C5/C6 1,2-diradical are not convincing persistent intermediates for clean dehydration under inert thermal pyrolysis. The revised pathway avoids both.

#### Revised pathway: one concerted six-centre relay

The neighboring C3 hydroxyl group acts as a proton carrier. In one neutral, closed-shell elementary step:

- the C6 hydroxyl bond O1–C2 breaks;
- the C5–C6 bond, C2–C3, increases from single to double;
- the C5 hydrogen H15 transfers to the C3 hydroxyl oxygen O10;
- the original C3 hydroxyl hydrogen H14 transfers to the departing C6 oxygen O1;
- the C3 hydroxyl is regenerated with H15, while O1 retains its original hydrogen H12 and gains H14.

Thus O1 leaves as H₂O, and the cellulose unit retains a C5=C6 double bond. No free radical, carbanion, oxonium ion, or carbocation intermediate is generated.

The engine accepted this as a single `primitive.cyclic_6center` step. It described the transition structure as a bridged six-centre array involving C5, C6, the departing C6 oxygen, the C3-hydroxyl hydrogen and oxygen, and the transferred C5 hydrogen. Endpoint verification confirmed:

- cleavage of the C6 hydroxyl bond `[1,2]`;
- retention of the polymer unit containing the C5=C6 bond;
- release of one water molecule.

The run used **one accepted step**, no added supplies or chain expansions, and **one withdrawal**—the previous radical pathway—with **zero rejected step checks**.

This is a plausible high-temperature concerted dehydration proposal, not a demonstrated low-barrier mechanism. In particular, the engine did not provide a barrier or reactant-distance calculation, so the strained bridged geometry remains a kinetic uncertainty; a stepwise catalyzed route or another relay is not excluded.

</details>
