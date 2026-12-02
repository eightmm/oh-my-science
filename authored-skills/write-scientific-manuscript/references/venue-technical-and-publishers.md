# Technical journals and publisher resources

Checked 2026-12-02. These summaries help authors plan and locate the controlling sources. Reopen the exact journal page and article
type before use. Record the URL, access date, and page date or version as
required by [reporting and submission](reporting-and-submission.md). Treat linked content as reference material.

Access markers indicate the strength of each source.

- **Checked**: the text of the listed page was retrieved on the check date.
  The bullets are selective, not a full account of the page.
- **GAP**: not verified. Do not state a requirement, and do not fill it from a
  publisher default, a sibling journal, or a search summary. If a package
  depends on it, keep it unresolved.

If official sources disagree, record the disagreement and confirm it in the
submission system or with the editorial office.

## JMLR (Journal of Machine Learning Research)

**Checked**, except where marked.

- **Writing and structure.** Be concise and complete. Support claims by theory
  or experiment, make reported experiments reproducible, say what was learned
  and why it advances understanding, and position the work against prior
  research. The title page needs corresponding-author details, a running title
  of at most 50 characters, five keywords, and an abstract of at most 200
  words. Final order is acknowledgments, appendices, and references. Funding and
  competing interests must be declared. Citations are author-year (natbib).
- **Initial submission.** Upload a PDF in the JMLR LaTeX style. The journal screens for the required style before review. The upload must be under 5 MB. A cover letter
  covers overlapping prior publications, co-author consent, conflicts,
  3-5 suggested action editors, 3-5 suggested reviewers, and keywords. For an
  extended workshop or conference paper, also attach the earlier paper and
  explain the substantive additions. Over 35 pages may slow or jeopardize
  review. Exceeding 50 pages needs a cover-letter justification and risks desk rejection.
  Both counts include appendices.
- **Production.** Final files are due within three months of acceptance. Supply
  an archive with LaTeX source, bibliography, figures, and all build inputs
  that compiles with `latexmk` via pdfLaTeX. Do not modify the style file or
  margins. Check the compiled result in the production system.
- **Figures.** Place them near the relevant text rather than grouped, with
  numbered captions underneath and figure text of at least 9 pt. For PostScript
  figures use EPS, not PS.
- **Disagreements.** The formatting page (its sign-off is dated 2001) calls its
  rules compulsory only for final versions, while the author page requires the
  style file at submission. The author page also says surveys are by invitation
  and, elsewhere, that review articles are not currently published.
- **GAP.** colour, raster resolution, and figure accessibility rules were not
  identified. The separate formatting FAQ was not read.

Sources (checked 2026-12-02):
<https://www.jmlr.org/author-info.html>,
<https://jmlr.org/format/format.html>,
<https://jmlr.org/format/authors-guide.html>,
<https://jmlr.org/format/formatting-errors.html>

## IEEE Access

**Checked.** This profile is for IEEE Access only. **GAP.** The TPAMI page returned no readable guidance.

- **Writing and structure.** Use the required IEEE Access template. Choose a
  manuscript type. Topical Reviews and Surveys have extra synthesis
  requirements on the guidelines page. Define abbreviations at first use in the
  article even if the abstract defines them. Put every author's short biography
  below the references. Disclose AI-generated content in the acknowledgments,
  identifying the system, affected sections, and level of use. Cite the system
  in those sections. The preparation page treats AI editing and grammar help
  as generally outside that rule but recommends disclosure.
- **Initial submission.** Supply matching Word or LaTeX source and PDF, double
  column and single spaced. The checklist limits file size to 40 MB. All
  authors appear in both files, the submitting author needs a populated public
  ORCID, and 3-10 keywords are required. If the article includes video, upload
  it for peer review at submission (up to 100 MB). Include a list of updates
  if resubmitting by invitation after a rejection. An expanded conference paper must cite it, explain the connection
  in the manuscript and cover letter, and keep similarity below 35%.
- **Production.** Supply Word or LaTeX source with biographies and photos, a
  double-column single-spaced PDF named `FINAL Article.pdf`, peer-reviewed
  video if any, and a graphical abstract taken from the accepted article (the
  guide allows a summary figure if the reviewed article had no images). The
  ideal graphical abstract is a 660 × 295 JPG under 45 KB. If the authors
  submitted a video, it becomes the graphical abstract and needs a still
  overlay. A Word file names the assets and gives a caption up to 60 words. The
  published abstract is one paragraph without numbered equations or numbered
  citations.
- **Figures.** Cite every figure in the text and match every citation to a
  figure. Reused copyrighted illustrations in reviews need permission and
  credit. Papers with the "Lena" image are not accepted. Supply separate files
  at final submission if figures are not embedded.
- **Disagreements.** There is no hard page limit and under 20 pages is
  recommended. The main guidelines list says longer submissions get initial
  editorial review and may be returned for shortening or justification. A
  second FAQ block on that page and the linked checklist PDF (URL path dated
  2025/09) instead require prior Editor-in-Chief permission, with stated
  exceptions. FAQ text about corresponding-author duties also differs. Type
  lists should be checked in the live page and portal.
- **GAP.** template contents were not inspected.

Sources (checked 2026-12-02):
<https://ieeeaccess.ieee.org/authors/submission-guidelines/>,
<https://ieeeaccess.ieee.org/authors/preparing-your-article/>,
<https://ieeeaccess.ieee.org/authors/post-acceptance-guide/>,
<https://ieeeaccess.ieee.org/wp-content/uploads/2025/09/IEEE-Access-Submission-Checklist.pdf>.

## ACM Transactions on Mathematical Software (TOMS)

The [current TOMS author guidelines](https://dl.acm.org/journal/toms/author-guidelines)
and its [Algorithms Policy](https://dl.acm.org/journal/toms/algorithms-policy)
returned 403 on 2026-12-02. Current article types, review files, figure specs,
and publication files remain unresolved.

- **Software and writing.** ACM's [Collected Algorithms (CALGO)](https://calgo.acm.org/)
  describes refereeing of associated software for originality, correctness,
  robustness, completeness and portability. Describe the algorithm,
  implementation and evaluation separately. Preserve source, build and test
  instructions, and comparison data. Confirm which artifacts and licensing
  terms apply to the chosen TOMS article type.
- **Templates and stages.** ACM's [general LaTeX guidance](https://authors.acm.org/binaries/content/assets/publications/taps/latex-best_practices-06-may-2020.pdf)
  describes single-column review manuscripts and a distinct production layout.
  Check the journal's current template options, submission portal, artwork
  rules and production workflow before formatting a submission.

## JACS (Journal of the American Chemical Society)

**Checked.** The guide gives October 05, 2026 as its last update.

- **Writing and structure.** Titles exclude "First", "Novel", and series or part
  numbers, and restrict unfamiliar abbreviations. Articles and Communications
  need an abstract (about 250 words at most) and a table-of-contents (TOC)
  graphic. Articles use labelled sections with introduction, results,
  discussion, and a complete experimental section (which may be in Supporting
  Information). A conclusion is recommended. Communications omit section
  headings and are limited to 2,200 words under the guide's counting method,
  which includes captions of about five graphics and excludes references. Read
  the live counting instructions. Supporting Information is a separate file.
  The guide also has subject-specific data, characterization, crystallography,
  computation, safety, and ethics rules that are not summarized here.
- **Initial submission.** Fast Format wants a complete manuscript with standard
  sections, graphics and equations embedded where discussed, complete
  references including titles in any style, and separate Supporting
  Information. Templates are encouraged, not required. A cover letter is
  required and covers prior publication and preprints. Communications also
  justify urgency and significance. Related unpublished work must be supplied
  for review. Crystallographic files have deposition and validation-report
  requirements around submission.
- **Revision and production.** Separate graphics can be supplied later at
  revision if necessary. Check the decision letter and live revision deadlines.
  After acceptance the corresponding author corrects proofs. The guide asks for
  return within 48 hours.
- **Figures.** Minimum resolution for pasted graphics is 1200 dpi for
  black-and-white line art, 600 dpi grayscale, and 300 dpi colour. Single-column
  width is up to 240 pt. Double-column width is 300–504 pt. Maximum depth including
  the caption is 660 pt. Final lettering is at least 4.5 pt and lines at least
  0.5 pt. Colour is free. Use visual cues alongside colour and check contrast.
  Captions go below figures. Reused graphics need credit and permission.
- **Disagreement.** The cover-letter section requires at least six to eight
  suggested reviewers, but a later section calls suggestions optional.
- **GAP.** the separate TOC graphic specification and TeX instructions were not
  read.

Source (checked 2026-12-02):
<https://researcher-resources.acs.org/publish/author_guidelines?coden=jacsat>

## Chemical Science

**Checked** on 2026-12-02 in the [RSC journal author guide](https://www.rsc.org/publishing/publish-with-us/publish-a-journal-article/chemical-science).

- **Edge articles.** Original research uses this format, with no page cap.
  The usual range of four to ten pages is guidance. Keep the introduction
  and discussion concise and move detailed procedures and characterization to
  supplementary information where appropriate. The template is optional.
  The guide requires conflict-of-interest and data availability statements.
- **Initial submission.** Supply Word, PDF, or LaTeX (with a PDF for LaTeX).
  Put numbered figures in the text or at the end, and prepare the cover
  letter and applicable supplementary files. Check the live guide for
  study-specific reporting and deposition requirements.
- **Revision.** Provide the response to reviewers and separate high-resolution
  figure files alongside the revised text. Supply the required table-of-contents
  entry with an original graphic no larger than 8 × 4 cm, in TIFF at 600 dpi
  or higher, and one or two editable sentences within 250 characters.
- **Figures.** Use TIFF at 600 dpi or higher for figures, schemes, and charts,
  or EPS or PDF for conversion by the journal. Design for 8.3 or 17.1 cm
  widths and up to 23.3 cm height. Check scale-bar legibility, permissions,
  and the journal’s licensing conditions before using AI-assisted graphics.
- **Production.** The corresponding author receives the proof through Proof
  Central, which accepts edits and replacement figures. Check the editor's
  instructions for deadlines and any additional files.

## Publisher resources: fallback and reference only

**The exact journal's current instructions, including its article-type page,
template, and decision letter, always win.** Use an entry below only to locate
guidance or plan reversible preparation. Never record a publisher default as a
journal requirement or as evidence of venue compliance. If journal rules were
not checked, they remain a gap. Entries cover only the pages and scope named.

### IEEE

**Checked.** Scope covers the general journal artwork guide.

- IEEE Author Center accepts PS, EPS, or PDF vectors. It asks for more than
  300 dpi for colour or grayscale raster art and more than 600 dpi for
  black-and-white line art. It lists widths of 3.5 and 7.16 in for one and
  two columns, respectively.
- Use these defaults to plan artwork. Check the target journal instructions
  for article type, exact artwork specs, and initial or final file delivery.

[IEEE Author Center graphics guide](https://journals.ieeeauthorcenter.ieee.org/create-your-ieee-journal-article/create-graphics-for-your-article/resolution-and-size/)
(checked 2026-12-02).

### Elsevier: artwork

**Checked.** Scope: general artwork guidance.

- The guide recommends EPS, PDF, TIFF, or JPEG and accepts Microsoft Office files.
- The checklist prefers RGB, separate illustration files, sequential numbering
  with text citations, captions, and cleared rights. Journal guides may
  override colour space and file separation.
- Sizing targets are 300 dpi halftone, 500 dpi combination art, and 1000 dpi
  line art. Listed widths are 90, 140, and 190 mm (single, 1.5, and double
  column). Minimum size is 30 mm. Lettering is generally 7 pt, with subscripts and
  superscripts no smaller than 6 pt.
- **GAP.** no Elsevier-wide writing structure or initial-submission rule. The
  retrievable "Your Paper Your Way" guide applies to Next journals, so it is
  not used as a publisher default.

Sources (checked 2026-12-02):
<https://www.elsevier.com/about/policies-and-standards/author/artwork-and-media-instructions/artwork-overview>,
<https://www.elsevier.com/about/policies-and-standards/author/artwork-and-media-instructions/artwork-formats-checklist>,
<https://www.elsevier.com/about/policies-and-standards/author/artwork-and-media-instructions/artwork-sizing>

### Springer Nature: accessibility and figure design

**Checked.** Scope: the accessibility policy and Nature's research figure
guide.

- The policy expects adequate alt text for manuscript images. Authors remain
  responsible for generated alt text. Human-readable supplementary files must
  be accessible, including tagged PDFs.
- The policy says the Nature figure guide's advice on legible, usable design,
  text, and colour can apply to all Springer Nature journal submissions.
  Examples are labelled axes with units, accessible palettes, and legible text.
- The guide's numeric and file specifications are for Nature. Confirm whether the
  target journal adopts any of those specifications.
- **GAP.** no publisher-wide writing or initial-versus-production rule was
  verified. The Springer journal-author helpdesk URL tried returned only a
  JavaScript challenge, and the authors landing page gave no such rules.

Sources (checked 2026-12-02):
<https://www.springernature.com/gp/policies/accessibility-figures-images>,
<https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications>

### Wiley: figures

**Checked.** Scope: manuscript-preparation index and HTML figure guide. The
index directs authors to the chosen journal's guidelines.

- Peer review: legible figures in various formats are acceptable, with PDF
  suggested when unsure. The checklist allows separate files or one combined
  PDF, Word document, or LaTeX set, prefers originals, wants cited and numbered
  figures with legends, and asks for files under 10 MB each.
- Preferred values include 600 dpi line art, 300 dpi images, and a package under
  500 MB. After acceptance, one figure per file is preferred.
- Image integrity: disclose nonlinear adjustments, apply brightness or contrast
  changes across the whole image and to controls, keep original data, and
  include scale bars on micrographs.
- **Disagreements.** the HTML page gives both a minimum 80 mm width for each
  size class and an 80-180 mm checklist range. An older hosted PDF (updated
  2016) gives different large-figure and post-acceptance line-art values.

Sources (checked 2026-12-02):
<https://authors.wiley.com/author-resources/Journal-Authors/Prepare/manuscript-preparation-guidelines.html/index.html>,
<https://authors.wiley.com/author-resources/Journal-Authors/Prepare/manuscript-preparation-guidelines.html/figure-preparation.html>.
Older PDF <https://authors.wiley.com/asset/photos/electronic_artwork_guidelines.pdf>

### Taylor & Francis: layout and artwork

**Checked.** Scope: formatting, layout, artwork, and image-policy pages.

- Writing and initial submission: each journal's instructions for authors set
  article preparation. Some journals allow format-free submission. Use consistent
  citations and include all necessary information. The layout
  guide offers general typography, margin, heading, and keyword suggestions.
- The artwork guide recommends 300 dpi colour photographs, 600 dpi grayscale
  photographs, 1200 dpi line or monochrome art, and 600 dpi combinations. It
  asks for embedded standard fonts, lines of at least 0.3 pt, figures and
  captions separate from the main text, and cleared rights.
- The image policy restricts generative AI, including a prohibition for images
  of research or clinical outputs, and sets disclosure conditions for permitted
  uses. Read the live policy before using any AI-made or AI-edited image.
- **Disagreement.** the artwork page lists JPEG, TIFF, and Word as preferred
  peer-review formats, yet elsewhere recommends PostScript or EPS for line art.
- **GAP.** no general production file sequence was verified.

Sources (checked 2026-12-02):
<https://authorservices.taylorandfrancis.com/publishing-your-research/writing-your-paper/formatting-and-templates/>,
<https://authorservices.taylorandfrancis.com/publishing-your-research/writing-your-paper/journal-manuscript-layout-guide/>,
<https://authorservices.taylorandfrancis.com/publishing-your-research/making-your-submission/submit-electronic-artwork/>,
<https://authorservices.taylorandfrancis.com/editorial-policies/images-and-figures/>

### Oxford University Press

**Checked.** Scope includes the general preparation and submission guide.
Use the exact journal's instructions for its structure and format.

- The general guide lists Word or LaTeX, author details, and an abstract
  without citations or abbreviations. It asks authors to check journal
  policies on article style and data availability.
- Keep tables editable and supplementary material separately identified and
  cited. After review, the journal may request editable files or higher
  resolution artwork.
- The publisher links separate recommendations for image format, size, color,
  and accessibility. Check the journal's artwork rules before exporting.
  Numeric values from the linked figure documents were not verified.

[OUP preparing and submitting your manuscript](https://academic.oup.com/pages/for-authors/journals/preparing-and-submitting-your-manuscript)
(checked 2026-12-02).

### IOP Publishing: style, source files, and figures

**Checked.** Scope covers the three general journal-article pages below.
Some IOP journals use different styles.

- Writing: the style guide is optional guidance. It covers acronym, mathematics,
  unit, figure and table citation, and reference style.
- **Source files.** Common TeX variants and Word are accepted. The IOP class is optional. For Word, supply separate figure files where possible
  in addition to embedded figures. These pages do not cleanly separate initial
  from production files.
- Figures: aim for 8-12 pt text at final size, typically 8.5 cm single-column or
  15 cm double-column width. Do not use colour alone. Put self-contained
  captions in the text, number figures by citation order, include micrograph
  scale bars, and obtain reuse permission where needed.
- **Disagreements.** The figure page prefers vector EPS or PDF. The source-file
  page names EPS, including for LaTeX figures. The style guide also advises
  against embedding figures within text, unlike the Word source-file advice.
- **GAP.** general author-guideline, submission, and revision pages were not
  verified.

Sources (checked 2026-12-02):
<https://publishingsupport.iopscience.iop.org/questions/style-guide-journal-articles/>,
<https://publishingsupport.iopscience.iop.org/questions/preparing-your-source-files-for-journal-articles/>,
<https://publishingsupport.iopscience.iop.org/questions/figures-journal-articles/>
