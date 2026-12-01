# Check coverage and mappings

Run the applicable checks once the backend has resolved the layers, limits and mappings. The [helper](../scripts/check_encoding.py) accepts ordinary Python values and raises an error with the affected identifiers. Derive expected values from the prompt, source or registry and observed values from the built figure as indicated below.

| Check | From the requested data or project | From the figure |
| --- | --- | --- |
| `check_required_ids(required, observed)` | Required identifiers for a layer or view, at the intended level of aggregation | Identifiers represented by the resolved marks in that layer or view. Repeated marks for the same identifier are allowed. |
| `check_visible_range(positions, limits)` | Pairs of identifier and required numeric position in this view, including endpoints for values with extent | Actual final limits in the same units. Either axis direction works. |
| `check_category_colors(labels, applied, registered, overrides=...)` | Required category labels from the data and `state["categorical"][scope]["colors"]`. Omit `overrides` unless the user supplied figure-local colors. | `applied` maps labels to the base colors actually bound to these marks. Read them from the built layer when the backend can remap them. |

Check each required layer at its own resolution. A layer can reach both endpoints while omitting interior identifiers. For a detail view, check the specified window, then check full coverage across the views that jointly provide it. Include endpoints for extents and apply transformations consistently to coordinates and limits. Resolve the treatment of missing and zero values before checking the expected encodings.

For colors, convert the resolved base colors to `#RRGGBB` or `#RRGGBBAA` in the backend. Keep independent layer opacity separate. A displayed subset can use a larger registry. If several layers encode the same variable, check each mapping against the registry and confirm that the rendered guides identify the variable and its categories unambiguously. At reading size, check that the required distinctions are visible even if the assigned values are technically different.

For other quantitative encodings, compare representative source values with the resolved marks and guide using the same units, transform, and size or stroke calculation. Include zero, missing or boundary values where they matter. A geometric encoding for a quantity should reflect that mapping through its actual area, height or width.

In Python, import these functions from `check_encoding` on the skill's scripts path. From another backend, pass named arguments as a JSON object on stdin to `python path/to/check_encoding.py CHECK` with `CHECK` set to `coverage`, `range` or `colors`. Use strings or numbers for identifiers in JSON. Success returns status 0. Review the exported file for visible labels, occlusion and edge clipping. An in-range mark can still be obscured.
