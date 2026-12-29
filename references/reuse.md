# Reuse existing plotting code

Use the actual script, notebook, function or workflow the user identifies. Choose how to run it in its original backend. When a reference is also available, use it to identify the correct entry point and check the output. Do not rewrite equivalent plotting code, switch libraries, refactor the source or silently change the analysis.

## What to preserve

- Keep the original data processing, mark geometry, layout, axes, guides, type hierarchy, background and annotations. Preserve the original export dimensions, units, aspect, resolution, cropping and formats when specified. Otherwise keep the original renderer's behavior. Do not impose a default width.
- Retain existing design elements. Do not introduce or remove titles, subtitles, captions, panel letters, statistics, legends or embellishments unless requested. Update data-dependent content through the original computation. Do not carry over hard-coded results from a different dataset.
- Apply [project colors](project-style.md#reuse-and-reproduce) to corresponding data groups and keys. Use the original renderer and export path. Do not inject the Create theme or its title, text-color or size requirements.

## Limits on adaptations

Prefer existing inputs, parameters and configuration. Adjust the environment, dependencies, working directory and paths as needed. Map input columns only when their meanings and units agree. Respect the requested destinations and protect unrelated files.

For more or longer labels, additional groups or a changed data range, first keep the original size and type. If content would be hidden or collide, allow local spacing or margin changes, then grow only the necessary dimension, extend the original layout or reflow the affected key. Adjust only the affected type sizes as a last resort, preserving the hierarchy. Keep the original scale semantics and any user-fixed dimensions.

If a required path, color, display parameter or explicitly requested edit is hard-coded, make the smallest necessary change in a temporary copy when parameters cannot do it. Leave the original untouched unless the user asks to edit it. Respect strict unchanged-execution requests. If the requirements conflict or the analysis or plotting implementation itself must change, explain the specific constraint and ask before proceeding. Do not silently switch to Create.

## Delivery

Confirm the selected code ran on the intended inputs and the requested files were freshly produced and readable. Check actual export size against the source, group colors against the registry and affected areas for new clipping, overlaps or missing content. Reuse native evidence where available. Report material adaptations or unresolved issues briefly in the reply. Preserve pre-existing styling choices.
