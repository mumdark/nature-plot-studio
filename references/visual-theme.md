# cnsplots visual theme

Use the final display size when judging type, stroke weight, spacing and color. The [theme specimen](theme-specimen.pdf) shows the defaults at its native page size. Use the saved project settings and any choices the user specifies for this figure. The baseline derives from cnsplots 0.5.0. [Upstream settings](https://cnsplots.farid.one/latest/settings.html) · [Axis styling](https://cnsplots.farid.one/latest/api/cnsplots.setup_ax.html)

## Theme details

| Element | Appearance at final size |
| --- | --- |
| Type | Try Helvetica, Helvetica Neue, Arial, then DejaVu Sans. Use 10 pt bold for the main title, 9 pt for axis names and legend titles, and 8 pt for ticks, legend entries and other labels. Use opaque black for ordinary text. A direct category label can use its saved color when readable. Honor colors the user explicitly requests for text. |
| Frame | On ordinary Cartesian coordinates, use 0.5 pt black left and bottom spines and a quiet background with the grid off. Keep or suppress individual boundaries according to what they identify. |
| Ticks | Use black 2 pt major ticks with 0.6 pt strokes and 1 pt of label padding. Start with horizontal labels. Keep units and precision consistent across comparable scales. |
| Marks | Judge fills, strokes and opacity against their immediate background. Give the information a reader needs first enough contrast to stand apart from guides. Resize symbols and keys together when a distinction disappears at the intended width. |
| Keys and spacing | Use frameless keys near the corresponding marks. The default key length is about 0.7 times legend type size, with a gap of 0.3 times that size before the text. Allow more room for a key with internal detail. In shared coordinates, align the data regions after laying out labels and keys. |

Center a single optional main title on the final figure canvas. Identify panels with short content names when needed. Omit subtitles and panel tags. Write short labels without decorative dots or terminal periods. Preserve source names, decimals, abbreviations and scientific notation. Reserve the area below the figure for the x-axis name, units and ticks. Put essential keys beside the marks or in another reserved region above the bottom margin. Put supplementary prose in the response or requested figure legend.

Set physical dimensions before composing the figure. Compare the theme specimen at its native size and the figure at its intended reading size. Keep coherent spacing between related marks and their identifiers. When a guide needs its own region, reserve that space before rendering and recheck the final data region and guide positions after layout or cropping.

## Fixed-size text layout

Group related strings into measured rows or columns and reserve their space in the panel layout. Use the final font properties and a small physical gap, about 2 pt for stacked labels. Keep each required identifier tied to its data coordinate. Prefer local changes when crowded: stagger ticks perpendicular to the axis, wrap or split guide columns, or reallocate the neighboring margin. Use an extra row or page when the requested format allows. Keep the original point sizes and all required labels.

- **Matplotlib.** Use native layout for axes and legends. For custom blocks, `pack_labels([(label, text_properties), ...], gap_pt=2)` in [text_layout.py](../scripts/text_layout.py) returns an offset box. Place it in a reserved region with `AnchoredOffsetbox`. Use `direction="horizontal"` for adjacent labels and nest native packers for rows and columns. The output renderer measures the children at their chosen sizes. Pass additional space to the layout when the measured block exceeds its region.
- **ggplot2 and grid.** Use `grobWidth`, `grobHeight` and `unit.pmax` for custom label rows and columns on the output device. Use `guide_axis(n.dodge = 2)` or more guide columns when needed. Set the device size before measuring.

The export check covers intersecting text and page edges. Keep any deliberately overlapping artistic text explicit. Where a backend lacks automatic text geometry, report that limitation or verify the PDF text with [the export inspector](figure-review.md#export-details). When a check fails, adjust the implicated group and repeat the export only as needed. Use the diagnostics to report conflicts that cannot fit the fixed size.

## Apply the theme

When a plotting function owns several related layers, keep its layout and use its styling hooks or returned objects to apply the project theme. Verify its actual data mappings after any built-in sorting, grouping or transformations. If adding a guide to aligned regions, reserve a dedicated region for it or have the layout allocate its space for all affected regions together. Compare final positions in the exported coordinate frame after adding guides and applying layout or cropping. Shared input order alone does not establish alignment.

**Matplotlib.** Add this skill's `scripts/` directory to the import path. The [theme context](../scripts/theme_matplotlib.py) activates the saved settings before figure creation and restores the previous settings on exit. Supply the working project root separately from the destination. Create the destination directory if needed. Use a builder of your choice.

```python
import matplotlib.pyplot as plt
from theme_matplotlib import project_theme
from text_layout import save_figure

with project_theme(project_root, update=scale_update) as state:
    fig = build_figure(state)
    try:
        save_figure(fig, output_file)
    finally:
        plt.close(fig)
```

Omit `update` when using existing settings. A batch can build and save several figures within this context. Pass the registered colors to the marks and keys that represent each variable. Set any other global style before entering the context. Check the resulting figure when a library applies its own text, stroke or guide settings.

Use `fig.suptitle(title, x=0.5, ha="center")` for the figure-level title and reserve room for it at the top. Keep asymmetric content margins inside the chosen canvas. If cropping changes the canvas center, adjust the layout or title before re-exporting. Use native panel titles for short content names. Pass custom title or heading artists as `text_roles={artist: "title"}` or `"heading"` so the same rules apply. If auditing an existing builder, give known unwanted text the appropriate `subtitle`, `panel_tag`, `caption` or `footer` role to report it. Keep literal data labels out of presentation roles.

`save_figure` checks native text from the output backend's existing `savefig` draw and publishes only a passing file. Pass `colored_text=(artist, ...)` for the specific group labels or other user-authorized text colors. Use `ignore_text` for intentional text overlap. Renderers that paint outside Matplotlib text artists need native checks.

**ggplot2.** Initialize the [project registry](project-style.md) and source the [R adapter](../scripts/theme_ggplot2.R). Construct and render the figure inside the theme scope. Set the reader's intended dimensions and choose the device for the requested format.

```r
state <- jsonlite::read_json(file.path(project_root, ".plotskill", "style.json"))
with_cnsplot_theme(state$style, {
  p <- build_figure(state)
  ggsave_checked_pdf(output_file, p, inspector = file.path(skill_dir, "scripts", "inspect_pdf.py"),
                     width = width_mm, height = height_mm, units = "mm", device = output_device)
})
```

Set the main title with `labs(title = ...)` and use equal left and right outer margins for page centering. The PDF example checks the visible single-line main title and text overlap in the same pass. For an explicitly requested color on main titles, pass `allow_colored_title = TRUE`. For a batch with shared device settings, pass a vector of filenames and a list of plots to start the inspector once. Use the native text geometry for other R formats. When a plotting function supplies its own theme, attach `+ theme_cnsplot(state$style)` before local adjustments. The adapter uses ggplot2 3.4 or later.

**Other backends.** Read the same state and set native font, stroke, tick and guide properties in physical units. Bind the saved category colors by label and the saved continuous scale in data units. Check the exported object for defaults reapplied by a renderer, including text added automatically.
