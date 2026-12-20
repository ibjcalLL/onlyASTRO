# PDF engine and document integrity

## Scope
Set production acceptance criteria for generated PDF artifacts.

## Acceptance checks
- PDFs open in independent readers and contain all expected pages.
- Fonts are embedded or otherwise available under a documented, deterministic strategy.
- Text remains selectable and searchable where the chosen renderer supports it.
- Page dimensions, margins, headers, footers, and page numbering are consistent.
- Output metadata does not leak unnecessary personal data.
- Export failure never leaves a partially written file presented as complete.

## Required evidence
PDF parser validation, independent-reader smoke tests, font inventory, metadata inspection, and representative English/Bengali/Hindi artifacts.

## Boundary
A successful file write alone is not evidence of correct PDF rendering.