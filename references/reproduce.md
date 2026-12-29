# Reproduce a reference figure

Use the identified figure or panel as the design specification. Follow the user's target data and requested changes. Preserve all other observable choices except for [project colors](project-style.md#reuse-and-reproduce) and adaptations required to represent the target data faithfully.

## Find the original implementation when possible

Check clearly related local files first. When the user supplies a paper, DOI, repository or reliable public source clues, check the article's code availability statement, supplements and linked repositories for the matching figure or panel. Respect offline requests and keep private data local. Avoid broad searches for an anonymous image.

Verify the figure identifier, data mapping and output against the reference. Inspect retrieved code and its effects before execution. If matching original code is usable and the user permits reuse, follow [Reuse](reuse.md). Otherwise use any relevant partial implementation or method notes and continue from the reference. A missing or inaccessible source need not block a visual reconstruction.

## What to match

- Recover proportions, panel bounds, alignment, whitespace, geometry, ordering, connections, axes and scale transforms. Match typography, frames, strokes, background, guides, symbols and annotation placement. Prefer measurable vector or text properties where available. Infer missing details conservatively from adjacent elements.
- Map actual data to the intended visual channels. Choose a suitable library and its native layout where possible. Retain the reference's design, including any panel labels, nonblack text or subtitles. Do not add explanatory text or style it with Create defaults. Use project group colors for both marks and keys.
- Recalculate data-dependent labels, counts, statistics and relationships from the target data. Adapt ranges, space and key layout only as necessary. Avoid invented values, forced agreement with old results or embedding the reference as the reconstructed plot. With an image alone, distinguish recoverable structure from estimated values and request missing data when exact results depend on them.

## Check fidelity

Compare the exported result to the intended reference at comparable sizes. Check structure, proportions, type hierarchy, axes, guides, required content and the resolved color mapping. Account for intentional project overrides and target-data differences. Use available geometry and [encoding checks](encoding-checks.md) as appropriate, then inspect uncertain details directly. Correct specific discrepancies without fixed redraw cycles or another review agent. Confirm the requested files open. Mention relevant sources, approximations and unresolved differences in the reply.
