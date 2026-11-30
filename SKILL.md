---
name: nature-plot-studio
description: >-
  Create, revise, audit, and export static charts and scientific figures.
  Use for 画图、作图、出图、数据可视化、科研绘图、论文配图、多面板图、改图、审图、统一配色 and submission-ready figures.
  Also use when asked to make or review a graphical abstract or a mechanism schematic.
  Applies a consistent visual theme and saves project colors in .plotskill/.
metadata:
  version: "2.0.8"
---

# Nature Plot Studio

Choose the data preparation, representation, coordinates and layout from the user's question. Apply the cnsplots 0.5.0 visual theme to that design. Honor the requested output directory (create it if needed), names, dimensions and formats.

For graphical abstracts and schematics, use the requested drawing or image tools and apply the theme to editable text, strokes, spacing and color. Check depicted entities, arrows and labels against the brief and review the exported artifact at its intended size. Apply data and scale checks wherever the figure encodes data.

## Set the reading size first

Decide the width at which the reader will see the figure. Use the requested size or the destination's actual width when known. For full-width paper figures with no venue specified, use about 180 mm as a starting point. Use the actual display size for other media. Put this width into the figure or export settings before placing marks, labels and keys.

Budget space for the longest essential label, the keys and the main comparison. If they compete for room, move or consolidate keys, shorten redundant text, or redistribute content at the chosen reading width. Additional panels or pages can help when the format allows. Keep each explicitly requested spatial comparison together and preserve its visual encodings and scale meaning in the new layout.

## Apply the project theme

Use the project directory named in the request as the root, falling back to the working directory when none is named. Resolve relative output paths against that same root. Initialize or merge `.plotskill/style.json` there with the [registry](references/project-style.md). Keep existing assignments across figures. User-specified settings take precedence within their stated scope.

- When color identifies categories, register the variable's meaning and full known domain. Bind each mark and key to its label's saved color, including when showing a subset. For a new domain use Nature in order up to 10 labels. Above 10, use RGB interpolation of the ten RColorBrewer Paired anchors across the full domain. Reserve `categorical_default` for an explicitly requested project palette.
- Pass labels alone for automatic choices. Record colors inherited from data as `source data` and use the user assignment for an explicit user choice.
- For continuous color, choose a scale appropriate to the quantity. Share its units, limits, transform and color stops wherever the same values should look alike. Give missing values a distinct treatment when present.
- Construct, annotate, lay out and export inside the theme scope. Use the Matplotlib entry below with the skill's `scripts/` on the import path. In ggplot2, use `with_cnsplot_theme(state$style, { ... })` and bind the named scale. With a specialized renderer, set the equivalent font, stroke and guide properties on the objects it creates. See the [theme and adapter reference](references/visual-theme.md).

```python
from pathlib import Path
from theme_matplotlib import project_theme

project_root = Path(project_directory).absolute()
destination = project_root / output_file
# Supply the variable's meaning and full label domain when color identifies categories.
request = {"categorical": {scope: {"description": meaning, "labels": list(domain)}}}
with project_theme(project_root, update=request) as state:
    colors = state["categorical"][scope]["colors"]
    fig = build_figure(data, colors, width_mm=reading_width)  # Agent-defined figure
    destination.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(destination)
```

For exact user-specified project assignments, include their label-to-hex dictionary as `colors` in the scope request. With no new scales or settings, omit `update` and use the saved style.

## Style at reading size

| Element | Starting treatment |
| --- | --- |
| Text | Helvetica → Helvetica Neue → Arial → DejaVu Sans, with an installed fallback covering the script. At the intended reading width, default to 10 pt bold for the main title and panel identifiers, 9 pt for axis names and legend titles, and 8 pt for ticks, legend entries and other text. Prefer dark essential text on a light background. A nearby colored mark or swatch can identify the category when its assigned color is too light for text. |
| Frame and guides | White background. Where conventional axes aid reading, use black left and bottom strokes of 0.5 pt, major ticks 2 pt long and 0.6 pt wide, 1 pt label padding and no grid by default. Adapt the frame to the coordinates. |
| Emphasis and spacing | Give the comparison the user cares about the clearest marks and enough room to read them. Keep supporting elements visible at lower contrast. Align positions that encode the same coordinate. Reserve clear space for compact, frameless keys near the marks they explain. |

Use a short main title if helpful. Omit subtitles and explanatory text below the figure. Reserve the lower margin for the x-axis name and its ticks. Put necessary keys above, beside or in a clear part of the figure. Put additional explanation in the response if needed. The [theme specimen](references/theme-specimen.pdf) shows the default type, strokes and palette at native size.

## Check the result

1. Compare the visible limits with required numeric positions and endpoints. Compare rendered encodings with their intended meanings. Check the actual scales used for marks and keys against the saved mappings. Use the [encoding checks](references/encoding-checks.md) or equivalent native comparisons.
2. Reopen each saved artifact at the chosen reading width. Check the actual page size and typography, and inspect boundaries and clearance around labels and keys. From the rendered figure, trace the comparison requested by the user and verify its answer and each required visual layer against the prompt and data. Correct issues, then reopen the revised file. The [PDF size check and review guide](references/figure-review.md) provide a repeatable way to find small type. Link the verified files in the response.
