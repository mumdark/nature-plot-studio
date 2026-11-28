# Check what the renderer received

Use these checks where the figure uses a numeric viewport or categorical colors. Run them once the backend has resolved limits and mappings. The [helper](../scripts/check_encoding.py) accepts ordinary Python values and raises an error with the affected identifiers. Choose each input independently from the source or the renderer as indicated below.

| Check | From the requested data or project | From the figure |
| --- | --- | --- |
| `check_visible_range(positions, limits)` | Pairs of identifier and required numeric position in this view, including endpoints for values with extent | Actual final limits in the same units. Either axis direction works. |
| `check_category_colors(labels, applied, registered, overrides=...)` | Required category labels from the data and `state["categorical"][scope]["colors"]`; omit `overrides` unless the user supplied figure-local colors | `applied` maps labels to the base colors actually bound to these marks. Read them from the built layer when the backend can remap them. |

For a numeric view, use the intended population after the chosen filtering or aggregation. Include the required extremes. Apply transformations consistently to coordinates and limits. For an intentional detail view, check its specified window; check broader coverage on the view intended to provide it. A nonfinite required position raises an error. Handle missingness according to the figure's intended encoding before calling the check.

For colors, convert the resolved base colors to `#RRGGBB` or `#RRGGBBAA` in the backend. Keep independent layer opacity separate. A displayed subset can use a larger registry. If several layers encode the same variable, check each mapping. Using the registry itself as the observed mapping would only compare the expected value to itself.

In Python, import these functions from `check_encoding` on the skill's scripts path. Another backend can run the same checks by sending the function arguments as a JSON object on standard input to `python path/to/check_encoding.py range` or `python path/to/check_encoding.py colors`. Success returns status 0. On failure, correct the discrepancy and rerun. Finally inspect the export for occlusion, edge clipping of strokes or glyphs, and label placement; a coordinate inside the window can still be difficult to see.
