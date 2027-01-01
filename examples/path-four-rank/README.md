# Lovász and Szegedy’s rank formula

*Why Lemma 3.12(b) gives three where the rank is two*

**Xamit Kadirbekov and Daniyal Kadirbekov  ·  GERO Mathematics**

[Download the four-page note](path-four-rank.pdf)

László Lovász and Balázs Szegedy shared a [2012 Fulkerson Prize](https://mathopt.org/awards/fulkerson-prize) for their work on graph limits. Lovász also shared the [2021 Abel Prize](https://abelprize.no/article/2021/lovasz-og-wigderson-deler-abelprisen-2021). Szegedy won the [2009 European Prize in Combinatorics](https://dynasnet.renyi.hu/researchers/balazs-szegedy/index.html).

In a separate 2010 preprint, [The graph theoretic moment problem](https://arxiv.org/pdf/1010.5159v1#page=25) [1], they studied which numbers assigned to graphs can come from a weighted graph. One step asks how many independent measurements a set of labels can give. We tested their rule on a path of four vertices. It counts three cases, but only two can be distinguished.

### What the authors’ rule counts

Place labels A and B on the path 0–1–2–3. Each vertex has mass 1/4 and no loop. All four vertices have different sets of neighbours, as the lemma requires. Its rule distinguishes a single occupied vertex, two adjacent vertices and two separate non-neighbours.

![The three labelled images give edge weights 0, 1 and 0](path-four-rank.png)

### What to count instead

Ask whether the two labels are joined by an edge. At (0,0) the answer is zero because there is no loop. At (0,2) it is also zero because there is no edge. Only neighbours give one. Count each distinct answer once. For more labels, keep the full list of answers for all pairs.

### A check by hand

Of 16 ordered pairs, six are neighbours. The density d(k) for k parallel edges is 3/8 for every k ≥ 1, while d(0) = 1. Gluing gives entry d(i+j). All rows after the first coincide. The first two are independent because their leading minor is nonzero.

> 1 × 3/8 − (3/8)² = 15/64      ·      rank 2, image count 3

> This changes the exact dimension in Lemma 3.12(b). The growth rate in Theorem 3.10 survives this test. Part (a) allows extra unlabelled vertices and concerns a different matrix.

## The gap for every n

*Two ways of counting the same assignments*

For n ≥ 1, let C(n) count maps from n labels to H up to an isomorphism of their induced images respecting every label. Let R(n) count the distinct arrays of adjacencies between labels. Then R(n) is the dimension of P_n/f for f = t(·, H).

### Why the corrected count works

A monomial encodes a multigraph on the labels. Under a map to H, its value is obtained by substituting the array entries for the edge variables. The bilinear form on polynomials is a sum of products of those evaluations, with strictly positive masses after equal arrays are grouped. The indicator of each binary array is a product of the variables for its ones and their complements for its zeros. Thus the evaluations are independent. The quotient by the radical has dimension R(n).

### Counting by partitions

Set a = S(n,2), b = S(n,3), c = S(n,4), where S(n,k) counts partitions into k nonempty blocks. A map induces a partition into fibres and a graph on those blocks. Equal vertex weights make these two data a complete description of its class. The equality of two label images is precisely membership in the same block.

For two blocks we can have an edge or an empty pair. For three we can have a path or an edge with an isolated vertex, with three choices each. Four blocks give 4!/2 paths. One block gives a single class. Hence C(n) = 1 + 2a + 6b + 12c.

For arrays, the empty pair merges into one block. The ends of a three-block path merge into one side of a complete bipartite graph. The remaining types have distinct rows on their blocks, so the partition is recovered by grouping equal rows. Hence R(n) = 1 + a + 3b + 12c.

> 2C(n) = 4ⁿ − 2·3ⁿ + 2·2ⁿ

> 2R(n) = 4ⁿ − 3·3ⁿ + 4·2ⁿ − 1

> Expanding the Stirling numbers by inclusion and exclusion gives these identities. Lean checks the counts independently, starting with all maps into the four vertices.

## What changes in the proof

*How a one-unit gap grows with the number of labels*

> C(n) − R(n) = (3ⁿ − 2·2ⁿ + 1) / 2

| Labels | Image classes | Actual rank | Excess |
| ---: | ---: | ---: | ---: |
| 2 | 3 | 2 | 1 |
| 4 | 63 | 38 | 25 |
| 8 | 26,463 | 23,438 | 3,025 |
| 10 | 466,263 | 437,762 | 28,501 |
| 20 | 546,270,078,063 | 544,527,734,438 | 1,742,343,625 |

At eight labels the rule overcounts by 3,025. At 20 labels, the excess is about 0.32% of R(20). Both counts are asymptotic to 4ⁿ/2. The absolute gap grows, while its relative size tends to zero.

### A replacement for Lemma 3.12(b)

Count distinct off-diagonal arrays of edge weights on the labels. For general real weights, finitely many distinct arrays can still be separated by polynomials. For each competing array choose one differing coordinate and multiply affine factors equal to one at the target and zero at that competitor. This is the deterministic case of the evaluation argument already present in Lemma 3.13, on positive support.

### Why Theorem 3.10 can still use this approach

Remove vertices of zero mass and merge twins in the deterministic case. Suppose q ≥ 1 vertices remain. When n ≥ q, fix the first q labels bijectively on the vertices. Every subsequent label can be recovered from its edges to the first q labels, since the rows are distinct. This gives q raised to the power n − q distinct arrays as a lower bound. The upper bound is qⁿ, the number of maps. Taking nth roots gives q. For the full connection matrix one can also use part (a) directly.

> General.lean counts both images for every positive n. It checks the 15 nonempty supports, counts the maps per image class and recovers one reduced class per adjacency array. The quotient interpretation and the proof for general q are mathematical arguments above.

## Two further checks

*Separate corrections to the same 2010 preprint*

### Remark 3.11   /   Rank one or infinite rank?

The authors give W(x,y) = |x − y| on [0,1] as an example with rank one. But an isometry cannot send 0 to 1/2. There would be nowhere to send 1 at distance one from 1/2. The degree function is d(x) = x² − x + 1/2. Its first two moments are 1/3 and 7/60. The rooted vertex and the rooted edge already give a minor of 7/60 − 1/9 = 1/180.

The rank is infinite. Rooted stars with k leaves give the functions d(x) to the power k. Their Gram form integrates P(d(x))² for a polynomial P. Every nonzero P gives a positive integral since d is continuous with infinite range. This invalidates the interval example. The general point about one label survives, as illustrated on a circle in [2], Exercise 5.65.

### Lemmas 3.13–3.14   /   A lower bound of 4,096 for rank one

The definition on page 10 permits nonnegative vertex masses for randomly weighted graphs. Take masses 1 and 0, loops constantly 1, and a cross edge equally likely to be 0 or 1. Every map using the second vertex has zero weight. The remaining map contributes 1 to every graph, so every connection rank is 1.

With base-two logs, (9) maximizes xy on the probability simplex, giving A = 1/4 and p = 2. At n = 12 the proposed lower bound is 2 raised to (36 − 24), or 4,096. The positivity step in 3.13 fails. Delete vertices of mass zero before computing p and A. Section 5.6.1 of [2] already requires positive masses.

On positive support, take a maximizer of (9) and draw n images independently from it. The mean sum of log₂ p over unordered pairs is n(n − 1)A, so some map attains at least that value. Independent edge choices then yield at least 2 raised to n(n − 1)A distinct arrays. This suffices for the lower exponential rate.

### Scope and sources

We found no direct earlier notice of this path example in the sources checked. We make no priority claim. These checks do not disprove Theorem 3.10. Lean checks the combinatorial counts, integral identities, positivity and zero-mass calculation. Translating the paper into these models is a human-readable proof obligation addressed in this note. AI assisted the analysis, drafting and formalization.

[1] L. Lovász and B. Szegedy. [The graph theoretic moment problem](https://arxiv.org/pdf/1010.5159v1#page=25). arXiv:1010.5159v1 (2010), pp. 10–13, 25–28.

[2] L. Lovász. [Large Networks and Graph Limits](https://lovasz.web.elte.hu/bookxx/hombook-almost.final.pdf#page=89) (2012), §5.6.1 and Exercise 5.65.

[3] Mathematical Optimization Society. Fulkerson Prize, 2012. The award was for Limits of dense graph sequences (2006), a different paper. See also [§5.7](https://arxiv.org/pdf/math/0408173#page=22) of that paper for the earlier method.

[4] Norwegian Academy of Science and Letters. The [2021 Abel Prize](https://abelprize.no/article/2021/lovasz-og-wigderson-deler-abelprisen-2021) to László Lovász and Avi Wigderson.

[5] Rényi Institute, DYNASNET. Balázs Szegedy, European Prize in Combinatorics, 2009.

## Reproduce the checks

Use the pinned Lean toolchain and the Mathlib revision in the Lake manifest. In this folder, with elan and Python 3 installed, run

```sh
set -e
lake exe cache get $(awk '/^import / {print $2}' *.lean | sort -u)
for f in General Path4 Rank Moment; do lake env lean -j1 "$f.lean"; done
python3 -B verify_path4.py
```

[Lean output](lean-output.txt) reports dependencies for 25 results. The four files are independent. All finite local checks in General.lean use the Lean kernel.

* [General.lean](General.lean) defines C by equality plus adjacency and R by adjacency alone. The proof counts the fibres, uses inclusion and exclusion on vertex supports, and proves the two formulas and their gap for every n ≥ 1. It also verifies the three values at n = 20. The correspondence with labelled image isomorphism and the quotient interpretation are supplied in the text.
* [Path4.lean](Path4.lean) checks the two-label calculation and an explicit family of indistinguishable maps.
* [Moment.lean](Moment.lean) checks the interval integrals and positivity for every nonzero polynomial. The identification with the rooted-star Gram form is by hand.
* [Rank.lean](Rank.lean) checks the zero-mass example with arbitrary multiplicities and the numerical lower bound. The general positive-support argument is by hand.
* [verify_path4.py](verify_path4.py) independently enumerates every map for 1–8 labels. The rows for 10 and 20 use formulas only in Python. [Counts](counts.txt)

## Version and priority

The [arXiv record](https://arxiv.org/abs/1010.5159) lists v1 of 25 October 2010. We checked the text against the book and searched for notices by title, statement number, and mathematical terms. We also reviewed the [OpenAlex citation list](https://openalex.org/W1651250096) and searched the text of six accessible PDFs in the initial check, including two versions of one work. Citation indexes and text searches are incomplete. The book already uses a different example and a positive-mass convention. We have not located a published correction specifically discussing the four-vertex path. Please share any earlier reference.
