# The same vertex profile on two different graphs

**Xamit Kadirbekov and Daniyal Kadirbekov · GERO Mathematics · 1 January 2027**

AI-assisted check of [Jung, Kang and Park, Appendix B.2, page 14](https://arxiv.org/pdf/2512.05463v2#page=14) using [the definition in Appendix C.2, page 16](https://arxiv.org/pdf/2512.05463v2#page=16). The numerical comparison is also in [version 1](https://arxiv.org/abs/2512.05463v1). This check is separate from the [stability bound](README.md).

The authors report about 7.3 for the Shrikhande graph and 10.6 for the 4 × 4 rook graph with p = 2 and the first coordinate vector. Under the stated orthogonal projection formula, **the graphs tie at every vertex**. The result holds for any common weights on the three eigenspaces.

## Reconstructing the inputs

Both graphs have 16 vertices and degree six. At degree level six all vertices and edges are present, so for unit weights the degree-zero persistent Laplacian is the ordinary L = 6I − A. We use coordinates in (ℤ/4ℤ)². In the rook graph two distinct vertices agree in one coordinate. In the Shrikhande graph their difference belongs to {±(1,0), ±(0,1), ±(1,1)}. The signs in the diagonal generator are linked. Independent signs would give eight neighbours, contradicting the specified degree.

We checked A² = 4I + 2J, where J is the all-ones matrix. The projectors below sum to I. Their respective columns are eigenvectors with the indicated eigenvalues. The matrix L is symmetric, so the three components of each coordinate vector are orthogonal.

| Eigenvalue of L | Orthogonal projector | Squared length on any coordinate vector | Multiplicity from trace |
|---:|---|---:|---:|
| 0 | J/16 | 1/16 | 1 |
| 4 | (8I + 4A − 2J)/16 | 6/16 | 6 |
| 8 | (8I − 4A + J)/16 | 9/16 | 9 |

For an orthogonal projector P, ‖P eⱼ‖₂² = Pⱼⱼ. The three diagonal entries are independent of the graph and vertex. The eigenvectors themselves can vary without changing these lengths.

* Once per distinct eigenspace the sum is (1 + √6 + 3)/4 ≈ **1.61237244** in both cases.
* Repeating each term with its eigenvalue multiplicity gives (1 + 6√6 + 27)/4 ≈ **10.67423461** in both cases.
* Excluding the kernel subtracts 1/4 from both sums. Even the two positive modes alone give (√6 + 3)/4 > 1. This also contradicts the specific upper bound ‖v‖₁ in C.2 for v = eⱼ. A valid bound for p = 2 with k distinct orthogonal eigenspaces is √k ‖v‖₂ by Cauchy–Schwarz. This observation does not rule out boundedness.

The scope matters. The equality concerns unit vertex vectors, p = 2 and whole eigenspaces. It does not assert that all graph descriptors coincide. As a control, enumerating the 1,820 four-vertex subsets gives zero 4-cliques in Shrikhande and eight in the rook graph.

## Checks and prior work

The underlying fact is classical. Each graph is vertex-transitive, so the diagonal of a spectral projector is constant and equals its rank divided by 16. See [Dalfó and Fiol, §3.1](https://arxiv.org/pdf/1901.08048#page=8). We found no earlier public correction of the numerical comparison in B.2 in the material surveyed. We claim no priority for the graph theory or the observation. We do not know the original implementation or the cause of the numbers.

[GraphProfiles.lean](GraphProfiles.lean) defines both adjacency rules and checks the finite identities by kernel reduction. It proves the eigenspace projection characterization in coordinates, excludes other eigenvalues, derives the squared norms, proves equality for arbitrary common coefficients, and checks the positive-mode lower bound. The passage from the paper's filtration to L and the association of the notation with these coordinates are manual. [Axiom report](graph-lean-output.txt).

From the environment in [README](README.md) run

```sh
lake env lean -j1 GraphProfiles.lean
python3 projectors.py
python3 characters.py
```

The two Python files need only the standard library. The first verifies integer matrix identities without an eigensolver. The second computes the Laplacian spectrum via characters of (ℤ/4ℤ)² independently. Each normalized character has squared magnitude 1/16 at every vertex. It also checks the clique counts and prints the unrelated degree-eight interpretation as a diagnostic. [Results](graph-checks.txt).
