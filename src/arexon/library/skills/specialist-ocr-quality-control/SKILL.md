---
name: specialist-ocr-quality-control
description: "Assess OCR errors against sampled source images."
license: MIT
---

# Assess OCR errors against sampled source images.

## Activation

Use when scanned pages need usable text and an honest transcription quality estimate. Do not use for assuming high OCR confidence proves exact text or whole-document completeness. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Inspect scan orientation, resolution, language and page segmentation before selecting an available OCR path. Keep original images unchanged and identify pages whose contrast or layout creates distinct error risks.

2. Compare sampled recognized text with the actual image, including numbers, punctuation and multi-column transitions. Separate character substitutions, missed regions and wrong reading order because they need different corrections.

3. Preserve uncertain readings and page locators instead of silently completing plausible words. A spelling correction can corrupt a name, identifier or measured value even when prose becomes more fluent.

4. Report the sampling unit and observed errors with the resulting text. If preprocessing improves one page, check whether it damages faint marks or other page types before applying it across the document.

## Acceptance

- Sampled transcription errors and unreadable regions remain traceable to images.
- Confidence scores are distinguished from verified textual accuracy.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
