---
name: nature-plot-studio
description: >-
  Create, revise, audit, and export static charts and scientific figures.
  Use for 画图、作图、出图、数据可视化、科研绘图、论文配图、多面板图、改图、审图、统一配色 and submission-ready figures.
  Also use when asked to make or review a graphical abstract or a mechanism schematic.
  Applies a consistent visual theme and saves project colors in .plotskill/.
metadata:
  version: "2.0.9"
---

# Nature Plot Studio

Choose the data preparation, representation, coordinates and layout from the user's question. Apply the cnsplots 0.5.0 visual theme to that design. Honor the requested output directory (create it if needed), names, dimensions and formats.

For graphical abstracts and schematics, use the requested drawing or image tools and apply the theme to editable text, strokes, spacing and color. Check depicted entities, arrows and labels against the brief and review the exported artifact at its intended size. Apply data and scale checks wherever the figure encodes data.

## Plan the required content and reading size

From the prompt and source data, identify the comparison the reader must be able to make and the layers, identifiers, and ranges it requires. For each required layer, decide where the requested scope will be visible, including across detail views or pages. Use these source expectations to check the finished figure independently of the plotting code.

Set the intended reading width before placing marks, labels and keys. Use the requested size or the destination's actual width when known. For an unspecified full-width paper figure, about 180 mm is a starting point. Budget space for the longest essential label, nearby keys and the main comparison. If they compete for space, consolidate repeated guides or redistribute content at that width. Keep related data regions aligned and preserve each requested comparison when using additional panels or pages.

## Apply the project theme

Use the project directory named in the request as the root, falling back to the working directory when none is named. Resolve relative output paths against that same root. Initialize or merge `.plotskill/style.json` there with the [registry](references/project-style.md). Keep existing assignments across figures. User-specified settings take precedence within their stated scope.

- When color identifies categories, confirm what each value represents in the source, then compare the full known domain with the categories visible in this figure. Resolve technical identifiers to semantic categories when the source defines that relationship. Register a separate scope for each distinct variable and bind each mark and key to its label's saved color, including in subsets. For a new domain use Nature in order up to 10 labels. Above 10, use RGB interpolation of the ten RColorBrewer Paired anchors across the full domain. Reserve `categorical_default` for an explicitly requested project palette.
- Pass labels alone for automatic choices. Record colors inherited from data as `source data` and use the user assignment for an explicit user choice.
- For continuous color, choose a scale appropriate to the quantity. Share its units, limits, transform and color stops wherever the same values should look alike. Give missing values a distinct treatment when present.
- Apply the theme on each execution path that writes figures, including standalone and batch runs. Construct, annotate, lay out and export inside the active theme scope. Use the Matplotlib entry below with the skill's `scripts/` on the import path. In ggplot2, use `with_cnsplot_theme(state$style, { ... })` and bind the named scale. With a specialized renderer, set the equivalent font, stroke and guide properties on the objects it creates. See the [theme and adapter reference](references/visual-theme.md).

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

## Verify before delivery

1. **Content.** Reopen each saved artifact. Verify that every required layer, label and range is visible where planned, including labels on shared coordinates. Read a representative comparison directly from the export and verify it against the source data. For dense layers, compare required IDs or endpoints with the resolved marks as well as checking the rendered view.
2. **Encodings.** Compare the mappings used by the marks and keys, including colors, scales, sizes and line widths. Preserve the distinction between measured zeros, missing values and excluded data. Read each color within its variable's own key. Use the [encoding checks](references/encoding-checks.md) or equivalent native comparisons.
3. **Reading size.** Inspect every page at the planned width using its actual exported dimensions. Check effective type size, clearance, contrast and alignment. Reallocate space when an essential label or guide becomes hard to read.
4. **Realized theme.** Compare representative exported fonts, text roles and applicable strokes and frames with the resolved project theme and user settings. Check for local overrides and renderer defaults when these differ. Use the [export review guide](references/figure-review.md) for PDF readback and visual checks. Correct issues, reopen the revised file and link the verified deliverables.
