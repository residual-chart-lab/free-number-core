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

**[自由数の体系仕様 — Core と Notes 1–33](docs/FREE_NUMBER_SYSTEM_SPECIFICATION.md)**
統合仕様の入口。完全な自由数・配置の応答商・操作族に対する保持状態を定義し、
基礎演算、深度加法性、最小保持、更新・輸送の成立条件と完成までの課題を整理する。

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

**Post-snapshot Note 27:** [minimal state refinement for the central update](research/depth-generated-geometry/notes/27-minimal-state-refinement-for-central-update.md)
keeps Note 26's specified operation and full target fixed. Its coarsest linear
source refinement has dimension 876, retaining 432 additional dimensions.
The full output is then well-defined, but the update still has a
432-dimensional kernel. The proof and exact certificate are separate from
the frozen Core release and published DGG snapshot.

**Post-snapshot Note 28:** [decoder continuations and retained core](research/depth-generated-geometry/notes/28-decoder-continuations-and-retained-core.md)
shows that the existing central-probe coefficient readouts jointly detect
all 432 directions lost by that update. Supporting one, two, or three
independent coefficient directions requires a minimal child refinement of
dimension 588, 732, or 876. With full retention, the specified encoding and
decoding induce inverse maps between the two 876-dimensional refinements.

**Post-snapshot Note 29:** [forward insertion beyond decoder closure](research/depth-generated-geometry/notes/29-forward-insertion-beyond-decoder-closure.md)
tests the next fixed internal insertion, from 222 to 232. The retained
state tensored with the new vector has dimension 2628; preserving its
information and the new full output requires a minimal refinement of
dimension 3924. The extra 1296 dimensions map onto the entire new outer
core. The certificate includes a counterexample with the new vector fixed
to i and a compatible-triple description over the 36-dimensional residual.

**Post-snapshot Note 30:** [ordered insertion paths and local interchange](research/depth-generated-geometry/notes/30-ordered-insertion-paths-and-local-interchange.md)
compares two insertion orders with the same input and final labels. Their
endpoint difference has rank 1320. A fixed local quaternionic comparison
accounts for the raw ordering difference, and its descent obstruction on
the endpoint quotient has dimension 1296. Retaining both paths' intermediate
and final states requires a minimal common state of dimension 6516.
Even equal nonzero endpoints can differ under the same later gap-5
coefficient readout; the hidden difference has rank 1296. Supporting that
readout on both retained paths raises the minimum to 7668.

**Post-snapshot Note 31:** [symmetric endpoint law and recovered core](research/depth-generated-geometry/notes/31-symmetric-endpoint-law-and-recovered-core.md)
identifies the determined 144-dimensional readout-core quotient with the
original core T212 through an explicit equivariant isomorphism. The common
source and the sum of the two endpoints already determine this quotient.
On the source core, the two new vectors contribute through their inner
product; the endpoint sum contributes through a rank-144 map.

**Post-snapshot Note 32:** [adjacent core transport preserves the readout law](research/depth-generated-geometry/notes/32-adjacent-core-transport-preserves-readout.md)
fixes common-right-edge transports from the adjacent 122/132/142 ladder
to 212/222/232. They preserve the entire 1152-dimensional readout ambiguity;
the induced 144-dimensional quotient transport commutes with the recovered-core
identification and endpoint term. This specified comparison requires no
additional retention for the determined core.

**Post-snapshot Note 33:** [readout transport around a configuration cell](research/depth-generated-geometry/notes/33-readout-transport-around-a-configuration-cell.md)
closes the four-placement cell at all three insertion stages. Independently
anchored transports give exact holonomies I144, I432, and I1296. Every edge
preserves the 1152-dimensional ambiguity and intertwines both terms of the
determined readout law. The 144-dimensional determined core is path-independent
on this cell, with no additional retention required for its transport.

**[Retention and path-readout checkpoint, Notes 27–33](research/depth-generated-geometry/synthesis/retention-and-path-readout-checkpoint.md)**
collects the theorem chain, the conditions attached to each dimension,
the recovered-core law, its adjacent transports and first configuration cell,
and the remaining research branches.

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
