---
name: specialist-scientific-figure-export
description: "Export scientific figures with preserved scales and readable annotations."
license: MIT
---

# Export scientific figures with preserved scales and readable annotations.

## Activation

Use when a scientific plot must become a publication or presentation artifact. Do not use for altering data or axis choices to make the result appear more persuasive. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Identify the target dimensions, required resolution and supported vector or raster formats. Keep the underlying data and plotting specification separate from the rendered export.

2. Check axis units, transforms, uncertainty marks and legend mappings before export. A clipped error bar or substituted mathematical symbol can change the scientific meaning even when the figure looks polished.

3. Use the existing approved plotting tool and inspect the actual exported file. Verify line widths, font embedding and transparency at the intended viewing size, not only the notebook preview.

4. Reconcile plotted sample points with source values and review a difficult annotation or dense region. Record unsupported rendering or color reproduction and preserve an editable source alongside the shareable candidate when requested.

## Acceptance

- Scales, uncertainty and labels survive the target export faithfully.
- Resolution and rendering claims refer to the delivered artifact.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
