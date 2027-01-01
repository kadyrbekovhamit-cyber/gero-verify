# Two checks on Antarctic sediment ages in PNAS Dataset S3

GERO Mathematics · 1 January 2027 · Exploratory data analysis

One layer of sediment in core Co1010, at a depth of 1,784 cm, has two published ages. In the original spreadsheet it was about 8,839 years old. In the corrected spreadsheet its age is 11,000 years. That change places the same depth in a different part of the history of Antarctic carbon burial.

We compared two versions of Dataset S3 accompanying [Zhou et al. in PNAS](https://pmc.ncbi.nlm.nih.gov/articles/PMC12745692/). The authors [reported a correction](https://pmc.ncbi.nlm.nih.gov/articles/PMC13506066/) to the chronology following the exclusion of diamicton and subglacial units. Revising an age model can legitimately move sediment layers across time intervals.

We asked how much two sites in Prydz Bay contribute to a simple average at the older end of the study. We selected the pair after inspecting the corrected data. They had the two largest sums of reported organic carbon accumulation rates in the window.

| Published S3 version | Cores in window | Rows from pair / all rows with rates | Pair sum / total sum | Pair share |
|---|---:|---:|---:|---:|
| Original | 44 | 1 / 80 | 0.90805 / 38.91440 | 2.33% |
| Corrected | 29 | 37 / 83 | 285.1 / 302.7 | 94.19% |

**What changed?** All 37 rows from Co1010 and Co1011 with rates in the corrected window have unique matches by core identifier and sediment depth in the original file. Their earlier age estimates ranged from 8.511 to 9.226 thousand years before present. None of those 37 had been in this window. The single original row for the pair was a different depth. The [row map](depths.csv) makes each comparison traceable.

**What does 94.19% mean?** If each row counts equally, this is the pair's share of the numerator of the average. The corrected window has a mean rate of 3.647 g C per square metre per year. Leaving the two cores out gives 0.383 across the remaining 46 rows. That comparison diagnoses influence. It gives no reason on its own to discard either core. Adding local rates gives no estimate of tonnes stored in Antarctica.

**Does it depend on weighting?** Giving each core one vote by first averaging within each core lowers the pair's share to 67.67%. In the ten individual century labels 11.0 through 11.9, the pair supplies 85.78% to 99.38% of each raw sum. Moving the window to 10.7–11.7 thousand years gives 91.79%. See [all windows](windows.csv), including a recent comparison window.

**Can the age change alone move the result?** On a restricted set of 1,057 unambiguous core-depth pairs with ages and rates in both versions, we held rates fixed at their original values and changed only the assigned ages. The two cores' share went from zero in the original window (27 rows) to 97.84% in the revised window (62 rows). This diagnostic deliberately excludes unmatched records. It does not attribute all changes in the full data to the age model.

**What remains open?** The study describes a roughly ninefold rise over the Holocene. Its procedure filters cores for temporal coverage, groups observations into 100-year intervals, normalizes values and fits a generalized additive model. Our diagnostic uses the published rows before those steps. It cannot verify or overturn that estimate, identify misconduct, or determine which chronology is better. A useful next check would repeat the full published fit with the authors' exact core list, then give each site equal weight and run a leave-one-site-out analysis.

## A separate unit mismatch in the original file

Seven depths from 2 to 60 cm in [core PS69/283-6](https://doi.org/10.1594/PANGAEA.499837) have the same stored age of 0.0000049 kyr BP. In the original file, D1608 contains `=C1608/1000`. The same relative formula runs through D1614. Column C is the sedimentation rate in cm per year, 0.0049 in each row. Dividing a rate by 1,000 cannot convert it to an age. None of these formulas refers to a depth or an age tie point.

The corrected workbook has no matching core identifier. We have no evidence the seven values entered a published figure, or that this was the reason those rows disappeared. They fall outside the time window above. The two observations are independent.

## Reproduce both checks

Download these two archived workbooks into one directory and retain their filenames. The script verifies their SHA-256 digests before reading values.

- [Original S3](https://pmc-oa-opendata.s3.amazonaws.com/PMC12745692.1/pnas.2511585122.sd03-original-v1.xlsx)
- [Corrected S3](https://pmc-oa-opendata.s3.amazonaws.com/PMC12745692.1/pnas.2511585122.sd03.xlsx)
- [Station metadata in S1](https://pmc-oa-opendata.s3.amazonaws.com/PMC12745692.1/pnas.2511585122.sd01.xlsx) identifies both cores as Prydz Bay. S1 is optional for the calculation.

With Python 3 and openpyxl 3.1.5 installed, with Python assertions enabled, run in a fresh output directory.

```sh
python /path/to/audit.py /path/to/workbooks > windows.csv 2> depths.csv
```

The script checks Excel formulas and cached values, verifies that the core ID is absent in the revision, and checks all 37 keys in both complete sheets. The CSVs describe the separate weighting analysis.

Use the cached values in the sheet Supplementary Data 3. Filter column D to 11 ≤ age < 12 kyr BP. Keep numeric OCMAR values including zero in column S of the original and P of the revision. One revised row in the interval lacks a rate (row 590). The corrected pair occupies rows 582–589 and 724–752. The original pair contributes row 561. Column A holds the identifier and B the depth in cm. For the matched subset only, require a unique match in each direction within 0.000001 cm. Depth is a record key here and does not independently verify sample identity. Revised ages are coarser, so interval membership is sensitive to rounding.

## Earlier work

[Daniel Elton's PubPeer comment](https://pubpeer.com/publications/9CCEF1344A246C4715A1887A5264E2#1) and the [Metascience Observatory repository](https://github.com/Metascience-Observatory-Reproductions/Proc-Natl-Acad-Sci-U-S-A-2025-PMC12745692-10.1073--pnas.2511585122-antarctic-polynya-sediment-carbon) led us to this paper. They already discuss source fractions, uncertainties and differences between versions. This analysis addresses age assignments and the concentration of accumulation rates. We found no prior publication of either specific check in the sources checked. We make no claim of priority.
