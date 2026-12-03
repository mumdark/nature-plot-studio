# Review at reading size

Use resolved structural data and the existing native export checks for routine verification. Confirm successful exports and final dimensions for every requested file. Do not add screenshots, a separate review agent or another PDF overlap pass after a native text check has passed. Keep the chosen point sizes.

When auditing an existing artifact, when native evidence is missing, or when appearance remains uncertain, inspect the saved artifact at the planned reading width. Follow a representative visible object through its coordinates and guides and compare the readout with the source. Inspect each affected file or page rather than rerunning unaffected parts of a batch. Report limits of automated checks when the necessary geometry cannot be obtained.

Reserve separate space for nearby keys, titles and labels. Judge the actual panel boundaries after layout. Titles, marks and guides should have visible clearance, including where a key sits inside the figure. Repeat shared guides only where needed to read the comparison. When essential text becomes hard to read, move the guides, reduce redundant text or redistribute the content while retaining the requested information.

## Coverage and meaning

Use the [encoding checks](encoding-checks.md) for required identifiers, numeric bounds, shared positions, connections, exclusive regions and resolved colors. Reuse the actual layout arrays and run applicable checks once. Required labels must remain present after sharing axes, suppressing repeat guides or splitting content across pages. Native text geometry checks address label intersections and page bounds. Structural checks alone do not certify visible marks, stroke clipping, occlusion or path shapes; use targeted artifact inspection when those properties remain in doubt.

## Export details

- Use the dimensions after export and cropping. Effective type size equals exported type size × reading width / exported page width. For PDF, the [inspection utility](../scripts/inspect_pdf.py) reports page geometry, font families and extractable text sizes. An optional 7 pt diagnostic can flag material below the default 8 pt tick and legend text. Judge each finding by the role of the text and the delivery requirements.
- Compare representative title, axis or legend text and the relevant strokes with the resolved theme. Run `--expect-text` for a few identifying labels whose absence would break the requested readout. The flag can be repeated for text expected in the same file. Readback from PDF can miss outlined, rasterized or split text. Check those results on the rendered page and confirm each label appears beside the right data.
- Use `--check-overlap` for automated PDF inspection when no native export check was used or when auditing an existing PDF. It reads text geometry, labels, and sizes in one pass and returns failure on detected intersections, text beyond the page or absent text geometry. For outlined or rasterized text, use geometry from the original renderer. Pass all affected files to one inspector process. Omit this repeated check when native text validation already passed.
- Add `--page-title "TITLE"` to check the position and black fill of a known single-line main title on the first page. Supply one title per file in a batch, using `--page-title=` for an untitled figure. Check custom text with its known role. A letter used as data and a decimal point in a value carry meaning.

```sh
python path/to/nature-plot-studio/scripts/inspect_pdf.py FILE.pdf --width-mm WIDTH --expect-text "LABEL" --check-overlap
```

If a style mismatch appears, check which theme was active at construction and writing, then check explicit layer overrides and font availability. Correct the implicated group, rerun the invalidated checks and export again as needed; do not impose a fixed redraw cycle. Keep any temporary previews outside the requested deliverable folder.
