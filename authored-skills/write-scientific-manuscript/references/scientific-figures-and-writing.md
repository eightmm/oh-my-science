# Scientific figures and writing

## Narrative and sections

Build a story from the question, design, evidence, competing interpretations
and limitations. Map each material claim to supporting and contradicting
artifacts before ordering panels and prose. Fit the section names and order to
the article type.

- **Introduction.** State the question, cite the gap the design addresses,
  and end with the objective or hypothesis.
- **Methods.** Explain selection, measurement, analysis and exclusions with
  enough detail to assess reproducibility. Identify prespecified and
  exploratory analyses.
- **Results.** Lead each subsection with a question or outcome. Give the
  estimate, denominator and uncertainty where applicable, then point to
  the display. Report relevant null and negative results.
- **Discussion.** State what the results support, compare with verified
  literature, and explain competing interpretations and limitations.
- **Abstract and title.** Draft these from the finished evidence. Keep
  numbers and conclusions consistent with the text and figures.

See the [ICMJE manuscript guidance](https://www.icmje.org/recommendations/browse/manuscript-preparation/preparing-for-submission.html)
for medical manuscripts and section-specific examples.

## Claim to panel

For each panel, identify the claim, source data, units, transformations,
analysis and plotting script or other reproducible construction steps. Link
these to the existing claim-citation map and hashed artifacts. Check that the
panel faithfully represents the data and that text, legend and panel agree.
Choose plots appropriate to the data and uncertainty. Label a conceptual
schematic as such and do not present it as measured evidence. Retain raw inputs,
intermediate data and scripts under the approved data boundary.

Choose the display by question. Use distributions or individual points to show
variation by group, connected points for paired or repeated observations, and
effect estimates with intervals to compare magnitude and uncertainty. Use a
scatterplot for relationships and an editable table when exact lookup matters.
State any sampling, binning, smoothing, log scales, clipping or axis breaks.
Use comparable scales across panels when readers are meant to compare them.

## Construct and check figures

- Use editable vector output for lines, text and plots when supported. Use
  suitable-resolution raster for photographs and microscopy. Avoid enlarging
  low-resolution images as a substitute for source resolution. Check the actual
  stage-specific format, resolution and dimensions in official instructions.
- Set physical size at intended reproduction dimensions, then check font size,
  labels and line widths at that size. Label axes and units. Add calibrated
  scale bars with units to relevant images and preserve their relationship to
  the image through resizing. Follow the journal's specifications for fonts.
- Use accessible contrast and palettes. Distinguish categories with labels,
  shapes or line styles as well as color. Inspect grayscale and color-vision
  deficiency simulations and ensure labels remain legible. Where supported,
  provide alt text that conveys the figure's purpose and main visual pattern.
- Make legends interpretable alongside the figure. Identify conditions, sample size
  and what `n` counts, independent versus technical replicates, units, measures,
  confidence interval level and meaning, and whether error bars show SD, SE,
  CI or another specified quantity. Explain transformations and statistical
  tests where applicable. Leave missing values unresolved.
- Preserve unprocessed image originals and a record of processing. Apply only
  scientifically appropriate, disclosed adjustments consistent with the journal
  policy. Never remove, obscure or fabricate data. Mark composites or splices
  and retain context and controls where required. Verify the current journal AI
  policy and any author/editor approval before using AI in figures, disclose it
  as required, and do not treat generated imagery as experimental data.
- Repackage the final panels with source data, scripts, processing history,
  software and versions, and instructions sufficient to regenerate them, subject
  to permissions and privacy. Hash and link permitted artifacts using the
  existing package and provenance contracts. Flag unavailable source material.

## Reference guides

For choosing a display and designing it for its audience, see
[Ten Simple Rules for Better Figures](https://doi.org/10.1371/journal.pcbi.1003833).
For examples of accessible color, editable artwork and scale bars, see
[Nature's research figure guide](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/).
For examples of original-image handling, see the
[PLOS ONE figure guide](https://journals.plos.org/plosone/s/figures).
Verify which practices the selected venue requires. For figures based on
existing molecular coordinates, use the audited `$cx-pymol-visualize` route
when available and keep its scene and source-coordinate record. Apply the
figure export rules to the resulting display.
