# Human annotation review workflow

A review record links image_id and annotation_version to a pseudonymous reviewer, decision (approve/correct/reject/escalate), reason code, timestamp and superseded version. Preserve provenance and an auditable change history without embedding identity or image pixels in logs.

Corrections must not overwrite the original annotation. Conflicting reviews are escalated for adjudication. Withdrawal of image consent must propagate to derived samples and dataset manifests according to the retention policy. Human review is quality control, not proof of predictive validity.