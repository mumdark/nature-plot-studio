# Review at reading size

Open the saved artifact in its delivery format. Start with the reading width chosen before layout. At that width, trace the requested comparison from a mark to its identity, value or unit. Use identifiable source values to check the reading. At a smaller scale, check that the main comparison still attracts attention before its guides.

Reserve separate space for nearby keys, titles and labels. Judge the actual panel boundaries after layout. Titles, marks and guides should have visible clearance, including where a key sits inside the figure. Repeat shared guides only where needed to read the comparison. When essential text becomes hard to read, move the guides, reduce redundant text or redistribute the content while retaining the requested information.

## Coverage and meaning

Use the [encoding checks](encoding-checks.md) for the numeric bounds and categorical identities actually used. Verify the requested scope after any filtering or transformation. Inspect the outermost rendered marks as well as their coordinates. A stroke, symbol or label can extend past a boundary even when its anchor is inside. Follow the same coordinate through regions meant to align. For each required visual layer, check that its mark and guide use the same mapping. If content spans multiple pages, confirm that each required comparison remains available on the page where the reader needs it.

## Export details

- Compare realized font family, glyphs, effective sizes and relevant frame widths with the project theme. Check each page of a multipage file and use the exported page size after cropping.
- Effective type size equals exported type size × reading width / exported page width. For PDF use the [inspection utility](../scripts/inspect_pdf.py) to report page geometry and extractable text sizes. Set an optional threshold for the role and medium. For paper figures, 6 pt is a useful diagnostic below the 7 pt starting size for ticks and keys. Use reported text and its role to decide what needs revision.

```sh
python path/to/nature-plot-studio/scripts/inspect_pdf.py FILE.pdf --width-mm WIDTH --min-text-pt 6
```

Render or open the final PDF to judge placement and contrast, including rasterized or outlined content. When the reader needs outlined or rasterized text, inspect it visually at the same width. Keep temporary previews outside the requested deliverable folder.
