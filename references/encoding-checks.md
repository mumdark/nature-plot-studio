# Check resolved structure and mappings

Run applicable checks once the backend has resolved the layers, limits and mappings. The [helper](../scripts/check_encoding.py) uses ordinary Python values and no rendering or extra dependencies. Functions return `None` on success and raise `ValueError` on a failed check. New structural checks report counts and at most five examples.

Expected values come from the prompt, source, registry or authoritative layout. Observed values come from the arrays actually passed to drawing after sorting, transformation and endpoint allocation. If the backend subsequently changes those arrays, read its resolved results. Checking the source table twice cannot detect a rendering error. Keep the same arrays available for bulk comparisons; avoid per-artist calls or recalculating the layout.

| Check | From the requested data or project | From the figure |
| --- | --- | --- |
| `check_required_ids(required, observed)` | Required identifiers for a layer or view, at the intended level of aggregation | Identifiers represented by the resolved marks in that layer or view. Repeated marks for the same identifier are allowed. |
| `check_visible_range(positions, limits)` | Required identifiers and extents for the view | `(ID, position)` rows from their actual resolved positions, and final limits in the same units. Include both endpoints of extents. Either axis direction works. |
| `check_category_colors(labels, applied, registered, overrides=...)` | Required category labels from the data and `state["categorical"][scope]["colors"]`. Omit `overrides` unless the user supplied figure-local colors. | `applied` maps labels to the base colors actually bound to these marks. Read them from the built layer when the backend can remap them. |
| `check_aligned_positions(reference, observed, *, tolerance, units)` | `(ID, position)` rows for the required shared objects in their authoritative resolved layout | `(ID, position)` rows from another layer in the same coordinate frame. Extra observed IDs are allowed. |
| `check_connections(expected, observed, *, directed=True)` | `(connection_ID, source_ID, target_ID)` rows for the required relationships in the scoped layer | Rows describing the actual assigned endpoint objects. Missing, unexpected or incorrectly attached relationships fail. |
| `check_disjoint_intervals(intervals, *, tolerance, units)` | The requirement that objects occupy separate regions | `(region_ID, interval_ID, start, end)` rows of actual allocated extents, checked within each region only. |

## Coordinates, identity and attachment

For alignment, IDs must be unique within each input. Compare by ID, not row order. Give repeated occurrences distinct IDs when they need separate positions. Reference IDs define the required shared subset. Use finite scalar coordinates; check each relevant coordinate component separately. Convert both layers into a common frame using their actual transforms, including axis direction and final panel placement. Identical data values in differently placed axes are not evidence of alignment.

Supply `tolerance` explicitly in the named `units`, for example normalized positions or physical points. Use zero for exact integer positions; use a small tolerance justified by the transform for floating-point positions. The helper does not convert units or choose a universal pixel threshold. Non-finite values, duplicate IDs and absent required coordinates fail.

Each connection has a unique connection ID. Distinct IDs may share the same source and target, and self-connections and many-to-one relationships are valid. `directed=False` permits reversal of a connection's endpoint order. IDs must refer to the assigned endpoint objects, not be copied from expected rows without checking the assignment. Identity checks alone do not prove geometric attachment: compare resolved attachment and actual path endpoint positions with `check_aligned_positions`, or endpoint coordinates with their allowed region using `check_visible_range`. Retain the backend's assigned endpoint coordinates instead of traversing or intersecting paths. If attachment geometry is unavailable, report that limitation.

Run interval checks only for declared exclusive occupancy. Intentional overlays and crossings are valid and need no interval check. Inputs use increasing start/end coordinates; convert reversed axes consistently, and split periodic wraparound extents at a common seam before checking. Separate regions may overlap numerically. Touching boundaries and overlaps no greater than the supplied tolerance pass. Zero-width intervals have no conflicting interior. Unsorted inputs are allowed. The scan reports offending intervals, not the potentially quadratic number of overlapping pairs.

Check each required layer at its own resolution. A layer can reach both endpoints while omitting interior identifiers. For a detail view, check the specified window, then check full coverage across the views that jointly provide it. Include endpoints for extents and apply transformations consistently to coordinates and limits. Resolve the treatment of missing and zero values before checking the expected encodings.

For colors, convert the resolved base colors to `#RRGGBB` or `#RRGGBBAA` in the backend. Keep independent layer opacity separate. A displayed subset can use a larger registry. If several layers encode the same variable, check each mapping against the registry and confirm that the rendered guides identify the variable and its categories unambiguously. At reading size, check that the required distinctions are visible even if the assigned values are technically different.

For other quantitative encodings, compare representative source values with the resolved marks and guide using the same units, transform, and size or stroke calculation. Include zero, missing or boundary values where they matter. A geometric encoding for a quantity should reflect that mapping through its actual area, height or width.

## Invocation and cost

In Python, import only the needed functions from `check_encoding`. From other backends, use equivalent native comparisons on the existing arrays, or pass JSON on stdin to `python path/to/check_encoding.py CHECK`. The single-check commands `coverage`, `range` and `colors` retain their argument format; new commands are `alignment`, `connections` and `intervals`. Use string or number IDs in JSON and arrays of rows to preserve ID types. Check only applicable nonempty layers.

Use `batch` to send several checks in one process. Its input is a list of jobs with `check`, `args` and optional `name`:

```json
[
  {"check": "alignment", "name": "shared positions", "args": {
    "reference": [["item1", 0.2], ["item2", 0.8]],
    "observed": [["item2", 0.8], ["item1", 0.2]],
    "tolerance": 0.000001, "units": "normalized position"
  }},
  {"check": "connections", "args": {
    "expected": [["link1", "item1", "item2"]],
    "observed": [["link1", "item1", "item2"]]
  }}
]
```

The CLI returns status 0 on success and 1 on failed or invalid input. A batch runs all supplied jobs and reports the failed count with bounded examples. Check arrays before publishing the export, or capture them during the existing render if layout is deferred. Recheck only when subsequent changes invalidate the resolved result. Do not launch one process per object or add a render to obtain data already available.

Coverage, alignment and connections use linear scans and indexes. Exclusive intervals use grouped sorting and a scan; already ordered inputs benefit from the native sort. No check compares every pair of objects. Empty inputs are not evidence that required content exists. An in-range mark can still be occluded, and valid endpoints do not guarantee good path shapes. These helpers verify the supplied structure, not overall appearance. State missing verification evidence rather than claiming a full pass.
