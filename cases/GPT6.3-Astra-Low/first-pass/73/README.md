# 73 · Singlet oxygen oxidation of a thioether in PE

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 72](../72/README.md)  ·  [74 →](../74/README.md)

**Answered** · declared target matched · 8 requests

## Original question

Consider a polyethylene chain containing one thioether unit, –CH2–CH2–S–CH2–CH2–, in its backbone, reacting with singlet molecular oxygen (¹O₂). Singlet oxygen is in unlimited supply. Propose a plausible elementary pathway that oxidizes that sulfide to a sulfoxide.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **singlet-oxygen oxidation through a zwitterionic persulfoxide intermediate**, followed by oxygen-atom transfer to another thioether group on a neighboring polymer chain.

Let $`R`$ and $`R'`$ represent the polyethylene segments on either side of the sulfur atom.

### Step 1 — Addition of singlet oxygen

The sulfur lone pair interacts with electrophilic singlet oxygen ($`^{1}\Delta_g`$), forming a persulfoxide intermediate:

$$
\mathrm{R-S-R' + {}^1O_2
\longrightarrow R-S^{+}(-O-O^{-})-R'}
$$

In the polymer backbone:

$$
\begin{aligned}
&\mathrm{-CH_2-CH_2-S-CH_2-CH_2-}\\
&\quad \downarrow\ {}^1\mathrm{O_2}\\
&\mathrm{-CH_2-CH_2-S^{+}(-O-O^{-})-CH_2-CH_2-}
\end{aligned}
$$

**Bond changes:**
- A new S–O bond forms.
- The O=O bond order decreases from two to one.
- Sulfur acquires a positive formal charge, and the terminal oxygen acquires a negative formal charge.

### Step 2 — Oxygen-atom transfer and O–O cleavage

The persulfoxide encounters an unoxidized thioether on a neighboring polyethylene chain. Oxygen transfer coupled with O–O bond cleavage produces two sulfoxides.

$$
\mathrm{R_2S^{+}-O-O^{-}+R_2S
\longrightarrow 2R_2S{=}O}
$$

Here, $`\mathrm{R_2S}`$ is shorthand for a backbone thioether.

**Bond changes:**
- The peroxide O–O bond breaks.
- The terminal oxygen forms a bond with the second sulfur.
- Both sulfur centers become neutral sulfoxide groups, represented as S=O.

### Overall reaction

$$
\boxed{
\mathrm{2R_2S+{}^1O_2\longrightarrow 2R_2S{=}O}
}
$$

The resulting backbone structure is:

$$
\boxed{\mathrm{-CH_2-CH_2-S(=O)-CH_2-CH_2-}}
$$

### Mechanistic characteristics

| Property | Result |
|---|---|
| Elementary steps | 2 |
| Key intermediate | Zwitterionic persulfoxide |
| Mechanism | Nonradical oxygen transfer |
| Singlet oxygen consumed | 1 molecule per 2 sulfides |
| C–S bond cleavage | None |
| Polymer chain scission | None |
| Final functional group | Sulfoxide |

**Qualification:** This pathway assumes that another chain containing a thioether is sufficiently close to participate in the second step. The two-step pathway has been structurally verified for atom conservation, charge balance, and sulfoxide formation. However, the lifetime of the persulfoxide in nonpolar polyethylene and the activation barrier for the intermolecular oxygen-transfer step remain uncertain. If only one isolated thioether exists in the entire system, this particular second step would not be available.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CCSCC*.O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][S:3][CH2:4][CH2:5]*`

`[O:6]=[O:7]` · a1Delta_g

### Modelling assumptions

The isolated sulfur is not repeated.

Singlet oxygen is in its lowest singlet state.

### Declared endpoint

- chain · `[CH2]-[S+0;D3](=[O+0])-[CH2]`

### Event ledger

1. **Closed-shell 3-centre relay** · Form S3–O6 · O6–O7 2→1 · S3 charge 0→1 · O7 charge 0→-1 · O6–O7 a1Delta_g→∅
2. **Closed-shell 3-centre relay** · S3–O6 1→2 · Break O6–O7 · Form O7–S10 ×2 · S3 charge 1→0 · O7 charge -1→0

</details>
