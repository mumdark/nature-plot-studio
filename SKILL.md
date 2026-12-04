---
name: nature-plot-studio
description: >-
  Create, revise, audit, and export static charts and scientific figures.
  Use for 画图、作图、出图、数据可视化、科研绘图、论文配图、多面板图、改图、审图、统一配色 and submission-ready figures.
  Also use when asked to make or review a graphical abstract or a mechanism schematic.
  Applies a consistent visual theme and saves project colors in .plotskill/.
metadata:
  version: "2.2.13"
---

# Nature Plot Studio

## First: Select the skill version

Before planning each drawing task or loading any drawing resources, run the [version-selection instructions](references/upstream-sync.md) once. Use an available GitHub or Git tool to check the `main` commit of `mumdark/nature-plot-studio`. If it differs from the local version, select the complete snapshot for that commit. If the check or update cannot finish promptly, use the last complete local version. A batch checks once and uses one version throughout. Honor explicitly pinned versions and requests to work offline. When reading a selected snapshot, skip its version-selection section for this task and resolve its drawing instructions, references and scripts from that snapshot.

Choose the data preparation, representation, coordinates and layout from the user's question. Apply the cnsplots 0.5.0 visual theme to that design. Honor the requested output directory (create it if needed), names, dimensions and formats.

For graphical abstracts and schematics, use the requested drawing or image tools and apply the theme to editable text, strokes, spacing and color. Check depicted entities, arrows and labels against the brief and review the exported artifact at its intended size. Apply data and scale checks wherever the figure encodes data.

## Plan the required content and reading size

From the prompt and source data, identify the comparison the reader must be able to make and the layers, identifiers, and ranges it requires. For each required layer, decide where the requested scope will be visible, including across detail views or pages. Use these source expectations to check the finished figure independently of the plotting code.

Choose the plotting interface before writing layout code. For a figure whose layers share identities, coordinates, ordering or connections, first look for an available plotting function or compositor that manages those relationships together. Use it when it supports the required data and visual encoding. Check that its defaults preserve the requested analysis and scope, and pass precomputed inputs when needed. Apply the project theme through the returned figure, axes or styling hooks.

Build simple layers with native marks. For a custom composite, reuse supported parts and keep one authoritative layout for related layers. Reserve space for guides before final placement so they cannot resize one of several aligned regions independently. Retain the IDs, positions and connection arrays used for drawing and compare actual positions in the final canvas after guides and layout are applied.

Set the intended reading width before placing marks, labels and keys. Use the requested size or the destination's actual width when known. For an unspecified full-width paper figure, about 180 mm is a starting point. Budget space for the longest essential label, nearby keys and the main comparison. If they compete for space, consolidate repeated guides or redistribute content at that width. Keep related data regions aligned and preserve each requested comparison when using additional panels or pages.

Keep the chosen point sizes during layout. Use measured rows, columns or label blocks instead of fixed offsets for neighboring text. Run the automatic text check in the export path. If text still collides, reallocate space, wrap or stagger labels while preserving their meaning and anchors. Report any required text the available space cannot accommodate. See [fixed-size text layout](references/visual-theme.md#fixed-size-text-layout).

## Apply the project theme

Use the project directory named in the request as the root, falling back to the working directory when none is named. Resolve relative output paths against that same root. Initialize or merge `.plotskill/style.json` there with the [registry](references/project-style.md). Keep existing assignments across figures. User-specified settings take precedence within their stated scope.

- When color identifies categories, confirm what each value represents in the source, then compare the full known domain with the categories visible in this figure. Resolve technical identifiers to semantic categories when the source defines that relationship. Register a separate scope for each distinct variable and bind each mark and key to its label's saved color, including in subsets. For a new domain use Nature in order up to 10 labels. Above 10, use RGB interpolation of the ten RColorBrewer Paired anchors across the full domain. Reserve `categorical_default` for an explicitly requested project palette.
- Pass labels alone for automatic choices. Record colors inherited from data as `source data` and use the user assignment for an explicit user choice.
- For continuous color, choose a scale appropriate to the quantity. Share its units, limits, transform and color stops wherever the same values should look alike. Give missing values a distinct treatment when present.
- Apply the theme on each execution path that writes figures, including standalone and batch runs. Construct, annotate, lay out and export inside the active theme scope. Use the Matplotlib entry below with the skill's `scripts/` on the import path. In ggplot2, use `with_cnsplot_theme(state$style, { ... })` and bind the named scale. With a specialized renderer, set the equivalent font, stroke and guide properties on the objects it creates. See the [theme and adapter reference](references/visual-theme.md).

```python
from pathlib import Path
from theme_matplotlib import project_theme
from text_layout import save_figure

project_root = Path(project_directory).absolute()
destination = project_root / output_file
# Supply the variable's meaning and full label domain when color identifies categories.
request = {"categorical": {scope: {"description": meaning, "labels": list(domain)}}}
with project_theme(project_root, update=request) as state:
    colors = state["categorical"][scope]["colors"]
    fig = build_figure(data, colors, width_mm=reading_width)  # Agent-defined figure
    save_figure(fig, destination)  # Pass colored_text for deliberate text colors.
```

For exact user-specified project assignments, include their label-to-hex dictionary as `colors` in the scope request. With no new scales or settings, omit `update` and use the saved style.

## Style at reading size

| Element | Starting treatment |
| --- | --- |
| Text | Helvetica → Helvetica Neue → Arial → DejaVu Sans, with an installed fallback covering the script. Start with 10 pt bold for the main title, 9 pt for axis names and legend titles, and 8 pt for ticks, legend entries and other labels. Use pure black (`#000000`) for text, including titles and all axis and legend text. Use assigned category colors for direct group labels when readable and honor explicitly requested text colors. |
| Frame and guides | White background. Where conventional axes aid reading, use black left and bottom strokes of 0.5 pt, major ticks 2 pt long and 0.6 pt wide, 1 pt label padding and no grid by default. Adapt the frame to the coordinates. |
| Emphasis and spacing | Give the comparison the user cares about the clearest marks and enough room to read them. Keep supporting elements visible at lower contrast. Align positions that encode the same coordinate. Reserve clear space for compact, frameless keys near the marks they explain. |

Use one short main title when helpful and center it on the final canvas. Use short content labels when panels need identifying. Omit subtitles, alphabetic or numeric panel tags, and explanatory text below the figure. Keep the bottom margin for the x-axis name, units and tick labels. Put keys above, beside or inside a reserved region. Put explanations of methods and sources outside the figure. Omit decorative dots and terminal periods in titles and short display labels. Preserve punctuation needed for data, names, units and statistics. The [theme specimen](references/theme-specimen.pdf) shows the default type, strokes and palette at native size.

## Verify before delivery

1. **Resolved structure.** Once layout is final, run the applicable [encoding checks](references/encoding-checks.md) or equivalent native comparisons: required IDs and bounds, positions shared across layers, and connection identities and attachment positions. Check interval conflicts only in regions intended for exclusive occupancy. Expected values come from the requested data or authoritative layout; observed values come from the actual drawing inputs after reordering and transforms. Do not compare two copies of the expectations. Keep legitimate overlap and repeated relationships.
2. **Encodings.** Compare the mappings used by marks and keys, including colors, scales, sizes and line widths. Preserve measured zeros, missing values and exclusions. Reuse the existing mapping checks and project registry.
3. **Reading size and theme.** Run the existing text, title and color checks on export at the planned width, keeping the chosen point sizes. Check effective type size against the final canvas. A passing native text check does not need a second PDF overlap pass. Use the [export review guide](references/figure-review.md) when inspecting existing artifacts or when native geometry is unavailable.
4. **Delivery.** Confirm successful export to each requested file. Correct the implicated layout or mapping and repeat only the affected checks and export. State any required property that could not be verified. These checks do not certify occlusion, arbitrary path shape or visual quality; use targeted artifact review when that remains uncertain or the user requests it.

Run structural checks in memory once per finalized layout, reusing bulk arrays and indexes. They require no extra render, screenshot or review agent. Do not add a fixed redraw loop. If a backend resolves coordinates only while rendering, collect the needed arrays during that existing render and check before publishing the file. Recheck whenever later changes invalidate the checked geometry.
