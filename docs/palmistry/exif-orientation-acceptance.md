# Palm image orientation acceptance matrix

The ingestion pipeline must apply EXIF orientation before computing dimensions, crops, quality scores, landmarks, or overlays.

| Input | Required normalized result |
|---|---|
| No EXIF orientation | Preserve pixel orientation |
| EXIF 1 | Identity |
| EXIF 2 | Horizontal mirror |
| EXIF 3 | Rotate 180 degrees |
| EXIF 4 | Vertical mirror |
| EXIF 5 | Transpose |
| EXIF 6 | Rotate 90 degrees clockwise |
| EXIF 7 | Transverse |
| EXIF 8 | Rotate 90 degrees counter-clockwise |

Tests must verify output dimensions and landmark-coordinate transformation, not only that the image opens. Preserve the original file only when the retention policy explicitly permits it. Unknown or malformed orientation metadata must fail safely or use documented identity fallback.