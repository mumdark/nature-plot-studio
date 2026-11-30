# Project style and palettes

Use the working project root for `.plotskill/style.json`, including when figures go to a separate destination. The [registry utility](../scripts/project_style.py) initializes it or merges a partial update under a lock. Reuse the returned state for drawing and review its warnings. The command line works with any rendering backend.

```sh
python path/to/nature-plot-studio/scripts/project_style.py --project path/to/project
python path/to/nature-plot-studio/scripts/project_style.py --project path/to/project --update style-update.json
```

Pass `--update -` to read JSON from stdin. A literal JSON object is also accepted when the shell preserves its quoting. A file path avoids shell escaping. Omit the update to initialize or load the defaults and saved state. The output includes `path`, `warnings` and `state`. Use this utility for writes so unrelated entries survive concurrent changes.

Saved font sizes take precedence. To apply the current sizes to an existing project, pass `{"style":{"body_pt":8,"title_pt":10,"axis_title_pt":9,"legend_title_pt":9,"tick_pt":8,"legend_pt":8}}` as an update. Category assignments are kept when updating style.

## Categorical colors

Choose a stable scope name for the variable that color represents. Register its full known domain in a stable order before drawing subsets. Different variables can have distinct scopes even if some category names coincide. Make each key's meaning clear wherever it appears.

```python
scale_update = {
    "categorical": {
        scope: {"description": meaning, "labels": list(domain_labels)}
    }
}
```

Supply `scope` and `meaning` as strings and `domain_labels` as the ordered category names (strings). Pass this update to the [theme adapter](visual-theme.md), or call `update_project(project_root, scale_update)` from `project_style` and take the returned `state`. For each displayed label, use the exact color assigned to that label.

```python
by_label = state["categorical"][scope]["colors"]
mark_colors = [by_label[label] for label in visible_labels]
```

In R, `unlist(state$categorical[[scope]]$colors)` gives the equivalent named vector. Use the same assignments for marks and their keys. Restrict overrides to the scope the user specified.

| Choice | Registration behaviour |
| --- | --- |
| Automatic | Omit `categorical_default` and scope `palette`. A fresh domain of up to 10 labels uses ordered Nature. A larger domain receives RGB interpolation of the ten Paired anchors, equivalent to `grDevices::colorRampPalette(RColorBrewer::brewer.pal(10, "Paired"))(n)`. Domain growth preserves existing assignments. |
| Explicit project palette | Send `categorical_default` with `name` and ordered hex `colors`. This supplies new assignments in scopes without their own palette. A short palette yields a warning and automatic fallback. Set it to `null` to resume automatic assignment. An existing assignment keeps its color until explicitly recolored. |
| Explicit scope palette | Set `palette` on that categorical scope with an ordered list of hex colors. This replaces its assignments in registration order. Include any exact label overrides to retain in the same update. |
| Exact label choice | Send a label-to-hex dictionary in the scope's `colors`. The default source for explicit colors is the user. For colors supplied by input metadata or by the agent, set `color_source` to `"source data"` or `"agent assignments"`, respectively. The utility tracks origin per label and protects higher-priority choices. |
| Single-figure choice | Apply the requested local override to the marks and the corresponding key for this figure. |

The interpolator accepts any category count. At large counts, neighboring or repeated colors can require an additional distinguishing cue at the intended reading width. For an explicit change to shared existing assignments, regenerate earlier exports covered by the user's request.

## Shared continuous scales

Store one entry under `continuous[scope]` for a quantity shared across figures. Specify `stops` as a list of objects containing a numeric `value` and a hex `color`, in strictly increasing value order. Endpoints define the bounds. A supplied `limits` pair must match them. Use `label` for the guide, `breaks` for increasing tick values within the bounds and `na_color` for missing values. A meaningful `center` should coincide with an interior stop.

Use `transform: "log10"` for a positive logarithmic scale or the default `"linear"`. Both adapters interpolate the specified colors in RGB after transforming stop positions, clamp finite out-of-bounds values to endpoint colors, and use the missing color for invalid inputs. Reuse the entire scale for marks and keys intended for comparison.

- In Python, `cmap, norm = continuous_scale(state["continuous"][scope])` from `theme_matplotlib` supplies the rendering pair. Pass both to the chosen backend objects.
- In R, `scale_cnsplot_continuous(state$continuous[[scope]], aesthetic = channel)` from the R adapter supplies the ggplot2 scale. Set `channel` to the active aesthetic.
- For legacy entries that only name a backend palette, add exact stops in data units when sharing the scale across backends.
