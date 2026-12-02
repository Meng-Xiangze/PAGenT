# Endpoint configuration

`endpoint.level` is `local` (the default), `products`, or `cycle`. Seeing a local target is not the same as a finished product state or a closed catalytic cycle. Network mode still expands until the budget stops it.

- `product_states`: selectors in the same form as the task target. They must match an edited mapped region. `count` defaults to 1 and counts matching components, not functional groups inside one component.
- `forbidden_product_states`: explicit states that must not remain in the edited region. The list is empty by default and does not require neutrality. Do not forbid an ion that is reasonable for the acid-base setting of the task.
- `catalysts`: selectors for species to follow. The record says whether each one actually reacted, whether it is on the target-dependency chain, and the final and supplied counts. Product mode may leave a reagent as a spectator. Cycle mode requires the stated reagent to have been supplied, to have reacted on the target-dependency chain, and to be restored in the final count. An equivalent proton or solvent exchange is allowed. The original hydrogen atom does not have to return.

These selectors constrain the endpoint and the ranking. They do not add search seeds or required intermediates, and they do not prove an acid-base equilibrium, a pKa, a barrier, or catalytic acceleration. A default `local` task only claims a local hit.

Queue eligibility for closure requires every required product heavy-atom structure to already be present. Catalytic participation alone does not earn cleanup priority. An uncleaved ether or ester does not stand in for an alcohol or acid that only needs deprotonation. The endpoint check runs on the recorded mixture.
