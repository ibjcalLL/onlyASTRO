# Palm dataset validation rules

A dataset validator must reject or quarantine records when:
- the manifest is not valid against `dataset-manifest.schema.json`;
- an image path is absolute, escapes the dataset root, is missing, or points to an unsupported file;
- consent is withdrawn, unknown, or not documented for the intended use;
- the license does not permit the intended training or evaluation use;
- image dimensions are zero, unreadable, or exceed configured safety limits;
- annotation references an unknown image or coordinates fall outside image bounds;
- a subject group appears in more than one train/validation/test split.

Validation output must include stable record IDs, machine-readable error codes, and counts. It must not expose personal filenames or image pixels in routine logs. Never silently convert invalid or missing labels into negative examples.