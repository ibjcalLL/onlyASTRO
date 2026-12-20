# Normalized palm landmark coordinate contract

Store annotations in pixel coordinates with origin at top-left. Convert at API boundaries: x_norm = x_px / (width - 1), y_norm = y_px / (height - 1). Reject normalized conversion for one-pixel dimensions.

Normalized values must be finite and in [0,1]. Preserve orientation, resize, crop and padding transforms for overlay mapping. Never mix original, EXIF-normalized, thumbnail and crop coordinates without an explicit transform. Test non-square images, mirrored orientation, crop offsets and boundary points.