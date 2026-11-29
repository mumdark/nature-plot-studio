# Nature Plot Studio

[简体中文](README.md) · English

A Codex skill for preparing figures for submission to Cell, Nature, Science, and leading journals in their portfolios. Use it to create figures from data or give existing plots a consistent style.

- Keep fonts, line weights, ticks, and legends consistent.
- Save project colors so the same category has the same color across figures.
- Check the exported figure for small text, overlap, and clipping at its intended size.

Includes adapters for Matplotlib and ggplot2.

## Install and use

In Codex, run

```text
$skill-installer Install the skill at the root of https://github.com/mumdark/nature-plot-studio
```

Then call the skill

```text
$nature-plot-studio Make a manuscript figure from the data in this folder and export it as a PDF.
```

## Reference figures

These ten figures were redrawn locally from the corresponding benchmark datasets. Each entry links to the original example. Click a figure to view it at full size. The Hi-C and ABI1 splicing examples were redrawn in R.

<details>
<summary>Show the reference figures</summary>

|  |  |
| --- | --- |
| **BRCA multi-omics heatmap** · [mixOmics](https://bioconductor.org/packages/release/bioc/vignettes/mixOmics/inst/doc/vignette.html#block-spls-da-on-the-tcga-case-study)<br>[<img src="ref/01-brca.png" alt="BRCA multi-omics heatmap" width="360">](ref/01-brca.png) | **Chromatin-state transitions and methylation** · [circlize](https://jokergoo.github.io/circlize_book/book/a-complex-example-of-chord-diagram.html)<br>[<img src="ref/02-chromatin.png" alt="Chromatin-state transitions and methylation" width="360">](ref/02-chromatin.png) |
| **Phylogeny of 963 microbial genomes** · [ggtreeExtra](https://github.com/YuLab-SMU/plotting-tree-with-data-using-ggtreeExtra)<br>[<img src="ref/03-phylogeny.png" alt="Phylogeny of 963 microbial genomes" width="360">](ref/03-phylogeny.png) | **TCGA-LAML OncoPrint** · [maftools](https://bioconductor.org/packages/devel/bioc/vignettes/maftools/inst/doc/oncoplots.html#combining-everything)<br>[<img src="ref/04-laml.png" alt="TCGA-LAML OncoPrint" width="360">](ref/04-laml.png) |
| **Hi-C and genome tracks** · [pyGenomeTracks](https://pygenometracks.readthedocs.io/en/latest/content/examples.html#demo-examples)<br>[<img src="ref/05-hic.png" alt="Hi-C and genome tracks" width="360">](ref/05-hic.png) | **ABI1 splicing** · [ggsashimi](https://doi.org/10.1371/journal.pcbi.1006360.g001)<br>[<img src="ref/06-abi1.png" alt="ABI1 splicing" width="360">](ref/06-abi1.png) |
| **Pancreatic cell UMAP** · [VeloVI](https://yoseflab.github.io/velovi_reproducibility/uncertainty/pancreas.html#data-loading)<br>[<img src="ref/07-pancreas.png" alt="Pancreatic cell UMAP" width="360">](ref/07-pancreas.png) | **Fatty acids in cooking oils** · [Marsilea](https://marsilea.readthedocs.io/en/stable/examples/Gallery/plot_oil_well.html)<br>[<img src="ref/08-oils.png" alt="Fatty acids in cooking oils" width="360">](ref/08-oils.png) |
| **PH4H protein sequence alignment (excerpt)** · [Marsilea](https://marsilea.readthedocs.io/en/stable/examples/Gallery/plot_seqalign.html)<br>[<img src="ref/09-alignment.png" alt="PH4H protein sequence alignment (excerpt)" width="360">](ref/09-alignment.png) | **Single-cell RNA and protein expression** · [Marsilea](https://marsilea.readthedocs.io/en/stable/examples/Gallery/plot_sc_multiomics.html)<br>[<img src="ref/10-multiomics.png" alt="Single-cell RNA and protein expression" width="360">](ref/10-multiomics.png) |

</details>
