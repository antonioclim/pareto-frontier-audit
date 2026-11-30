# Mathematical specification

The audit concerns labelled observations in a finite ordinal product space. Distinct original vectors, original rows and projected vectors are counted separately.

## 1. Model

Let $X=(x_1,\ldots,x_n)$ be the labelled observations, with $x_i\in\prod_{j=1}^m\{1,\ldots,K_j\}$ and $K_j\ge 2$. Directions are fixed before the audit so that higher indices are preferred in the declared screen. Ordinal positions are not cardinal measurements.

The boundary universe is

$$
U=\bigcup_{j=1}^{m}U_j,\qquad U_j=\{(j,c):1\le c<K_j\},\qquad M=|U|.
$$

One deletion set $D\subseteq U$ applies to every observation. It induces the adjacent-category quotient

$$
q_{D,j}(x)=1+\sum_{c=1}^{x-1}\mathbf{1}\{(j,c)\notin D\}.
$$

The identity map corresponds to $D=\varnothing$. The admissible family $\mathcal A$ is nonempty and downward closed: if $D\in\mathcal A$ and $E\subseteq D$, then $E\in\mathcal A$. In the implementation,

$$
\mathcal A=\{D\subseteq U:D\cap P=\varnothing,\ |D\cap U_j|\le K_j-r_j\ \forall j\},
$$

where $P$ is the set of protected cuts and $2\le r_j\le K_j$ is the minimum retained category count. Counts refer to declared categories, not necessarily occupied ones. Costs are positive and additive: $w(D)=\sum_{e\in D}w_e$, $w_e>0$. The code uses positive bounded integer costs. Prescribing exactly a fixed retained category count generally gives a different, non-downward-closed family.

Strict Pareto dominance, denoted $a\succ_P b$, requires $a_j\ge b_j$ for every $j$ and at least one strict inequality. Let $F(D)$ contain the original row identities whose projections are undominated. If projected vectors tie at a maximal value, all their original row identities are members.

## 2. Dominance as a cut-set condition

**Lemma 1.** Define the losing and gaining cuts of challenger $a$ relative to target $b$:

$$
L(a,b)=\{(j,c):a_j\le c<b_j\},\qquad
G(a,b)=\{(j,c):b_j\le c<a_j\}.
$$

Then

$$
q_D(a)\succ_P q_D(b)\quad\Longleftrightarrow\quad L(a,b)\subseteq D\ \land\ G(a,b)\nsubseteq D.
$$

*Proof.* A losing coordinate ceases to lose exactly when all cuts separating its two values are deleted. A winning coordinate remains strictly greater exactly when at least one of its separating cuts survives. The two sets are disjoint, and the quotient cannot reverse a coordinate ordering. ∎

## 3. Minimum exit certificate

**Theorem 1.** Let $E_{\mathrm{out}}(b)=\min\{w(D):D\in\mathcal A,\ b\notin F(D)\}$, where an empty minimum is infinity. The minimum cost of creating strict dominance by $a$ over $b$ is

$$
C(a,b)=\begin{cases}
w(L(a,b)),&G(a,b)\ne\varnothing,\ L(a,b)\in\mathcal A,\\
+\infty,&\text{otherwise}.
\end{cases}
\qquad E_{\mathrm{out}}(b)=\min_{a\in X}C(a,b).
$$

*Proof.* By Lemma 1 any witness must contain $L(a,b)$, and a gain must survive. Downward closure implies that the loss set itself must be admissible. Choosing exactly that set preserves every gain because losses and gains are disjoint. It has minimum cost by positivity. Minimising over challengers proves the result. ∎

The pairwise minimum deletion set is unique when finite. The minimising challenger need not be unique. An initially dominated observation has exit cost zero; for an initially maximal observation with finite exit cost, the witness consists of a challenger and its loss intervals.

## 4. Minimum single-entry certificate

**Theorem 2.** Let $E_{\mathrm{in}}(b)=\min\{w(D):D\in\mathcal A,\ b\in F(D)\}$. Define

$$
D_b=\bigcup_{a\succ_P b}G(a,b).
$$

Then

$$
E_{\mathrm{in}}(b)=\begin{cases}w(D_b),&D_b\in\mathcal A,\\+\infty,&\text{otherwise}.\end{cases}
$$

*Proof.* Every original strict dominator has an empty loss set. To prevent its dominance, Lemma 1 requires all its gains to be deleted. Thus any feasible entry set contains $D_b$. On axis $j$, every cut in $D_b$ is at or above $b_j$, whereas every losing cut of a challenger relative to $b$ is strictly below $b_j$. Deleting exactly $D_b$ cannot enable a previously incomparable or inferior challenger to dominate. Original strict dominators become tied and originally identical profiles remain tied. Therefore $D_b$ is sufficient. If it is inadmissible, downward closure rules out any feasible superset. Otherwise it is the inclusion-least feasible set and the unique positive-cost minimum. ∎

Equivalently, with $h_j(b)=\max(\{b_j\}\cup\{a_j:a\succ_P b\})$, the certificate consists of intervals $b_j\le c<h_j(b)$. A scan of the original dominators determines the endpoints. Initially maximal observations have entry cost zero. Arbitrary supersets of a feasible entry certificate need not preserve membership.

## 5. Maximal-challenger reduction

**Lemma 2.** Let $S$ be the set of distinct original maximal vectors. Every projected dominance test can restrict challengers to $S$, but cannot restrict targets to $S$.

*Proof.* By finiteness every original vector $a$ has a maximal weak dominator $s\in S$. The quotient is weakly increasing. If $q_D(a)\succ_P q_D(b)$, then $q_D(s)\succ_P q_D(b)$. Conversely every member of $S$ is an original vector. ∎

The same argument preserves the interval maxima over original strict dominators. A projected maximal vector has an original maximal representative, while originally dominated rows may join it by ties. Original-maximal pruning is also used in grid-resistance research; it is not a separate novelty claim here.

## 6. Budget envelope

**Corollary 1.** For a finite nonnegative budget $B$, let $\mathcal A_B=\{D\in\mathcal A:w(D)\le B\}$. Then

$$
N(B)=\bigcap_{D\in\mathcal A_B}F(D)=\{b:E_{\mathrm{out}}(b)>B\},
$$

$$
Q(B)=\bigcup_{D\in\mathcal A_B}F(D)=\{b:E_{\mathrm{in}}(b)\le B\}.
$$

*Proof.* The minima and their witnesses establish the two membership equivalences directly. ∎

Every realised frontier lies between $N(B)$ and $Q(B)$. The necessary set shrinks and the possible set grows with budget. Membership along an individual chain of deletion sets need not be monotone. The envelope is not a distribution, confidence interval, extremal cardinality or necessarily an attainable frontier.

## 7. Joint inclusion

**Theorem 3.** For nonempty targets $T\subseteq X$, joint membership $T\subseteq F(D)$ is equivalent to satisfying every grouped implication

$$
L(a,b)\subseteq D\Longrightarrow G(a,b)\subseteq D,
\qquad b\in T,\ a\in S.
$$

Define the operator

$$
H_T(D)=D\cup\bigcup_{b\in T,\ a\in S:\ L(a,b)\subseteq D}G(a,b).
$$

The least fixed point $D_T=\operatorname{lfp}(H_T)$, obtained from the empty set, is the inclusion-least set satisfying the membership conditions. Joint inclusion is feasible exactly when $D_T\in\mathcal A$. If feasible, its cost is the unique minimum; under a budget, additionally require $w(D_T)\le B$.

*Proof.* Lemmas 1 and 2 yield the implications. The operator is monotone and inflationary on the finite Boolean lattice. Iteration from the empty set terminates after at most $M$ strict increases. Every satisfying set contains each iterate by induction, hence contains the least fixed point. The fixed point satisfies every implication. Downward closure makes a violated admissibility constraint in that point decisive for infeasibility. Positive costs establish optimality and uniqueness when it is admissible. ∎

Each grouped implication can be expanded into definite Horn clauses. Standard Horn forward chaining implements the closure; the reduction concerns this particular Pareto membership problem. For a singleton, the least closure is the certificate of Theorem 2. The closure depends on membership constraints, not on the weights; its feasibility and cost depend on the declared policy. Joint exclusion and optimisation of attainable frontier size are not covered by this result.

## 8. Implementation and complexity

For $u$ distinct original profiles, $f=|S|$ and $m$ criteria:

| Stage | Operation bound |
| --- | --- |
| Reference skyline | $O(u^2m)$ |
| All individual exits after the skyline | $O(f^2m)$ |
| All individual entries after the skyline | $O((u-f)fm)$ |
| Combined audit after the skyline | $O(ufm)$ |
| Construction of rules for $t$ targets | $O(tf(m+M))$ in the worst case |
| Forward chaining | $O(M+I+R)$, with $R$ rules and $I$ total premise/consequent incidences |

The interval bounds assume per-axis prefix costs and protected-cut counts. Define $W_j(c)=\sum_{s=1}^c w_{j,s}$ and $P_j(c)=\sum_{s=1}^c\mathbf 1\{(j,s)\in P\}$, both zero at $c=0$. For $l<h$, an interval of cuts from $l$ through $h-1$ costs $W_j(h-1)-W_j(l-1)$; it is admissible on the axis if $h-l\le K_j-r_j$ and $P_j(h-1)-P_j(l-1)=0$. For the explicit family, each axis can be checked separately. A general admissibility oracle may have a different cost.

The implementation uses rectangular prefix arrays of size $m\max_j K_j$; a ragged representation could use $O(M+m)$ storage instead. Distinct-profile preparation also stores the original-row inverse map and multiplicities. Explicitly emitting all certificates may require $O(uM)$ additional storage. The rule incidence bound is $I=O(tfM)$ in the worst case. The queue index and counters require $O(M+I+R)$ storage after rule construction. No general bit-complexity or worst-case memory claim for arbitrary admissibility oracles is made.

### Individual audit

```text
V, inverse, multiplicities = distinct_profiles(X)
S = original_maximal_profiles(V)
for each b in V:
    if b in S:
        entry[b] = 0
        exit[b] = infinity
        for each a in S with a nonempty gain set relative to b:
            L = loss intervals of a relative to b
            if admissible(L) and cost(L) < exit[b]:
                exit[b] = cost(L)
                challenger[b] = a
    else:
        exit[b] = 0
        h = b
        for each a in S weakly dominating b:
            h = componentwise_max(h, a)
        D = intervals from b to h
        entry[b] = cost(D) if admissible(D) else infinity
```

### Least Horn closure

```text
rules = [(L(a,b), G(a,b)) for b in T for a in S]
remaining[i] = size(premise[i])
index[e] = rules containing e in their premises
D = empty; queue = empty; trace = empty
fire(i):
    for e in consequent[i]:
        if e not in D:
            add e to D; enqueue e; record (e,i)
for i with empty premise: fire(i)
while queue is nonempty:
    e = dequeue()
    for i in index[e]:
        remaining[i] -= 1
        if remaining[i] == 0: fire(i)
return D, trace
```

Each premise counter decreases once per incidence and each rule fires once. A trace verifier starts from the empty set and checks that each new cut is forced by a rule whose premise is already contained. It then checks the fixed point, admissibility and, for a finite feasible witness, direct projected membership. A witness certifies feasibility; the necessity argument and least-closure property establish minimality. The implementation includes both indexed and repeated-scan closure routines.

## 9. Constructed counterexamples

All axes maximise the category indices, all costs are one and at least two declared categories must remain per axis.

| Case | Construction | Consequence |
| --- | --- | --- |
| A: Non-monotone membership | Domains (3,3), rows (2,1), (1,2); delete cut (1,1), then (2,1) | The first row leaves and then re-enters the frontier by a tie. |
| B: Incompatible individual certificates | Domains (3,3); rows (2,3), (3,2), (1,3), (2,2); targets the last two | Entry costs 1 and 2; jointly both first-axis cuts would have to be deleted. |
| C: Further closure is necessary | Domains (4,4,4); b=(3,2,3), a=(2,3,3), c=(2,1,4), d=(3,1,4); targets b,c | Removing first-axis cut 2 suffices for c but enables a to dominate b; second-axis cut 2 is also forced. The union cost is 1, joint cost 2. |
| D: Downward closure matters | Domains (4,4); a=(3,1), b=(2,2); family consists of the identity and {first-axis cut 1, second-axis cut 1} | The latter map creates dominance, although the minimal loss set alone is not admissible. The exit formula does not apply. |

The implementation's cut identifiers are zero-based; axis numbers in the table are one-based. The examples are mathematical constructions rather than empirical observations.

## 10. Scope

Strictly increasing relabelling that preserves category identities, order, directions, weights and protections leaves the audit unchanged. Changing the declared domain, inserting unused categories or changing protected thresholds alters the problem. Coarsening is distinct from measurement-error perturbation, imputation, sampling, criterion selection and arbitrary nonmonotone recoding. One transformation must apply globally. Exactness follows from the stated proofs under the declared assumptions; finite tests complement those proofs rather than providing mechanised verification.

## Related methods

- Ciaccia, P., and Martinenghi, D. (2024). Directional queries: Making top-k queries more effective in discovering relevant results. [DOI: 10.1145/3698807](https://doi.org/10.1145/3698807).
- Martinenghi, D. (2025). Parallelizing the computation of grid resistance to measure the strength of skyline tuples. [DOI: 10.3390/a18010029](https://doi.org/10.3390/a18010029).
- Dowling, W. F., and Gallier, J. H. (1984). Linear-time algorithms for testing the satisfiability of propositional Horn formulae. [DOI: 10.1016/0743-1066(84)90014-1](https://doi.org/10.1016/0743-1066(84)90014-1).
