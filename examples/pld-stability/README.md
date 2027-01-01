# One persistent loop, two different pixel values

**Xamit Kadirbekov and Daniyal Kadirbekov · GERO Mathematics · 1 January 2027**
AI-assisted mathematical analysis and formalization in Lean 4.

We examine [Jung, Kang and Park, arXiv:2512.05463v2](https://arxiv.org/abs/2512.05463v2), [equation (2)](https://arxiv.org/pdf/2512.05463v2#page=6), Theorem 4.1 and Appendix A.4. The paper uses spectral information to enrich topological data. Its stability bound charges for moving points. What happens when only their amplitudes change?

## A four-vertex test in degree one

All simplices have unit weight. At time 0 start with the boundary of triangle 012 and isolated vertex 3. At time 1 take all faces of the maximal simplices in one of these rows.

| Filtration | Maximal simplices at 1 | Eigenvalues of the persistent 1-Laplacian | Trace |
|---|---|---|---:|
| A | 012, 03 | 3, 3, 3 | 9 |
| B | 013, 023, 123 | 1, 3, 3 | 7 |

In each case one loop is born at 0 and dies at 1. In the paper's notation the only point of each degree-one support is u = (0,1). In the edge order 01,02,12 write v = (1,−1,1)ᵀ. The down term is 3I − vvᵀ. In A the chain 012 has boundary v and squared norm 1. In B the chains whose boundaries avoid the new edges are multiples of 013 − 023 + 123. Its boundary is v and its squared norm is 3. The up terms are therefore vvᵀ and vvᵀ/3. The factor of three follows from the induced inner product in §2.1.

Take the bounded similarity-invariant signature s(T) = min(10,max(0,tr T)). Use g(t) = t²/(1+t²) and f(x,y) = g(y)g(y−x). This smooth weight vanishes on both the horizontal axis and the diagonal. It is between zero and one. Its Euclidean Lipschitz constant is at most √5. At u the coordinate change M leaves the point fixed and f(u)=1/4.

Use σ=1 and a single pixel [−1,1] × [0,2]. Its Gaussian mass m is at least 1/6, since the density is at least 1/24 throughout the square. The two pixel values are 9m/4 and 7m/4. Their absolute difference is m/2 ≈ 0.23303247 in all three pixel norms.

* **Matching coordinates.** In (2), if u is a birth–death pair, W₁=0. No finite coefficient times that cost can control the difference.
* **Matching triples.** Page 6 also uses the graph of the signature. Suppose the cost instead uses the maximum norm on (birth,death,amplitude). Scale the same bounded signature on both sides by 1/10000. The direct match costs δ=2/10000. The left side is mδ/4 ≥ δ/24. The theorem's right side is at most (9/10000)(5+√(10/π))δ < 0.0063δ. This tests the stated coefficient even under this alternative interpretation. A different coefficient for an augmented metric is possible.

## A corrected finite matching bound

Fix any matching, padding unmatched features with a zero vector on the missing side. For row i let Uᵢ and Vᵢ be the pixel vectors including the spatial weight and kernel, before multiplying by signatures aᵢ and bᵢ. Assume |aᵢ| ≤ M, ‖Uᵢ−Vᵢ‖₁ ≤ L dᵢ and ‖Vᵢ‖₁ ≤ F, with nonnegative constants and costs. Then

**‖Σᵢ aᵢUᵢ − Σᵢ bᵢVᵢ‖₁ ≤ ML Σᵢ dᵢ + F Σᵢ |aᵢ−bᵢ|.**

Indeed aU−bV = a(U−V)+(a−b)V. Apply the triangle inequality and sum over pixels and rows. The second term accounts for the change of amplitude missing from the second inequality in the proof of A.4. The same right side bounds the 2 and infinity norms. If |aᵢ−bᵢ| ≤ K dᵢ for the chosen optimal matching, the coefficient becomes ML+FK. Without this extra hypothesis one may minimize the **combined** cost over matchings. For deletion the unscaled bound must also hold for the chosen diagonal convention.

For disjoint pixels and Gaussian kernels of total mass one, F can be the supremum of the weight. For finite points a possible L is √5 (Lip(f) + √(2/π) F/σ). The Gaussian translation estimate follows by integrating its directional derivative along a line, whose spatial L¹ norm is √(2/π)/σ. The coordinate map (b,d) ↦ (b,d−b) has ℓ∞ to ℓ₂ bound √5. This application and the norm corollaries are mathematical explanations outside the Lean proof.

## Reproduce

Use Lean 4.37.0-rc1 and the pinned mathlib revision. From this directory with elan and Lake installed, run

```sh
export LEAN_NUM_THREADS=1 MATHLIB_NO_CACHE_ON_UPDATE=1
lake update
lake exe cache get $(awk '/^import /{print $2}' Counterexample.lean)
lake env lean -j1 Counterexample.lean
python3 check.py
python3 schur.py  # optional independent check, requires numpy
```

[Lean source](Counterexample.lean) checks the coordinate cycle and boundary identities, Gram normalization, traces, weight estimates, a lower bound for the actual iterated Gaussian integral, both scalar contradictions and the finite ℓ₁ repair under its stated hypotheses. [Axiom report](lean-output.txt). We translate the two filtrations, singleton matching and paper notation into coordinates by hand. There is no general formalization here of persistence modules, optimal transport or the full paper.

[Exact Python check](check.py) derives the boundary matrices from the simplex lists. [Second calculation](schur.py) uses a Schur complement and numerical quadrature. Neither computation supplies axioms to Lean.

The authors discuss extra spectral information in Appendix B. Our question concerns the quantitative estimate. This analysis leaves their MNIST and QM7 measurements untouched. We welcome clarification about the ground cost. We make no claim of priority or misconduct.

## Separate check of Appendices B.2 and C.2

[Two graphs, one vertex profile](GRAPHS.md) gives exact orthogonal projections for Shrikhande and the 4 × 4 rook graph. It includes a Lean 4 proof and two independent computations.
