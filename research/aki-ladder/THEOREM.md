# Aki Ladder · The spin–depth filtration at every finite length

Aki × ResiLab-Kohaku · Mathematical research draft · 2026-12-29 · v1

[Japanese guide](README.md) · [Proof in Japanese](Aki-Ladder.pdf) · [Tables](tables.json)

**Problem.** [Free Numbers, Note 11 §6](https://github.com/residual-chart-lab/free-number-core/blob/fb42c1fb7111c5558d56ab8b7cf346f965ffbaca/notes/11-spin-depth-filtration.md) asks for the multiplicity of spin $s$ first detected at depth $d$ in length $n$. We give a nonnegative finite binomial sum. We also decompose each layer by the *actual subset of gaps* and construct a basis in which all through-support kernels are coordinate subspaces. The proof works for the ordered, reversed quaternion product with independently variable imaginary probes. No generic-rank assumption enters.

## 1. Definitions and answer

Let $V=\mathrm{Im}\,\mathbb H$, $B_n=V^{\otimes n}$ over the reals, $n\ge1$, and $G=\{1,\dots,n-1\}$. For $J\subseteq G$ let $R_J$ be the full multilinear map in the probes, defined on words by

$$
R_J(a_1|\cdots|a_n)=a_n p_{n-1}a_{n-1}\cdots a_2p_1a_1,
\qquad p_i=x_i\in V\ (i\in J),\quad p_i=1\ (i\notin J).
$$

$R_\varnothing$ is ordinary compression. Equality or vanishing means on all probes independently. Put

$$
N_I=\bigcap_{J\subseteq I}\ker R_J,\quad
F_{-1}=B_n,\quad F_d=\bigcap_{|J|\le d}\ker R_J,\quad
L_d=F_{d-1}/F_d.
$$

Simultaneous rotations act by conjugation, so these are invariant spaces or quotients. Write $V_s$ for the spin-$s$ module of dimension $2s+1$, and $M(n,d,s)$ for its multiplicity in $L_d$. Equivalently this is the associated-graded dimension on $\mathrm{Hom}_{SO(3)}(V_s,B_n)$, by complete reducibility. Depth zero is included. The residual ladder starts at depth one.

**Theorem A.** For $0\le d\le n-1$ and $s\ge0$ integral put $m=n-d$. If $m=1$, then $M(n,d,s)=[s=n]$. For $m\ge2$ set

$$
W_m(r,L)=
\frac{r+1}{a+1}
\binom{m-1+a}{a}\binom{m-2+b}{b},
\quad a=(L+r)/2,\quad b=(L-r)/2.
$$

Use zero whenever $r,a,b$ are not all nonnegative integers. Then

$$
\boxed{M(n,d,s)=\sum_{j=0}^{\min(m-2,d)}
\binom{m-2}{j}\Big(W_m(s,d-j)+W_m(s-1,d-j)\Big).}
$$

This specifies the remaining kernel at every depth by summing over later layers. The same through-depth filtration results if the two exterior slots of [Note 05](https://github.com/residual-chart-lab/free-number-core/blob/fb42c1fb7111c5558d56ab8b7cf346f965ffbaca/notes/05-general-probe-depth-profile.md) are included. Exterior factors multiply a shorter response on the left or right, and the internal tests are a subset of all tests.

**Theorem B.** For each $I$ of size $d$, let $L_I$ denote the subspace of $L_d$ annihilated by every $R_J$ with $|J|=d$ and $J\ne I$. Each map here is well defined on the quotient. Then

$$
L_d=\bigoplus_{|I|=d}L_I .
$$

Join positions $i,i+1$ precisely when $i\in I$. The connected components, including singletons, have ordered lengths $\ell_1,\dots,\ell_m$. For $m\ge2$ the complexified module has type

$$
L_I^{\mathbb C}\simeq
V_{\ell_1-1/2}\otimes
\left(\bigotimes_{j=2}^{m-1} V_{\ell_j-1}\right)
\otimes V_{\ell_m-1/2}.
$$

Here factors are written in $SU(2)$ notation. The two half-integral factors together descend to $SO(3)$. For $m=1$ the answer is just $V_n$. The support spaces are intrinsic to the labelled maps. No canonical identification of individual copies within a multiplicity space is asserted.

## 2. What a set of allowed gaps measures

Work over $\mathbb C$. The usual quaternion units can be sent to $\mathrm i H,E-F,\mathrm i(E+F)$ with

$$
E=e_{12},\qquad H=e_{11}-e_{22},\qquad F=e_{21}.
$$

They obey the quaternion relations and, with the identity, span the matrix algebra $A=M_2(\mathbb C)$. Thus $V_{\mathbb C}$ is its traceless subspace. All kernel calculations commute with extension of scalars.

Cut the word **at** $I$ and multiply each uninterrupted block in reverse order. Let $P_I$ be the tensor of those block products, ordered from the original first block to the last. This is a different partition from the joined components of Theorem B.

**Lemma 1.** $\ker P_I=N_I^{\mathbb C}$, and its rank is the product over cut blocks of 3 for a singleton and 4 otherwise.

*Proof.* Knowing $R_J$ for every $J\subseteq I$ is equivalent, by multilinearity and $A=\mathbb C1\oplus V_{\mathbb C}$, to knowing the response with arbitrary matrices in the allowed slots. With block products $B_1,\dots,B_k$, take a matrix unit $e_{b_{j+1},a_j}$ between $B_{j+1}$ and $B_j$. The $(a_k,b_1)$ entry of the resulting product is

$$
\prod_{j=1}^k(B_j)_{a_j b_j}.
$$

All tensor coordinates of $P_I$ are therefore recovered linearly, including on sums of words. The converse is immediate. A single letter spans the traceless matrices. Products of two span all matrices since $H^2=1$ and products give $E,F,EF$. Multiplying by further copies of the invertible $H$ preserves surjectivity. Tensoring the block maps gives the rank. □

The subsets matter. At length four the single support $I=\{2\}$ has $\mathrm{rank}\,P_I=16$, whereas $R_{\{2\}}$ alone has target dimension 12.

## 3. A simultaneous basis

Order words lexicographically with $E>H>F$. For a word $w$ mark a gap exactly when its left letter is $E$ **or** its right letter is $F$. Call the set $D(w)$. The marked pairs are $EE,EH,EF,HF,FF$. The rule indexes a new basis, not the raw elementary tensors.

Join precisely the marked gaps. A joined component of length $k$ has form $E^aH^bF^c$ with $b=0$ or $1$ and $a+b+c=k$. Superscripts here mean repetitions in the word. Set

$$
N(t)=E+tH-t^2F,\qquad
b(E^aH^bF^c)=(-1)^c[t^{b+2c}]N(t)^{\otimes k}.
$$

Concatenate these tensors over the components to obtain $b_w$.

**Lemma 2.** The $b_w$ form a unitriangular weight basis. In every allowed set $I$,

$$
N_I^{\mathbb C}=\mathrm{span}\{b_w:D(w)\not\subseteq I\}.
$$

*Proof.* For any coefficient $[t^r]$ assign costs $0,1,2$ to $E,H,F$. The lexicographically largest word of cost $r$ has all possible E's first, then at most one H, then F's. Its sign is $(-1)^c$. Thus the leading word of $b_w$ is $w$ with coefficient one. For the diagonal torus with spin weights $1,0,-1$, all terms of that coefficient have weight $k-r$. Consequently $b_w$ has weight $\#E-\#F$.

The matrix $N(t)$ squares to zero. Multiplying either adjacent pair inside a joined component kills its tensor coefficient, because that pair is the same $N(t)$ twice before coefficients are taken. If a marked gap is left uncut, $P_I b_w=0$.

Conversely, the possible surviving indices are exactly the words with no marks inside any cut block. A block of length one admits three letters. In length $k\ge2$ an unmarked word must be one of

$$
H^k,\quad FH^{k-1},\quad H^{k-1}E,\quad FH^{k-2}E.
$$

The number of candidates equals the rank in Lemma 1. All other basis vectors are already in the kernel, hence the candidate images are independent. This proves the formula, simultaneously for all $I$. □

## 4. First appearances, down to positions

Intersect Lemma 2 over $|I|\le d$. Because the basis is shared one gets

$$
F_d^{\mathbb C}=\mathrm{span}\{b_w:|D(w)|>d\}.
$$

In particular $F_{n-1}=0$. In $L_d^{\mathbb C}$ the basis classes have exactly $d$ marks. Only the group with $D(w)=I$ can respond on $I$, and it responds injectively because all smaller responses vanish there. This proves the intrinsic direct sum in Theorem B. The complex basis itself need not be rotation invariant. The spaces are invariant by their kernel definitions.

For a fixed $I$ a joined component of length $\ell$ admits one word of each weight $-\ell,\dots,\ell$. At an unmarked boundary the last letter of the left component cannot be E, excluding its largest weight. The first letter of the right component cannot be F, excluding its lowest weight. These restrictions act independently on the two sides. Write $\chi_j(z)=\sum_{h=-j}^j z^h$ in unit steps. The first component contributes $z^{-1/2}\chi_{\ell_1-1/2}$, the last $z^{1/2}\chi_{\ell_m-1/2}$, and each interior component $\chi_{\ell_j-1}$. The shifts cancel. For one component every weight remains. This proves Theorem B by characters.

We use only the usual spin rule here. In integer spin $s$ the torus weights $-s,\ldots,s$ occur once each. Thus the difference of the coefficients at $s$ and $s+1$ counts spin $s$. All integer spins admit their real forms as symmetric traceless tensors. Equivalently, the half-spin notation above can be discarded by replacing the two end factors by the sum of integer spins from $|\ell_1-\ell_m|$ through $\ell_1+\ell_m-1$.

## 5. The closed sum

For $m\ge2$ let $u$ count marks, so a component of length $j+1$ has cost $j$. Write $D=(1-uz)(1-u/z)$. Summing the character of each possible length gives

$$
\sum_{j\ge0}\chi_{j+1/2}(z)u^j=\frac{z^{1/2}+z^{-1/2}}D,\qquad
\sum_{j\ge0}\chi_j(z)u^j=\frac{1+u}D.
$$

Each ordered composition of $n$ into $m=n-d$ positive parts occurs for exactly one $I$. Multiplication therefore gives

$$
\chi(L_d)=[u^d]\frac{(2+z+z^{-1})(1+u)^{m-2}}{(1-uz)^m(1-u/z)^m}.
$$

Let $h_r=[u^L z^r]D^{-m}$. It equals $\binom{m-1+a}a\binom{m-1+b}b$ for nonnegative integral $a,b$ as in Theorem A, and zero otherwise. For $r\ge0$, subtracting $h_{r+2}$ gives exactly $W_m(r,L)$. Indeed for admissible $a,b$ the subtracted fraction is $b(m+a)/((a+1)(m-1+b))$, including the case $b=0$. Taking adjacent weight differences after multiplying by $2+z+z^{-1}$ gives

$$
(h_s-h_{s+2})+(h_{s-1}-h_{s+1}).
$$

The second term vanishes at $s=0$ by symmetry. Expand $(1+u)^{m-2}$ to obtain Theorem A. For $m=1$ the sole all-marked component already gave $V_n$. □

### Consequences

1. The top spin possible at depth $d$ is $d+1$, with multiplicity $\binom{n-1}{d}$, one from each support. At the last depth the module is $V_n$ alone. Its unique copy in $B_n$ is the symmetric trace-free part. This recovers the last-survivor statement for $n\ge2$. The scalar $(-2)^{n-1}$ of [Note 06](https://github.com/residual-chart-lab/free-number-core/blob/fb42c1fb7111c5558d56ab8b7cf346f965ffbaca/notes/06-general-vertical-response-theorem.md) concerns a normalized response on that copy, not a multiplicity. [The real splitting](REAL.md) gives its extension to first responses at every depth.
2. For $m\ge2$, every spin $1,\ldots,d+1$ occurs by the $j=0$ term of Theorem A. Spin zero occurs if $d$ is even, or if $d$ is odd and $m\ge3$ (use $j=1$). The sole missing low spin before the last layer is therefore $s=0$ at $d=n-2$ for odd $n$.
3. For $m\ge2$, evaluation at $z=1$ gives
$$
\dim L_d=4\sum_{j=0}^{\min(d,m-2)}
\binom{m-2}j\binom{2m+d-j-1}{d-j}.
$$
For $m=1$ the dimension is $2n+1$. In particular cumulative depth one has dimension $12n-16$ for $n\ge3$.
4. A single generating function encodes all grades. Put $X=1+z+z^{-1}$. Appending E, H, F to a word ending in E or in another letter gives transition matrix
$$
T=\begin{pmatrix}uz&u(1+z^{-1})\\z&1+uz^{-1}\end{pmatrix}.
$$
Start with $(z,1+z^{-1})$, then sum both terminal coordinates. Geometric summation gives
$$
\sum_{n\ge1}\sum_{d=0}^{n-1} x^nu^d\chi(L_d)=
\frac{Xx+(1-u)x^2}{1-(1-u+uX)x-u(1-u)x^2}.
$$
At $u=1$ this becomes $Xx/(1-Xx)$, recovering all tensor powers.

## 6. Two distinctions about exact tests

**All placements at one exact depth.** For $0\le d\le n-1$ the joint kernel for all internal supports of size exactly $d$ equals $F_d$. Here is a separate argument. The right-end decoder

$$
A\otimes V_{\mathbb C}\to\mathrm{Hom}(V_{\mathbb C},A),\qquad
B\otimes a\mapsto(x\mapsto Bxa)
$$

is invertible. Write an input as three matrices $B_H,B_E,B_F$. Vanishing on $x=E,F,H$ implies respectively $-B_HE+B_F e_{11}=0$, $B_HF+B_E e_{22}=0$, $B_H+B_EE-B_FF=0$. Comparing columns in the first two equations kills both columns of $B_H$, column one of $B_F$ and column two of $B_E$. The last equation kills the rest. Dimensions agree.

If $r$ is the first missing gap of a support, add it. With later probes fixed, the first $r$ gaps are now consecutive. Apply the decoder in $x_1,\ldots,x_r$ successively to separate the first $r$ letters from the remaining product. Then contract back with the identity at $r$. This recovers the old response linearly. Continue until size $d$. Recovery here uses that specific extension at each step, not an arbitrary superset. This statement about **all placements** does not erase the single-support warning in Lemma 1.

**An individual input.** Expand a tensor over the simultaneous basis. Its first depth is the minimum number of marks among nonzero coefficients. For the zero tensor use infinity. More generally the inclusion-minimal nonzero probe supports are exactly the inclusion-minimal mark sets occurring in that expansion. This follows from Lemma 2 for each $I$. The adapted basis depends on a frame, but these minimal sets are intrinsic. A raw elementary word need not have first depth equal to its mark count. [jump.py](jump.py) uses exact triangular elimination, which need not be efficient for long dense inputs.

## 7. Scope and comparison

[Depth-Generated Geometry, checkpoint §7.1](https://github.com/residual-chart-lab/free-number-core/blob/fb42c1fb7111c5558d56ab8b7cf346f965ffbaca/research/depth-generated-geometry/notes/00-checkpoint-through-note12.md) already records general depth one and the terminal boundary. The contribution here is the intervening multiplicity formula and the joint basis across all supports. It makes no claim about a local higher differential, a unique splitting of equivalent spin copies, or priority over the literature.

[verify.py](verify.py) compares three calculations, including direct integer elimination of the original profiles in a complex matrix basis. For each fixed depth it adds supports successively, comparing rank gains with Theorem B. The proof above, rather than tests in one addition order, establishes directness for all supports. See [the data](tables.json). A second proof by polynomial rows is in [DUAL.md](DUAL.md).
