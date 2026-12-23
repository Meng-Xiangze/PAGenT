# 95 · Electron-beam degradation of PTFE

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 94](../94/README.md)

**Answered** · declared target matched · 8 requests

## Original question

Polytetrafluoroethylene (PTFE) is irradiated with an electron beam in the absence of oxygen. Propose a plausible pathway that accounts for fluoride ion release, main-chain scission and formation of a terminal perfluorovinyl group on a polymer fragment.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible mechanism for the electron-beam-induced degradation of PTFE in the absence of oxygen involves **dissociative electron attachment followed by radical β-scission**.

### Step 1. Dissociative electron attachment — fluoride ion release

During electron-beam irradiation, a low-energy electron can be captured by PTFE, inducing C–F bond cleavage and generating a carbon-centred macroradical and a fluoride ion.

$$
\begin{aligned}
&\mathrm{R_f{-}CF_2{-}CF_2{-}CF_2{-}CF_2{-}R_f'}
+e^-\\
&\quad\longrightarrow
\mathrm{R_f{-}CF_2{-}\dot{C}F{-}CF_2{-}CF_2{-}R_f'}
+\mathrm{F^-}
\end{aligned}
$$

Here, $`\mathrm{R_f}`$ and $`\mathrm{R_f'}`$ represent the remaining PTFE chains.

The incoming electron accounts for the negative charge of the released fluoride ion, while the carbon atom that loses fluorine becomes a radical.

### Step 2. Radical β-scission — main-chain cleavage

The resulting carbon-centred macroradical undergoes β-scission of a backbone C–C bond, accompanied by formation of a C=C double bond.

$$
\begin{aligned}
&\mathrm{R_f{-}CF_2{-}\dot{C}F{-}CF_2{-}CF_2{-}R_f'}\\
&\quad\xrightarrow{\beta\text{-scission}}
\underbrace{\mathrm{R_f{-}CF_2{-}CF{=}CF_2}}_
{\text{Terminal perfluorovinyl group}}
+
\underbrace{\mathrm{{}^{\bullet}CF_2{-}R_f'}}_
{\text{Chain-end radical}}
\end{aligned}
$$

During this step:

- The backbone C–C σ bond undergoes homolytic cleavage.
- One electron from the cleaved bond combines with the original radical electron to form a π bond.
- The other electron remains on the second polymer fragment, generating a new chain-end radical.

### Overall reaction

$$
\boxed{
\begin{aligned}
&\mathrm{R_f{-}CF_2{-}CF_2{-}CF_2{-}CF_2{-}R_f'}+e^-\\
&\quad\longrightarrow
\mathrm{R_f{-}CF_2{-}CF{=}CF_2}\\
&\qquad+\mathrm{{}^{\bullet}CF_2{-}R_f'}+\mathrm{F^-}
\end{aligned}
}
$$

### Mechanistic verification

The two-step pathway was checked for atom conservation, charge balance, radical bookkeeping and the requested structural outcomes.

| Required outcome | Mechanistic origin | Verified |
|---|---|---|
| Fluoride ion release | Dissociative C–F cleavage | ✓ |
| Main-chain scission | Radical β-scission | ✓ |
| Terminal perfluorovinyl group (–CF=CF₂) | C=C formation during β-scission | ✓ |
| Oxygen-independent degradation | No oxygen-containing reactants required | ✓ |

The absence of oxygen prevents oxygen trapping of the carbon-centred radicals, allowing nonoxidative radical reactions such as β-scission to occur.

**This mechanism accounts for all three requested outcomes in two elementary steps.** It is a structurally and electronically consistent pathway, although its activation barriers, relative contribution to PTFE degradation and the mobility of the resulting fluoride ion in solid PTFE remain unverified.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*C(F)(F)C(F)(F)*`

Mapped structures in the initial material pool

`*[C:1]([F:2])([F:3])[C:4](*)([F:5])[F:6]`

### Modelling assumptions

Model an internal segment of linear PTFE without solvent.

### Declared endpoint

- free · `[F-]`
- cleaved · `[C:1](F)(F)-[C:2](F)F`
- chain · `[CH0](F)(F)-[CH0](F)=[CH0](F)F`

### Event ledger

1. **Electron capture · e⁻ in** · Incident beam · Break C4–F5 · C4 unpaired e⁻ 0→1 · F5 charge 0→-1
2. **Radical 3-centre relay** · C4–C8 1→2 · Break C8–C10 · C4 unpaired e⁻ 1→0 · C10 unpaired e⁻ 0→1

</details>
