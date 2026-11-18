# Comparing the two search runs


The comparison reads the **executed job** from each published result. It checks all normalized input fields, the initial mixture, the atom-mapped input inventory, and the hashes of the chemical rule source. Only the time limit may change. For paths at the same rank it compares the saved path ID, target, ordered rule IDs, stepwise reactants and products, bond edits and photon counts. A newly returned path is counted even when its chemical steps fail the reference checks.

`previous_count` and `current_count` are the numbers of saved paths. `shared_leading_paths` counts consecutive matching ranks from rank one. `identical_order` also requires equal path counts. A result with zero paths can still be a valid negative control. A recorded runtime error leaves the current count and comparisons blank. Inspect the per-case assessment for the stop reason.
