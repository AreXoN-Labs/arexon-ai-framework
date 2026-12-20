---
name: specialist-upload-parser-boundaries
description: "Bound untrusted upload parsing across format, decompression, paths and executable content."
license: MIT
---

# Upload Parser Boundaries

## Activation
- Use when a service parses or extracts user-supplied files or archives.
- Do not use for executing uploaded content or broadening filesystem permissions for a parser test.

## Procedure
1. Identify the allowed formats, size limits and parser/runtime versions for the actual feature. Separate filename extensions and declared media types from observed structure; neither alone proves a safe payload.
2. Trace decompression, nesting, resource allocation and extracted path handling. Include unexpected encodings, conflicting metadata, duplicate names and links that could escape the owned destination or overwrite unrelated files.
3. Use small inert fixtures for malformed headers, truncation, excessive nesting and a declared-size mismatch. Check failure cleanup and preserve existing targets; do not test with a real destructive payload or allow a fallback executable to interpret rejected input.
4. Verify that parsed metadata remains data and cannot activate scripts, templates or commands. Report the exact parser paths and bounds exercised, including unsupported formats. A successful parse is not an authenticity or malware-free certificate for the file.

## Acceptance
- Malformed and boundary uploads are rejected within declared resource and destination bounds.
- Extraction and parsing failures preserve unrelated files and cannot execute embedded instructions.

## Provenance
Record the exact boundary, configuration and non-destructive test evidence. Unresolved exploitability and external coverage remain UNKNOWN; design references identify related inventory metadata rather than copied security procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
