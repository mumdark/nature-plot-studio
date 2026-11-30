# cnsplots visual theme

Use the final display size when judging type, stroke weight, spacing and color. The [theme specimen](theme-specimen.pdf) shows the defaults at its native page size. Use the saved project settings and any choices the user specifies for this figure. The baseline derives from cnsplots 0.5.0. [Upstream settings](https://cnsplots.farid.one/latest/settings.html) · [Axis styling](https://cnsplots.farid.one/latest/api/cnsplots.setup_ax.html)

## Theme details

| Element | Appearance at final size |
| --- | --- |
| Type | Try Helvetica, Helvetica Neue, Arial, then DejaVu Sans. Select an installed family that supports the actual characters. Use 10 pt bold for the main title and panel identifiers, 9 pt for axis names and legend titles, and 8 pt for ticks, legend entries and other text. Inspect minus signs, superscripts and non-Latin glyphs in the export. |
| Frame | On ordinary Cartesian coordinates, use 0.5 pt black left and bottom spines and a quiet background with the grid off. Keep or suppress individual boundaries according to what they identify. |
| Ticks | Use black 2 pt major ticks with 0.6 pt strokes and 1 pt of label padding. Start with horizontal labels. Keep units and precision consistent across comparable scales. |
| Marks | Judge fills, strokes and opacity against their immediate background. Give the information a reader needs first enough contrast to stand apart from guides. Resize symbols and keys together when a distinction disappears at the intended width. |
| Keys and spacing | Use frameless keys near the corresponding marks. The default key length is about 0.7 times legend type size, with a gap of 0.3 times that size before the text. Allow more room for a key with internal detail. In shared coordinates, align the data regions after laying out labels and keys. |

Keep the area below the figure for x-axis names and tick labels. Use a main title only when it helps identify the content. Put supplementary explanation in the response or a separately requested document.

Set physical dimensions before composing the figure. Compare the theme specimen at its native size and the figure at its intended reading size. Keep coherent spacing between related marks and their identifiers. When a guide needs its own region, reserve that space before rendering and recheck the final data region and guide positions after layout or cropping.

## Apply the theme

**Matplotlib.** Add this skill's `scripts/` directory to the import path. The [theme context](../scripts/theme_matplotlib.py) activates the saved settings before figure creation and restores the previous settings on exit. Supply the working project root separately from the destination. Create the destination directory if needed. Use a builder of your choice.

```python
import matplotlib.pyplot as plt
from theme_matplotlib import project_theme

with project_theme(project_root, update=scale_update) as state:
    fig = build_figure(state)
    try:
        fig.savefig(output_file)
    finally:
        plt.close(fig)
```

Omit `update` when using existing settings. A batch can build and save several figures within this context. Pass the registered colors to the marks and keys that represent each variable. Set any other global style before entering the context. Check the resulting figure when a library applies its own text, stroke or guide settings.

**ggplot2.** Initialize the [project registry](project-style.md) and source the [R adapter](../scripts/theme_ggplot2.R). Construct and render the figure inside the theme scope. Set the reader's intended dimensions and choose the device for the requested format.

```r
state <- jsonlite::read_json(file.path(project_root, ".plotskill", "style.json"))
with_cnsplot_theme(state$style, {
  p <- build_figure(state)
  ggplot2::ggsave(output_file, plot = p, width = width_mm, height = height_mm,
                  units = "mm", device = output_device)
})
```

When a function supplies a complete ggplot theme of its own, attach `+ theme_cnsplot(state$style)` to the returned object before applying any necessary local adjustments. The adapter uses ggplot2 3.4 or later.

**Other backends.** Read the same state and set native font, stroke, tick and guide properties in physical units. Bind the saved category colors by label and the saved continuous scale in data units. Check the exported object for defaults reapplied by a renderer, including text added automatically.
