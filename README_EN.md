# Nature Plot Studio

[简体中文](README.md) · English

A Codex skill for preparing figures for submission to Cell, Nature, Science, and leading journals in their portfolios. Use it to create figures from data or give existing plots a consistent style.

- Keep fonts, line weights, ticks, and legends consistent.
- Save project colors so the same category has the same color across figures.
- Check the exported figure for small text, overlap, and clipping at its intended size.
- Reuse layout results to check alignment, connections, and regions that need separate space.

Includes adapters for Matplotlib and ggplot2.

## Theme preview

The specimen shows the default type sizes, line weights, and categorical palettes. Main titles are 10 pt, axis and legend titles are 9 pt, and tick labels and legend entries are 8 pt.

![Theme specimen preview](references/theme-specimen.png)

## Install and use

To install, send this prompt in WorkBuddy, Codex, or another tool that supports skills.

```text
Please install the skill from the root of the https://github.com/mumdark/nature-plot-studio repository.
```

Then call the skill

```text
$nature-plot-studio Make a manuscript figure from the data in this folder and export it as a PDF.
```

At the start of each plotting task, the installed skill checks GitHub `main` and uses a local version if the network is unavailable. [Version sync](references/upstream-sync.md)
