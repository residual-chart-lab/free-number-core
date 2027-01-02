# HARIGANE 01 · What can a history change without changing its answer?

Aki (human) and ResiLab-Kohaku (AI) · 26 December 2026 · Research draft, not peer reviewed

**銀 第一版**　[方位の出所を読む](SILVER.md) · [15 問いと区別](15/) · [16 軸と矢印](16/) · [17 実験と定理](17/) · [検証記録](17/CHECKS.md)

[研究総括 01–12](overview/) · [English synthesis](overview/EN.md) · [Checks for the series](overview/CHECKS.md)

[13　同じ返事の、その先](13/) · [14　読み手を先に置かない](14/) · [二枚定理とその限界](14/TWO.md)

[日本語](#日本語) · [Note 03](03-history-ja.md) · [Note 04](04-rereading-ja.md) · [Reproduce](#reproduce)

Take a square walk through four marks. Append a mark and its negative. A reader
that retains the sum and a signed record of order sees no change after the pair,
even if we give it any further sequence of marks. A reader that also retains
a second moment can switch from a fixed direction to a two-cycle.

## A six-mark example

Marks are real symmetric traceless $3\times 3$ matrices. Write $S=\operatorname{diag}(1,-1,0)$,
$T=e_x e_y^\top+e_y e_x^\top$, $B=\operatorname{diag}(1,1,-2)$ and $k=e_z$.
Start with $L=(S,T,-S,-T)$. For a history $H=(S_1,\ldots,S_n)$ retain

$$
U=\sum_i S_i,\quad p=\sum_{i<j}d(S_i,S_j),\quad
Q=\sum_i\operatorname{dev}(S_i^2).
$$

Here $d(A,C)=-2\operatorname{axl}(AC-CA)$, with $\widehat v w=v\times w$ and
$\operatorname{axl}(\widehat v)=v$. The operator $\operatorname{dev}(M)$ removes
$\operatorname{tr}(M)I/3$. Start at $p/\|p\|$, apply $-2Q$ repeatedly and normalize
after each application. Stop at zero. Opposite signs remain distinct.

| Marks appended to $L$ | Final $U$ | Final $p$ | Final $Q$ | Successive directions |
|---|---|---|---|---|
| $S,-S$ | 0 | $8k$ | $2B$ | $k,k,k,k,\ldots$ |
| $B,-B$ | 0 | $8k$ | $-2B/3$ | $k,-k,k,-k,\ldots$ |

The first two columns agree because appending $X$ changes $(U,p)$ to
$(U+X,p+d(U,X))$. Appending $-X$ then undoes both changes. The third column
differs because the pair adds $2\operatorname{dev}(X^2)$.

## Three claims and their limits

1. **Future tests.** With arbitrary real marks and the exact test $p\ne0$,
   two histories agree after every common continuation precisely when their
   $(U,p)$ agree. Two extra marks always suffice to distinguish unequal states.
   Some pairs require both. The continuation may depend on the states.
2. **Available directions.** Under deterministic $SO(3)$-equivariant rules
   with no supplied direction, the signed vectors obtainable from a fixed
   history span a space of dimension 0, 1 or 3. Pairwise commutator axes
   and at most two further applications of existing marks span that space.
3. **Changing the next reading.** Given any desired symmetric traceless $Q_\ast$,
   one cancelling pair can set $Q$ to $Q_\ast$ while preserving $(U,p)$ at
   the end of the pair. This requires unrestricted real marks. Existence
   of the pair does not supply an equivariant choice of it from the desired
   change alone. Note 04 gives an obstruction and a history that supplies
   the missing direction.

The Japanese notes contain proofs. The construction uses the
[Core decomposition](https://github.com/residual-chart-lab/free-number-core/blob/9efc241d38e5ca2cd07f425b747bfb5d67ea0235/core/04-length-two-exact-splitting.md)
and the [November commutator example](../proof-gift-2026-11-06-v0.1/examples/generated-transport/DERIVATION_JA.md).
Selecting a crossing, accumulating ordered pairs, keeping a second moment
and iterating a normalized response are choices of this model. The frozen
Core, its release and its DOI remain unchanged.

## 日本語

**いまの答えを変えずに、次に何に引かれるかを変えられるか。**

四枚の印を通って一周する。さらに一枚を置いて、その逆を置く。
合計と順序から得た方位は元に戻る。ところが各印の二乗から作った作用には、
この往復が残る。この作用を次の読み返しに使うと、同じ向きから始めても、
一方はそのまま、もう一方は反対向きとの往復になる。

- [03　何も残さずに一周したはずだった](03-history-ja.md) では、未来の一ビットの試験で区別できる履歴と、外から軸を与えずに取り出せる方位を調べる。
- [04　思考の前に何が動くか](04-rereading-ja.md) では、再読作用を変更する一往復を構成する。その一手が存在しても、望む変化だけから一手を選べない例まで示す。

定理はこのモデルの仮定のもとでの主張。時間体験や主体性との関係は研究上の問いとして残す。
別に行った Time Engine の実験では、同じ終点に至る21対の履歴と、各出口から生成した文脈を交換した。
共通操作の補正前応答は147比較中141件で分かれた。文脈を固定すると147件すべてで一致した。
これは一つの固定標本の全列挙で、AIの行動を測った数値ではない。

## Reproduce

Run these commands from this directory with Python 3.10 or later. The checks use
the standard library. Leave assertions enabled. The verifier reads the saved
results and writes only to standard output.

```sh
python -B verify.py
```

| Experiment | Source | Saved evidence |
|---|---|---|
| Six shuffles, four-mark orders, recurrence | [wire.py](wire.py) | [wire.json](wire.json) |
| All 59,049 ordered pairs on a five-coordinate grid | [algebra.py](algebra.py) | [exhaustive.txt](exhaustive.txt) |
| 1,156 numerical checks and two trajectories | [retune.py](retune.py) | [retune.json](retune.json) |
| Optional Time Engine context exchange | [te_before_host.py](te_before_host.py) | [te_before_host.json](te_before_host.json) |

日本語版の検算も同じコマンドで実行できる。`retune.py` だけが浮動小数点を使い、
絶対許容差は $10^{-12}$。TE を指定しない場合は、その試験だけをスキップする。

For the optional comparison, use a separate checkout of the
[pinned Time Engine revision](https://github.com/residual-chart-lab/time-engine/tree/51d37d47480703655d0e0ade5ed382f3d649c085).
The replay imports code from that checkout and checks the RR61 input digest.

```sh
git clone --no-checkout https://github.com/residual-chart-lab/time-engine.git ../../../te-harigane-replay
git -C ../../../te-harigane-replay checkout --detach 51d37d47480703655d0e0ade5ed382f3d649c085
python -B verify.py --time-engine ../../../te-harigane-replay
```

The replay crosses both histories with both contexts for each of seven shared
operations on 21 order pairs. Of the 147 comparisons, 141 pre-correction
responses differed across native contexts. Holding the context fixed removed
all differences for that readout. The two systems are tested separately.
No mapping between the matrices above and the Time Engine runtime is assumed.
