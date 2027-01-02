# Free Numbers

**Two states give the same value. Which operations preserve that equality, and which reveal a difference?**

Take two pairs of quaternion units, `i | i` and `j | j`. The bar marks a gap where you can insert a probe before multiplying.

| What you do | First pair | Second pair |
|---|---|---|
| Multiply directly | $i^2=-1$ | $j^2=-1$ |
| Insert $k$ | $iki=k$ | $jkj=k$ |
| Insert $i$ | $iii=-i$ | $jij=+i$ |

The $k$ probe leaves the two states indistinguishable. Turn the probe toward $i$ and their responses begin to separate. At $i$ they point in opposite directions.

One probe distinguishes this pair. Which probes distinguish **every** pair of distinct tensors of a given length? Each response is linear in the unknown tensor. A set of probes distinguishes all such states exactly when its response matrix has full column rank. How few probes suffice? How accurately can they recover the tensor when the readings contain noise? [Reconstruction from imaginary probes](research/proof-gift-2026-11-06-v0.1/proofs/04_IMAGINARY_GAPS_EN.md)

<details>
<summary>日本語で読む</summary>

**二つの状態が同じ値を返す。その等しさは、どんな操作まで保たれるか。**

上の表の `i | i` と `j | j` は、どちらもそのまま掛ければ $-1$ になる。縦棒のすき間に $k$ を挟んでも、答えはどちらも $k$。ところが $i$ を挟むと、一方は $-i$、もう一方は $+i$ になる。どの向きから調べるかで、同じ値の奥に残っていた違いが見える。

この二つは一回で見分けられた。では、同じ長さの**どんな二つの異なるテンソル**も見分けるには、何回、どの向きから調べればいいか。応答はテンソルについて線形なので、選んだプローブの応答行列を作り、すべての観測をすり抜ける差が残るか計算できる。さらに、観測値が少し揺れても見分けやすい向きはどれか、と問える。

</details>

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.21328470.svg)](https://doi.org/10.5281/zenodo.21328470)

**Frozen release:** Core v1.0.0  
**Version DOI:** [10.5281/zenodo.21328471](https://doi.org/10.5281/zenodo.21328471)  
**Concept DOI:** [10.5281/zenodo.21328470](https://doi.org/10.5281/zenodo.21328470)  
**Frozen tag:** `core-v1.0.0`  
**Frozen commit:** `9efc241d38e5ca2cd07f425b747bfb5d67ea0235`  
**License:** MIT

> Compression is not disappearance.

Free Numbers Core v1.0.0 is a quaternionic exact-response framework for finite boundary words. It studies information that is lost under ordinary quaternionic compression but remains recoverable through canonical probe insertion.

## Aki-Kohaku Ladder · Which gaps first reveal a difference?

[Version 1.0.0 on Zenodo](https://doi.org/10.5281/zenodo.25799955) · [All versions](https://doi.org/10.5281/zenodo.25799954) · [Archived source and proofs](research/aki-ladder/releases/v1.0.0/) · [Citation](research/aki-ladder/CITATION.cff)

With independent pure probes and exact four-component readings, 61 trials recover all 243 coefficients at length five. A different grid of 255 trials misses two dimensions when one aligned tuple is omitted. See the [optimal schedule](research/aki-ladder/releases/v1.0.0/proofs/OPTIMAL.md) and [direction requirements](research/aki-ladder/releases/v1.0.0/directions/DIRECTIONS.md).

At length four, three of the six spin-2 copies first appear with one probe
and three with two. At length five the split is 4, 9 and 2 across three depths.
This research draft addresses [Note 11 §6](notes/11-spin-depth-filtration.md)
for every finite length and identifies the contribution of each set of gaps.
Independent review and reproduction are welcome. The frozen Core is unchanged.

[アキちゃん琥珀ラダー · 日本語の案内と検算](research/aki-ladder/) · [Proof in Japanese (PDF)](research/aki-ladder/Aki-Ladder.pdf) · [Theorem and proof in English](research/aki-ladder/THEOREM.md) · [Second proof](research/aki-ladder/DUAL.md)

### Ladder Direct · Can we read one probe without listing earlier placements?

For a repeated tensor block, a short fraction can select a placement among
$2^{10^{12}}$ minimum placements. The [digit formula](research/aki-ladder/direct/DIGIT.md)
locates one probe without expanding that rank. The input still determines
which gaps work and what signs they return. A [follow-up](research/aki-ladder/direct/FOLLOWUP.md)
gives a storage lower bound for an exact index that cannot reread the input.
This research draft is separate from the archived Ladder v1.0.0.

[直接アクセスの実験と証明](research/aki-ladder/direct/) · [一次監査と追補](research/aki-ladder/direct/FOLLOWUP.md) · [Reproduce the checks](research/aki-ladder/direct/audit.py)

## 銀 第一版 · Silver · HARIGANE 15–17

[方位の出所を読む](research/harigane-2026-12-26/SILVER.md) · [English](research/harigane-2026-12-26/17/EN.md) · [Proofs and experiments](research/harigane-2026-12-26/17/) · [Reproduction and checks](research/harigane-2026-12-26/17/CHECKS.md)

A host and an incoming signal cancel exactly. Two histories agree in all 20 state coordinates and under every common continuation.
Changing one designated channel while holding the host contribution fixed recovers the hidden direction.
For a single pair, distinct sums over intervals of equal width locate its two endpoints.

[15 · How a question fixes distinctions](research/harigane-2026-12-26/15/) · [16 · Axis and sign](research/harigane-2026-12-26/16/) · [17 · Tracing a direction](research/harigane-2026-12-26/17/)

## HARIGANE 13–14 · Which gaps can a reader tell apart?

[13　同じ返事の、その先](research/harigane-2026-12-26/13/) · [14　読み手を先に置かない](research/harigane-2026-12-26/14/) · [二枚定理とその限界](research/harigane-2026-12-26/14/TWO.md)

Two histories can give identical answers under every common continuation.
Can an insertion still distinguish positions inside them? [Study 13](research/harigane-2026-12-26/13/CONTEXT.md)
characterizes agreement under continuation by 20 coordinates. [Study 14](research/harigane-2026-12-26/14/GAPS.md)
allows the reader to reuse marks from the original history. In this model,
at most two kinds of marks suffice to test every distinguishable pair of
gaps in that history. [One kind can fail even with unlimited repetitions](research/harigane-2026-12-26/14/MEMORY.md).

These are unreviewed research drafts in Japanese. To reproduce the checks,
run `python -IB audit.py` in each study directory with Python 3.10 or later.
Open the included HTML files locally for the interactive experiments.

## HARIGANE 01–12 · What changes when a history becomes a reader?

A ring of six sites evolves under one fixed local rule. Initially, every site
has a pair of probes that give the same two replies. Four steps later, every
site distinguishes all probe directions when both replies are read together.

[日本語で読む · ハリガネムシ研究総括](research/harigane-2026-12-26/overview/) · [English overview](research/harigane-2026-12-26/overview/EN.md) · [Reproduce the examples](research/harigane-2026-12-26/overview/CHECKS.md)

These exploratory studies leave the frozen Core unchanged.

## December 26 research notes · HARIGANE 01

Can two histories agree under every continuation of a given test, yet yield
different cycles when we change how we read them? [HARIGANE 01](research/harigane-2026-12-26/)
gives a finite example, three proofs and reproducible checks. These unreviewed
notes extend the research program without changing the frozen Core.

[日本語で読む · 自由数研究ノート03・04](research/harigane-2026-12-26/README.md#日本語)

## November 6 proof gift — companion research v0.1

Another gift alongside the unchanged Core: **16 written claims plus two supplements**,
independent mathematical reviews, correction history and executable checks.
Two applications explore KK-inspired connection geometry and residual transport.

- [Download the proof gift](https://github.com/residual-chart-lab/free-number-core/releases/tag/proof-gift-2026-11-06-v0.1)
- [Start here (English)](research/proof-gift-2026-11-06-v0.1/README.md)
- [日本語の入口](research/proof-gift-2026-11-06-v0.1/README_JA.md)
- [Relationship to the frozen Core](research/proof-gift-2026-11-06-v0.1/CORE_RELATIONSHIP.md)
- [Public download and execution verification](research/proof-gift-2026-11-06-v0.1-public-verification.json)

All-grade reconstruction is already a Core result. The companion distinguishes
rederivations, explicit bounds and application-specific hypotheses. Its audit
verdict includes the verified F01 correction; old and corrected text remain available.
Core v1.0.0, its tag, license and DOI stay unchanged.

## Core v1.0.0

For \(V=\operatorname{Im}\mathbb H\), let

\[
B_n=V^{\otimes n},
\qquad
m_n(a_1|\cdots|a_n)=a_n\cdots a_1.
\]

The frozen Core v1.0.0 release establishes an exact-response realization in which finite boundary states can be reconstructed from their all-gap probe responses.

The audited core includes:

- an explicit associative presentation of the local quaternionic closure;
- the local decoder
  \[
  \Theta:V\otimes\mathbb H\longrightarrow\operatorname{Hom}(V,\mathbb H),
  \]
  with explicit inverse and exact determinant `256`;
- all-grade reconstruction for every finite tensor length;
- finite visibility: every nonzero finite state is detected by depth at most `n-1`;
- an associative bridge product on exact-response coordinates;
- the vertical-response law on the highest-spin component;
- exact low-length spin-depth calculations and reproducible certificates;
- a claims ledger separating proofs, exact checks, specifications, conjectures, and open problems.

## Scope

Core v1.0.0 is deliberately narrower than the full Free Numbers research program.

It does **not** claim:

- completion of the full Residual Chart OS;
- contextual confluence modulo `BoundaryIso`;
- a complete all-length multiplicity-depth classification;
- universality or novelty relative to all prior literature;
- physical, temporal, cognitive, or consciousness applications.

The current root-only certified reduction is deterministic and locally confluent under functional `LocalMul`. The stronger contextual confluence problem remains open under explicit hypotheses.

## Frozen release

- [GitHub Release: `core-v1.0.0`](https://github.com/residual-chart-lab/free-number-core/releases/tag/core-v1.0.0)
- [Zenodo record for v1.0.0](https://doi.org/10.5281/zenodo.21328471)
- [Concept DOI for all versions](https://doi.org/10.5281/zenodo.21328470)
- [Audited reconstruction branch](https://github.com/residual-chart-lab/free-number-core/tree/core-reconstruction)

The release bundle contains the PDF and LaTeX sources, the claims ledger, supporting notes, exact computational certificates, a release manifest, and SHA-256 checksums.


## Demand-directed runtime v0.1.1 — review candidate

A separate [Python runtime](runtime/README.md) uses the frozen Core to evaluate
registered observations without expanding every retained difference. It adds
exact residual-dependency pullback (including mixed terms), separate response-depth
and numeric-precision budgets, and lossless ordered-expression checkpoints.

Core v1.0.0 and its frozen tag are unchanged. This is a finite rational runtime
extension, not a new all-grade reconstruction theorem. See the
[design and scope](research/demand-runtime-v001/DESIGN.md) and
[audit instructions](research/demand-runtime-v001/AUDIT.md).

```text
python runtime/validate.py
```

The optional TE bridge checks the unchanged RR62 implementation and executes one
second flower from the newly computed context. New bundle-wide future demands
remain a TE research task.

Astra's three runtime findings are addressed by shared checkpoint budgets,
iterative expression traversal, and environment-independent exact integer
conversion. See the [repair record](research/demand-runtime-v001/repairs-2026-10-21/REPAIR.md).

## Depth-Generated Geometry research snapshot

A separate [DGG Research Snapshot 2026-09-07](research/depth-generated-geometry/releases/research-2026-09-07/README.md)
consolidates the ordered quaternionic quotient atlas through Note 26, with a
standalone manuscript, claim ledger and reproducibility records. The audited
snapshot was published on Zenodo on September 7, 2026 as an independent preprint.

- **Version:** `research-2026-09-07-audit1`
- **Version DOI:** [10.5281/zenodo.22646591](https://doi.org/10.5281/zenodo.22646591)
- **All DGG versions:** [10.5281/zenodo.22646590](https://doi.org/10.5281/zenodo.22646590)
- **Archived source:** [audited source tree](https://github.com/residual-chart-lab/free-number-core/tree/110113dd763da371bb6e02c6c5083b40dd12aecc)

## Research navigation for readers and AI agents

This work develops a quaternionic exact-response framework for finite ordered
words in the Free Numbers Program.

**[Note 25](research/depth-generated-geometry/notes/25-n7-spacing-word-flat-core-and-quaternionic-defect.md)** establishes a flat, 144-dimensional stationary-edge core
connection on the reduced two-spectator spacing-word graph, with identity
holonomy \(I_{144}\).

**[Note 26](research/depth-generated-geometry/notes/26-n8-222-residual-redetection.md)** studies the three-internal-spectator word \(222\). Its quotient
has dimension 444, with a 432-dimensional outer-edge core and a 12-dimensional
residual quotient. A specified central-slot right decoder induces an
isomorphism of residual quotients, while its full descent obstruction has
image equal to the entire 432-dimensional core.

For exact rational verification, run from the repository root:

```bash
python3 research/depth-generated-geometry/certificates/n8_222_redetection_certificate.py --certificate
```

From the extracted DGG snapshot directory, use:

```bash
python3 certificates/n8_222_redetection_certificate.py --certificate
```

See the DGG [claims ledger](research/depth-generated-geometry/releases/research-2026-09-07/CLAIMS_LEDGER.md)
for theorem scope and [reproducibility guide](research/depth-generated-geometry/releases/research-2026-09-07/REPRODUCIBILITY.md)
for dependencies and verification records.

## Repository map

| Path | Contents |
|---|---|
| `core/` | Core v1 theorem chain, TeX source, and frozen PDF |
| `paper/` | Broader paper source and local-closure presentation |
| `certificates/` | Exact computational certificates |
| `notes/` | Technical development notes and open branches |
| `lean/` | Lean normalization and certified-reduction skeletons |
| `CLAIMS_LEDGER.md` | Audited status of repository claims |
| `CLAIMS_LEDGER_ADDENDUM_2026-07-12.md` | Parent-document integration record |

## Citation

```text
Residual Chart Lab. (2026). Free Numbers Core v1.0.0 (Version 1.0.0) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.21328471
```

Machine-readable citation metadata is provided in [`CITATION.cff`](CITATION.cff).

For the DGG results and their computational certificates, cite the independent
research snapshot:

```text
Residual Chart Lab. (2026). Depth-Generated Geometry: Ordered Quaternionic Response Quotients, Flat Cores, and Residual Descent (research-2026-09-07-audit1) [Preprint]. Zenodo. https://doi.org/10.5281/zenodo.22646591
```

DGG citation metadata is provided in its
[`CITATION.cff`](research/depth-generated-geometry/releases/research-2026-09-07/CITATION.cff).

## License

Released under the MIT License.

Copyright (c) 2026 Free Number Authors.
