# Project style and palettes

Use the working project root for `.plotskill/style.json`, including when figures go to a separate destination. The [registry utility](../scripts/project_style.py) initializes it or merges a partial update under a lock. Reuse the returned state for drawing and review its warnings. The command line works with any rendering backend.

```sh
python path/to/nature-plot-studio/scripts/project_style.py --project path/to/project
python path/to/nature-plot-studio/scripts/project_style.py --project path/to/project --update style-update.json
```

Pass `--update -` to read JSON from stdin. A literal JSON object is also accepted when the shell preserves its quoting. A file path avoids shell escaping. Omit the update to initialize or load the defaults and saved state. The output includes `path`, `warnings` and `state`. Use this utility for writes so unrelated entries survive concurrent changes.

Saved font sizes take precedence. To apply the current sizes to an existing project, pass `{"style":{"body_pt":8,"title_pt":10,"axis_title_pt":9,"legend_title_pt":9,"tick_pt":8,"legend_pt":8}}` as an update. Category assignments are kept when updating style.

## Categorical colors

Use one project-wide dictionary keyed by exact group name. The saved `groups` maps names directly to hex colors. `group_sources` records provenance. No variable identifier is needed. Register the full known set for a comparison, even if this figure only shows a subset. Use the returned mapping after registration.

```python
request = {"groups": {"labels": list(domain_labels)}}
state = update_project(project_root, request)["state"]
mark_colors = [state["groups"][label] for label in visible_labels]
```

In R, call the same registry CLI and use `unlist(state$groups, use.names = TRUE)[as.character(visible_labels)]`. Match marks and legends by name, never by index. Use the same project root even when exporting elsewhere.

1. Only explicit user recoloring changes a saved assignment. Pass those exact pairs in `groups.colors`. For a requested full remap, resolve the user's palette against the intended ordered labels and pass those pairs. Keep single-figure overrides out of the registry.
2. Preserve every saved color, including automatic colors, across new files, changed column names, ordering and subsets. Never infer a new identity from a variable name. Preserve case, punctuation and meaningful whitespace. Resolve aliases only from documented equivalence.
3. For new names, pass metadata as `groups.data_colors`. Set `categorical_default` with `name` and ordered hex `colors` only for a user-specified project palette. It supplies unused colors for remaining new groups. Set it to `null` to clear the default without recoloring.
4. Fill gaps in registration order using Nature for up to 10 groups or RGB interpolation of the ten Paired anchors for larger comparisons. Unrelated project entries do not count. If previously separate groups share a color, preserve it and add another distinguishing cue or request an explicit change.

Legacy `categorical` entries are imported automatically. Older scripts can still register labels through the old interface. Their mappings follow the same project-wide locks. If a name has conflicting historical colors, keep both records and ask which color to use before drawing that group. Other groups remain usable. Resolve with an explicit `groups.colors` assignment. Continuous scales stay separate by quantity.

## Shared continuous scales

Store one entry under `continuous[scope]` for a quantity shared across figures. Specify `stops` as a list of objects containing a numeric `value` and a hex `color`, in strictly increasing value order. Endpoints define the bounds. A supplied `limits` pair must match them. Use `label` for the guide, `breaks` for increasing tick values within the bounds and `na_color` for missing values. A meaningful `center` should coincide with an interior stop.

Use `transform: "log10"` for a positive logarithmic scale or the default `"linear"`. Both adapters interpolate the specified colors in RGB after transforming stop positions, clamp finite out-of-bounds values to endpoint colors, and use the missing color for invalid inputs. Reuse the entire scale for marks and keys intended for comparison.

- In Python, `cmap, norm = continuous_scale(state["continuous"][scope])` from `theme_matplotlib` supplies the rendering pair. Pass both to the chosen backend objects.
- In R, `scale_cnsplot_continuous(state$continuous[[scope]], aesthetic = channel)` from the R adapter supplies the ggplot2 scale. Set `channel` to the active aesthetic.
- For legacy entries that only name a backend palette, add exact stops in data units when sharing the scale across backends.

## Reuse and Reproduce

This section applies only to inherited designs. Use the [registry](../scripts/project_style.py) directly, without the Create theme or export wrapper. Use the user's project root, defaulting to the original working directory, even when running a script elsewhere. Initialize a missing registry and retain the existing one. Do not replace its style with the script's or image's typography, sizes or decorations.

Use exact group names in `groups.labels` for the full target comparison. Select one field, even when the mapping is empty. For Reuse use `groups.code_colors` from the original implementation. For Reproduce use `groups.reference_colors` from the identified marks and keys. Supply reliable label-to-hex pairs only. Omit uncertain correspondences. Do not copy the reference's entire palette without matching the labels.

The first applicable source determines the group color.

1. The user's explicit change, limited to the requested scope. Use `groups.colors` for persistent user assignments only. Apply a one-figure override to that figure's marks and keys without storing the override.
2. The saved project group assignment, including previously generated colors.
3. An unused color from the user-defined project palette (`categorical_default`).
4. The matched original code or reference color.
5. The target data's `groups.data_colors`.
6. Nature for up to 10 target groups, otherwise Paired interpolation.

Resolve colors before rendering and save the same request after a successful export. In Python, pass the inherited mapping to `update_project`.

```python
from project_style import update_project

field = {"reuse": "code_colors", "reproduce": "reference_colors"}[mode.lower()]
request = {"groups": {"labels": list(domain), field: inherited_colors}}
preview = update_project(project_root, request, preview=True)
by_label = preview["state"]["groups"]
# Bind by_label to the original marks and keys, then export and verify.
saved = update_project(project_root, request)
```

For other backends use the registry CLI with `--preview`, then submit the same update without that flag after success. Check warnings and compare the colors actually drawn to the saved map. If a concurrent writer changed a relevant assignment, reconcile just that output. No groups means no categorical imports. A plain registry load suffices.

Leave text, borders, backgrounds, decoration and unrelated scientific color conventions intact. For continuous color reuse a saved scale only for the same quantity, units and transform, with a suitable range. Never silently clip new data to an old range. Keep incompatible scales separate.
