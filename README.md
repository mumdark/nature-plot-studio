# Nature Plot Studio

简体中文 · [English](README_EN.md)

面向 Cell、Nature、Science（CNS）及其重点子刊投稿的 Codex 科研绘图技能。可以从数据制作论文图，也可以统一已有图的样式。

- 统一字体、线宽、刻度和图例。
- 保存项目配色，让同一类别在不同图里用同一个颜色。
- 按实际阅读尺寸检查导出图里的字号、重叠和裁切。

内置 Matplotlib 和 ggplot2 适配器。

## 安装与使用

在 Codex 中安装

```text
$skill-installer 请安装 https://github.com/mumdark/nature-plot-studio 仓库根目录下的技能
```

安装后调用

```text
$nature-plot-studio 用当前目录的数据画一张论文配图，导出为 PDF。
```

## 参考图

以下 10 张图用对应的测试数据在本地复现。每张图旁都有原始示例链接，点击图片可查看原尺寸。Hi-C 和 ABI1 剪接图用 R 重绘。

<details>
<summary>展开参考图</summary>

|  |  |
| --- | --- |
| **乳腺癌多组学热图** · [mixOmics](https://bioconductor.org/packages/release/bioc/vignettes/mixOmics/inst/doc/vignette.html#block-spls-da-on-the-tcga-case-study)<br>[<img src="ref/01-brca.png" alt="乳腺癌多组学热图" width="360">](ref/01-brca.png) | **染色质状态转换与甲基化** · [circlize](https://jokergoo.github.io/circlize_book/book/a-complex-example-of-chord-diagram.html)<br>[<img src="ref/02-chromatin.png" alt="染色质状态转换与甲基化" width="360">](ref/02-chromatin.png) |
| **963 个微生物基因组的系统发育树** · [ggtreeExtra](https://github.com/YuLab-SMU/plotting-tree-with-data-using-ggtreeExtra)<br>[<img src="ref/03-phylogeny.png" alt="963 个微生物基因组的系统发育树" width="360">](ref/03-phylogeny.png) | **TCGA-LAML 突变图谱** · [maftools](https://bioconductor.org/packages/devel/bioc/vignettes/maftools/inst/doc/oncoplots.html#combining-everything)<br>[<img src="ref/04-laml.png" alt="TCGA-LAML 突变图谱" width="360">](ref/04-laml.png) |
| **Hi-C 与基因组轨道** · [pyGenomeTracks](https://pygenometracks.readthedocs.io/en/latest/content/examples.html#demo-examples)<br>[<img src="ref/05-hic.png" alt="Hi-C 与基因组轨道" width="360">](ref/05-hic.png) | **ABI1 剪接** · [ggsashimi](https://doi.org/10.1371/journal.pcbi.1006360.g001)<br>[<img src="ref/06-abi1.png" alt="ABI1 剪接" width="360">](ref/06-abi1.png) |
| **胰腺细胞 UMAP** · [VeloVI](https://yoseflab.github.io/velovi_reproducibility/uncertainty/pancreas.html#data-loading)<br>[<img src="ref/07-pancreas.png" alt="胰腺细胞 UMAP" width="360">](ref/07-pancreas.png) | **食用油脂肪酸组成** · [Marsilea](https://marsilea.readthedocs.io/en/stable/examples/Gallery/plot_oil_well.html)<br>[<img src="ref/08-oils.png" alt="食用油脂肪酸组成" width="360">](ref/08-oils.png) |
| **PH4H 蛋白质序列比对（局部）** · [Marsilea](https://marsilea.readthedocs.io/en/stable/examples/Gallery/plot_seqalign.html)<br>[<img src="ref/09-alignment.png" alt="PH4H 蛋白质序列比对（局部）" width="360">](ref/09-alignment.png) | **单细胞 RNA 与蛋白表达** · [Marsilea](https://marsilea.readthedocs.io/en/stable/examples/Gallery/plot_sc_multiomics.html)<br>[<img src="ref/10-multiomics.png" alt="单细胞 RNA 与蛋白表达" width="360">](ref/10-multiomics.png) |

</details>
