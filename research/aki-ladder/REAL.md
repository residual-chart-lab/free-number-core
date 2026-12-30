# The real splitting and the response on every rung

[Aki Ladder](README.md) · [Main proof](THEOREM.md) · 2026-12-29

The earliest coefficient in the project can be recovered on each individual support. We give a specific normalization and a real, rotation-equivariant choice of representatives. We use the notation and Lemma 2 of the main proof.

## 1. Where each support lives before taking a quotient

Write $\mu_i$ for replacement of the adjacent letters $a_i,a_{i+1}$ by $a_{i+1}a_i\in\mathbb H$ while leaving **every other letter separate**. For $I\subseteq G$ put

$$
Q_I=\bigcap_{i\in I}\ker\mu_i,\qquad Q_\varnothing=B_n .
$$

There are two descriptions of the same subspace. For the components of lengths $\ell_1,\dots,\ell_m$ obtained by joining the gaps of $I$,

$$
Q_I=\bigotimes_{j=1}^{m} S^{\ell_j}_0V,\qquad
Q_I^{\mathbb C}=\mathrm{span}\{b_w:D(w)\supseteq I\}.
$$

Indeed, the scalar part of the adjacent product is minus the trace. The vector part is, up to sign, the cross product, an isomorphism on the alternating square. Vanishing requires symmetry and zero trace at that pair. Adjacent transpositions generate all permutations in a connected component, hence all its pair traces vanish. This gives the first description. For the second, $\mu_i$ has the kernel of $P_{G\setminus\{i\}}$ since all remaining singleton letters embed into the matrix algebra. Apply Lemma 2 and intersect coordinate subspaces. In particular,

$$
F_{d-1}=\sum_{|I|=d}Q_I,\qquad
Q_I\cap F_d=\sum_{i\notin I}Q_{I\cup\{i\}}\quad (|I|=d).
$$

These identities follow by taking the union of the corresponding basis indices and descending to the real spaces. They imply

$$
L_I\simeq Q_I\Big/\sum_{i\notin I}Q_{I\cup\{i\}} .
$$

Use the real tensor product of the ordinary Euclidean metrics on $V$ and set

$$
U_I=Q_I\cap\left(\sum_{i\notin I}Q_{I\cup\{i\}}\right)^{\perp}.
$$

The map $U_I\to L_I$ is a rotation-equivariant isomorphism. Consequently

$$
B_n=\bigoplus_{I\subseteq G}U_I,\qquad
F_d=\bigoplus_{|I|>d}U_I .
$$

For the direct sum, first project a putative relation to the least depth occurring and use the support decomposition there. Repeat on deeper grades. Surjectivity follows from the graded dimensions. This construction fixes representatives given the metric. It does not assert mutual orthogonality for incomparable supports or split repeated copies of the same spin inside a support.

## 2. The leading map with its sign

For $S\in S^\ell_0 V$ write $C_S$ for the contraction with the $\ell-1$ probes on its component, leaving one vector. At $\ell=1$ the contraction is that letter. For a simple tensor in $Q_I$ define a multilinear output

$$
K_I(S_1\otimes\cdots\otimes S_m)
= C_{S_m}(\mathbf x_m)\cdots C_{S_1}(\mathbf x_1)
$$

using reversed quaternion multiplication across components. Extend linearly. Then for $|I|=d$,

$$
\boxed{R_I|_{Q_I}=(-2)^d K_I,\qquad
\ker(K_I|_{Q_I})=\sum_{i\notin I}Q_{I\cup\{i\}}.}
$$

Thus $K_I$ is injective on $U_I$, and every other test of depth at most $d$ is zero there. For an arbitrary tensor with no response below $d$, the depth-$d$ response on $I$ comes entirely from its $U_I$ component.

*Proof.* For three imaginary vectors quaternion multiplication gives

$$
v x u=-\langle v,x\rangle u-\langle x,u\rangle v+
\langle v,u\rangle x-\langle v\times x,u\rangle .
$$

In a symmetric trace-free two-index slice, the alternating scalar and the trace term vanish on summation. The other two terms coincide and give $-2$ times contraction. Each contraction leaves the remaining tensor symmetric and trace-free. Iterating inside each component gives a factor $(-2)^{\ell_j-1}$, including one for a singleton. Multiplication across the unprobed boundaries gives the product displayed above, with exponent $\sum_j(\ell_j-1)=d$. For $T\in Q_I$, missing even one gap of $I$ kills the response by $\mu_iT=0$. Hence vanishing on $I$ as well is equivalent to membership in $F_d$. Apply the first section. □

For $I=G$ this is precisely [Free Numbers, Note 06](https://github.com/residual-chart-lab/free-number-core/blob/fb42c1fb7111c5558d56ab8b7cf346f965ffbaca/notes/06-general-vertical-response-theorem.md). The scalar multiplies a *specified map*. It is neither the number of copies nor an operator norm. For a strict superset of $I$, extra probes need separate treatment.

## 3. A four-term witness at length five

Use the word notation for tensor products and let $S=i\otimes i-j\otimes j$. Then

$$
T=S\otimes k\otimes S=iikii-iikjj-jjkii+jjkjj,\qquad I=\{1,4\}.
$$

Both outer pairs are symmetric and trace-free. Any test missing either end is zero. At the two ends take $x_1=x_4=i$. Since $C_S(i)=i$,

$$
R_{\{1,4\}}(T)(i,i)=4\,i k i=4k\ne 0.
$$

This proves that the first depth is two and the unique inclusion-minimal support is $\{1,4\}$. No bound on the running time of conversion of a general input is implied.
