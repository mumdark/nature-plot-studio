# Review at reading size

Open the saved artifact in its delivery format at the reading width chosen before layout. Find a representative object using its visible label, follow the coordinates or guides, and check the resulting readout against the source. For a comparison across regions, follow the same object or coordinate through the aligned data regions. When checking a batch, open every delivered figure and page.

Reserve separate space for nearby keys, titles and labels. Judge the actual panel boundaries after layout. Titles, marks and guides should have visible clearance, including where a key sits inside the figure. Repeat shared guides only where needed to read the comparison. When essential text becomes hard to read, move the guides, reduce redundant text or redistribute the content while retaining the requested information.

## Coverage and meaning

Use the [encoding checks](encoding-checks.md) for required identifiers, numeric bounds and resolved colors. On the saved artifact, confirm that required labels remain visible after sharing axes, suppressing repeat guides, or splitting the content across pages. Inspect outermost rendered marks for clipping of strokes, symbols or labels even when their anchors are in range.

## Export details

- Use the dimensions after export and cropping. Effective type size equals exported type size × reading width / exported page width. For PDF, the [inspection utility](../scripts/inspect_pdf.py) reports page geometry, font families and extractable text sizes. An optional 7 pt diagnostic can flag material below the default 8 pt tick and legend text. Judge each finding by the role of the text and the delivery requirements.
- Compare representative title, axis or legend text and the relevant strokes with the resolved theme. Run `--expect-text` for a few identifying labels whose absence would break the requested readout. The flag can be repeated for text expected in the same file. Readback from PDF can miss outlined, rasterized or split text. Check those results on the rendered page and confirm each label appears beside the right data.

```sh
python path/to/nature-plot-studio/scripts/inspect_pdf.py FILE.pdf --width-mm WIDTH --expect-text "LABEL"
```

Use the rendered view for placement, contrast and label clearance. If a style mismatch appears, check which theme was active at construction and writing, then check explicit layer overrides and font availability. Keep temporary previews outside the requested deliverable folder.
