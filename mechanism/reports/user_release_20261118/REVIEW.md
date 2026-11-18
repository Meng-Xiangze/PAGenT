# Stepwise review

This note records the checks on the default ranking and the paired cases. Path projections are indexed in [RESULTS.md](RESULTS.md).

## Thermal initiation and the disulfide

- **PE, first and second candidates.** Both start with C–C homolysis, then hydrogen transfer between the two radicals makes a terminal alkene and a saturated chain end. The first family label is hydrogen-atom transfer and the second is radical disproportionation. The target-relevant net bond changes match. The frozen check rejected the first candidate by family name, so a family mismatch is not by itself an unreasonable path.
- **PP, first and second candidates.** Both cleave a side-chain C–C bond to a methyl radical, then hydrogen transfer makes an in-chain double bond and methane. That is not the backbone beta-scission reference family. The third candidate does show beta scission. Relative barriers were not computed.
- **Disulfide, first candidate.** The search cuts C–S and leaves S–S intact, so it is not the required S–S cleavage. The second candidate does cut S–S. A sulfur-containing product on the drawing is not enough to claim the disulfide bond broke.
- **PS.** The first ordinary ranking stopped with an aromatic-versus-Kekulé mismatch. The revised first candidate is backbone homolysis then beta scission to free styrene and replays. The second candidate contains a direct reverse edit.

## Explicit water and the oxygen isotope

In the unlabelled water case, the oxygen of the initial H₃O⁺ (map 38) loses a proton, becomes water, and later bonds to a polymer carbon in substitution. Oxygen 42 of the initial water accepts a proton and becomes H₃O⁺. None of the three initial neutral water oxygens enter the polymer product. The path shows proton transfer and regeneration of acidic material, not incorporation of the original neutral water oxygen. The H₂¹⁸O control did not hit inside the original search limit.

The substituted alkene with explicit ¹O₂ hits the singlet-oxygen ene net process. With ³O₂ the selected path is triplet-oxygen hydrogen abstraction and radical recombination, and the recorded network has no singlet-oxygen rule event. Barriers and competition were not computed.

## Real exterior connections

The first two exterior-connection inputs failed at initialization because the provider digest did not match a canonical serialization. The revision canonicalizes that serialization and digest only. Atoms, connections and search settings stay the same.

The shared-exterior path attaches both chain ends to one exterior instance, and the bonds created with those connections are present. The split-exterior path materializes only one side on the selected path. Another branch of the recorded network materializes the other side.

## Scope of the evidence

In the sulfide singlet-oxygen cases, explicit water and methanol are in the initial inventory and are not used by the bond changes of the selected path. Multi-bond candidates for PDMS, mixed siloxane and PPS still need a surface check. Those judgements are recorded separately from atom, charge, electron and path replay.
