# Nature Plot Studio

[简体中文](README.md) · English

A Codex skill for preparing figures for submission to Cell, Nature, Science, and leading journals in their portfolios. Use it to create figures from data or give existing plots a consistent style.

- Keep fonts, line weights, ticks, and legends consistent.
- Save project colors so the same category has the same color across figures.
- Check the exported figure for small text, overlap, and clipping at its intended size.

Includes adapters for Matplotlib and ggplot2.

## Theme preview

The specimen shows the default type sizes, line weights, and categorical palettes. Main titles are 10 pt, axis and legend titles are 9 pt, and tick labels and legend entries are 8 pt.

[![Theme specimen preview](references/theme-specimen.png)](references/theme-specimen.pdf)

[View the PDF at its original size](references/theme-specimen.pdf)

## Install and use

In Codex, run

```text
$skill-installer Install the skill at the root of https://github.com/mumdark/nature-plot-studio
```

Then call the skill

```text
$nature-plot-studio Make a manuscript figure from the data in this folder and export it as a PDF.
```
