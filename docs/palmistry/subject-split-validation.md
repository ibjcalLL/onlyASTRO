# Subject-independent dataset split validation

Train, validation and test partitions must be disjoint by pseudonymous subject-group identifier. Multiple images of the same hand/person must never cross partitions.

Require non-empty group keys for real-person samples; reject duplicate image IDs and normalized paths; report group overlap for every partition pair; separately count synthetic samples; freeze split manifests by version/hash.

Do not use filenames, timestamps or image-level random splitting as a substitute for subject grouping. If subject grouping is unreliable, exclude samples from model-performance claims.