# Which coefficients reproduce Figure 1 of Xie et al.?

GERO Mathematics · 1 January 2027 · Independent numerical check

The [paper](https://doi.org/10.1038/s41467-026-76498-0) models twisted double bilayer graphene next to WSe₂. We tested two readings of its spin–orbit terms against the authors’ published energy bands. We used the same Hamiltonian routine for both. The unhalved inputs reproduced **888 of 888 sampled energies** within 0.00005 meV. The halved inputs matched **4 of 888**. This is an inference from published outputs. We do not have the original run logs.

## Mapping equations to arguments

On [page 8 of the article](https://pmc.ncbi.nlm.nih.gov/articles/PMC13550477/pdf/#page=8), equations 8–10 put a factor of ½ in front of each coupling. The operators are Pauli matrices. In the archived WTDBG_Final.py the matrices at lines 123–131 have Pauli normalization. The top-layer coefficients at lines 555–557 are inserted without another ½ at lines 730–745 and 769–836. The code uses I for intrinsic, unlike the paper's I for Ising.

| Term | Python name | Constructor default | Full input (meV) | Half input (meV) |
|---|---|---:|---:|---:|
| Ising / valley-Zeeman | lambda_VZ_0 | 2 | 2 | 1 |
| Rashba | lambda_R_0 | 0.5 | 0.5 | 0.25 |
| Kane–Mele | lambda_I_0 | 0 | 0.01 | 0.005 |

The [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC13550477.1/41467_2026_76498_MOESM1_ESM.pdf), Note 7, Table II, gives a bare Ising splitting of 4 meV for a 2 meV input. That agrees with the full coefficient in the code. Taking equation 8 literally gives a splitting of 2 meV for this isolated term. The [review exchange](https://pmc-oa-opendata.s3.amazonaws.com/PMC13550477.1/41467_2026_76498_MOESM4_ESM.pdf) discusses the 2 and 0.5 meV inputs and the energy hierarchy. The [software description](https://pmc-oa-opendata.s3.amazonaws.com/PMC13550477.1/41467_2026_76498_MOESM2_ESM.pdf) describes the archive's scope. We found a model and a self-test, but no figure-specific launch command for Figure 1 or S11.

## What we replayed

Use the K valley (+1), twist 0.9°, strain-axis angle 0°, strain 0.0005, cutoff 6, default decay 0.35, no staggered potential and the remaining constructor defaults. Alignment angles are 0°, 15° and 30°, each at D = 0, 0.2 and 0.5 V/nm. The reconstructed 1,419-point momentum path (resolution 600, ending at K′) matches both workbook coordinates on every row of all nine panels to within 5.1 × 10⁻⁹. We diagonalized 2,136 × 2,136 Hermitian matrices for selected rows only.

- Sheets Figure 1d through 1l, Excel rows 5, 304, 604, 1123 and 1423 in each, plus row 74 of Figure 1f. We selected the extra row because it minimizes the printed band 9–10 separation on that path. This is a diagnostic sample.
- At row 5 of each sheet we located the contiguous eigenvalue window minimizing the largest deviation under full inputs. We froze that window for every other row and for both scales. The zero-based starts were 1056 for 20 bands and 1058 for 18 bands. No energy shift was fitted.
- Excluding all nine rows used for band indexing leaves **714/714 versus 0/714** matches. The largest full-input residual across all 888 comparisons was 0.000049934 meV. Repeated momentum points across conditions are not independent statistical trials. See [spectrum.csv](spectrum.csv) and [one-at-a-time checks](controls.csv).

## Which conclusion is affected?

At 0° and D = 0.5 V/nm, Figure 1f row 74 gives −7.2936 and −6.1587 meV in L and M. The same pair has zero-based indices 1066 and 1067 as in Figure 2j. At this momentum we obtained a separation of 1.134958 meV with the full inputs and 0.567272 meV with half inputs.

Table II compares the minimum direct single-particle gap with a measured activation gap of 0.78 meV at a **different field**, D = 0.6 V/nm. Under the half reading the minimum cannot exceed this one computed separation, so the table’s ordering (single-particle minimum above activation energy) cannot hold for that reading of this model. The corresponding ratio of activation energy to the minimum would be at least 1.37 if the minimum is positive. This uses the authors' own cross-field comparison. The full-input point alone cannot establish a lower bound on the minimum. The transport measurement is unchanged. We did not recalculate a Chern phase diagram or determine a revised critical angle.

## A separate question about the minimum at 30°

At 30° and 0.5 V/nm, three source tables give the same 0.0018 meV separation at path coordinate 0.62281748 (rounded to 0.62282 in S8a). These are cross-references to one calculation, not three experiments.

| Sheet | Cells | Upper minus lower (meV) |
|---|---|---:|
| Figure 1l | M1410 − L1410 | 3.6519 − 3.6501 |
| Figure 2l | M1418 − L1418 | −12.9459 − (−12.9477) |
| Supplementary Figure 8a | L1411 − J1411 | −13.5793 − (−13.5811) |

The model replay gives 0.001800408 meV. In Supplementary Figure 11b the SOC-only value at B35 is 0.53154 meV. The ratio to the rounded point separation is 295.3. **If** the reported minimum covers the same momentum, bands and model, it cannot exceed the separation at that point. An alternative grid, model, band definition or plotting workflow needs clarification. The discrepancy does not follow from the factor of two alone. See [bounds.csv](bounds.csv) for all three common angles. A negative excess is consistent with a smaller off-path minimum.

## Reproduction

Download the two unmodified archives from PubMed Central to a working directory, keeping the original filenames.

- [Supplementary Software 1, MOESM3](https://pmc-oa-opendata.s3.amazonaws.com/PMC13550477.1/41467_2026_76498_MOESM3_ESM.zip)
- [Source Data, MOESM5](https://pmc-oa-opendata.s3.amazonaws.com/PMC13550477.1/41467_2026_76498_MOESM5_ESM.zip)

The reference run used Python 3.12.14, NumPy 2.3.5 and openpyxl 3.1.5. Use Python 3.10+ with NumPy and openpyxl, assertions enabled. Review the downloaded WTDBG_Final.py before running. The replay checks both SHA-256 digests and loads the authors' Python model in memory with only the plotting import and demonstration omitted. No model source or full input workbooks are redistributed. The bounds script reads only spreadsheets.

```sh
python /path/to/bounds.py
python /path/to/replay.py > rerun.csv
python /path/to/summary.py rerun.csv
python /path/to/controls.py
python /path/to/triangle.py
```

[Earlier work by the Metascience Observatory](https://github.com/Metascience-Observatory-Reproductions/Nature-Communications-2026-PMC13550477-10.1038--s41467-026-76498-0-valley-chern-gap-curves) flagged numerical patterns in Figure S11. That investigation prompted this check. Our test compares the energy spectra with the model and checks the minimum against other panels, independently of any random-number analysis. We make no claim about priority, intent or misconduct.
