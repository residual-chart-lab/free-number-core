# A second derivation by polynomial rows

[Aki Ladder](README.md) · [Theorem B](THEOREM.md) · 2026-12-29

We recover the position-dependent modules without using the triangular input basis or rank calculation of the main proof. The only shared preliminaries are the definitions and the complex matrix realization.

## 1. Dual coordinates

Set $J_0=\begin{pmatrix}0&1\\-1&0\end{pmatrix}$, $v_i=(x_i,y_i)^t$, and $X_i=v_i v_i^tJ_0$. The traceless matrix $X_i$ has coordinates $x_i^2,-x_i y_i,-y_i^2$ in the ordered basis $E,H,F$. Evaluating a linear form on $X_i$ identifies $V_{\mathbb C}^*$ with all homogeneous binary quadratics. This identification is equivariant since $g^tJ_0g=J_0$ for $g\in SL_2$. Thus $B_n^{\mathbb C\,*}$ is the space of polynomials of degree two in each pair $(x_i,y_i)$ separately.

Put $\Delta_i=x_i y_{i+1}-y_i x_{i+1}$ and let $W_I$ be the span of all rows of all $R_J$ for $J\subseteq I$. In the above coordinates,

$$
W_I=\left(\prod_{i\notin I}\Delta_i\right)
\cdot \mathbb C[x_1,y_1,\ldots,x_n,y_n]_{\mathbf r},\qquad
r_i=2-\#\{\text{gaps outside } I \text{ incident to } i\}.
$$

Indeed, the reversed product becomes $v_n v_1^tJ_0$ times the product of the scalar links $v_{i+1}^tJ_0 p_i v_i$. Every unprobed link equals $-\Delta_i$. At an allowed link we can vary $p_i$ over all matrices by linear combination of identity and traceless alternatives. This gives all bilinear forms at that link. The outer entries give the two free end factors. Choosing individual coordinate factors at each incidence produces every monomial of the indicated residual degrees. For $n=1$ both end factors are at the same vertex, and their products span the quadratics.

## 2. Simultaneous straightening

Use lexicographic order $x_1>y_1>x_2>y_2>\cdots$. Each $\Delta_i$ has leading monomial $p'_i=x_i y_{i+1}$. These monomials have disjoint sets of variables, even at consecutive gaps. For a monomial $M$ of multidegree $(2,\ldots,2)$ define

$$
A(M)=\{i:p'_i\nmid M\},\qquad
B_M=M\prod_{i\notin A(M)}\frac{\Delta_i}{p'_i}.
$$

This is a polynomial with leading monomial $M$, so the $B_M$ form a basis. Exactly those with $A(M)\subseteq I$ span $W_I$. They belong to it by divisibility and their number is its dimension, since division of the leading monomials by $\prod_{i\notin I}p'_i$ bijects them with residual monomials of multidegree $\mathbf r$.

In particular the row spaces through depth $d$ have basis indices $|A(M)|\le d$. Their quotient by the preceding row space is dual to the input grade $L_d^{\mathbb C}$ and splits by $A(M)=I$. The summand for $I$ is

$$
W_I\big/\sum_{J\subsetneq I}W_J.
$$

Each such quotient maps naturally into the full row grade because the common basis computes the intersection with all lower rows. This proves independence there. Orthogonality under the natural input–row pairing identifies its dual with the summand annihilated by all other placements of size $d$.

## 3. Why only the ends carry half-spins

Divide out the common brackets outside $I$. Restrict the residual polynomial to the diagonal within each component obtained by joining $I$, with independent pairs of variables for distinct components. A proper subset has an extra bracket internal to a component, which vanishes. Hence this equivariant map descends to the quotient.

For $A(M)=I$, after division the surviving representatives are plain residual monomials containing no $x_i y_{i+1}$ for $i\in I$. Inside one component of length at least two all residual degrees are positive. Once an $x$ occurs at a vertex, the next vertex must consist entirely of $x$'s, and so on. Consequently for each total exponent of $x$ there is exactly one such monomial, obtained by filling from the right. A singleton satisfies the same conclusion even at degree zero. Their diagonal restrictions form a full monomial basis.

The sum of residual degrees on a component of length $\ell$ is $2(\ell-1)+e$, where $e$ counts ambient endpoints in it with multiplicity. Each joined link contributes two and each ambient end contributes one. We have obtained the tensor product of binary forms of these degrees. Degree $k$ has spin $k/2$ by its weights. The dual has the same type. With one component we get spin $n$. With at least two components the end spins are $\ell-1/2$ and the inner spins $\ell-1$, proving Theorem B and hence the same closed sum. □
