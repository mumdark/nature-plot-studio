# nature-plot-studio v2.0.6

[简体中文](README.md) · English

> A Codex skill for scientific figures in papers and reports. It adapts the cnsplots visual theme to keep typography, strokes, ticks, legends, and project colors consistent.

Supply the data, the comparison readers should be able to make, and the desired size and format. Codex chooses the data preparation, plot type, and layout for the task. The skill supplies reusable visual rules and guides the review of the exported figure.

## Installation

Send this request in Codex. The skill lives at the repository root.

```text
$skill-installer Install the skill at the root of https://github.com/mumdark/nature-plot-studio as nature-plot-studio.
```

You can also open the Codex user skills directory (by default `~/.codex/skills/`) and clone the repository there.

```sh
git clone https://github.com/mumdark/nature-plot-studio.git
```

## Codex usage examples

```text
$nature-plot-studio Use the data in this directory to make a manuscript figure that lets readers compare the magnitude of change across groups. Set the width to 180 mm and export only a PDF to output.

$nature-plot-studio Apply a consistent visual style to these existing figures. Keep the project colors for shared variables, use #666666 for the control group, and preserve the data and comparisons.
```

## How it works

| Step | What the skill provides |
| --- | --- |
| Set the reading size | Compose at the requested width or the actual display width. About 180 mm is a starting point for a full-width manuscript figure when the venue is unspecified. Reserve space for essential labels and legends, and preserve requested comparisons and encodings when rearranging content. |
| Apply the visual theme | Use clear sans-serif text, fine axes, and restrained ticks to establish a visual hierarchy. Keep legends near the marks they explain and give the main data enough contrast. |
| Reuse project settings | Store visual settings, category colors, and shared continuous scales in `.plotskill/style.json` at the project root. Reuse color assignments by category name across figures. |
| Review the saved figure | Open the export at its intended reading width. Check labels, legends, overlap, and cropping, and verify that the displayed bounds and visual encodings match the input data. The PDF helper reports page dimensions, fonts, and effective text sizes after scaling. |

### How colors are assigned

Use explicitly specified colors within their requested scope. New categorical variables with up to 10 categories use the Nature palette in order. Larger sets use RGB interpolation across the 10 RColorBrewer Paired anchors. Assigned colors persist when adding categories or drawing subsets. Continuous scales used for comparison can share units, limits, transforms, and color stops. [Project style and palettes](references/project-style.md)

## Plotting backends and helpers

- The Python adapter uses Matplotlib. Its continuous scales use NumPy.
- The R adapter uses ggplot2 3.4 or later. The project-style example uses jsonlite, and systemfonts enables local font matching.
- Other backends can read the same project style and apply the fonts, stroke widths, and color scales through their native interfaces.
- The optional PDF text-size check uses PyMuPDF. Inspect the rendered figure to evaluate placement, overlap, and rasterized content.

[Skill instructions](SKILL.md) · [Theme specimen](references/theme-specimen.pdf) · [Backend adapters](references/visual-theme.md) · [Export review](references/figure-review.md)

## Theme credit

The visual defaults draw on cnsplots 0.5.0 by Farid Rashidi. [Upstream project](https://github.com/faridrashidi/cnsplots) · [Third-party notices](THIRD_PARTY_NOTICES.md)
