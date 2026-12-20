"""Deterministic paragraph-aware text pagination with lossless reconstruction."""
def paginate_text(text, max_chars=4200):
    if not isinstance(max_chars, int) or isinstance(max_chars, bool) or max_chars < 1:
        raise ValueError("max_chars must be a positive integer")
    source = str(text or "")
    if not source:
        return [""]
    pages, page = [], ""
    for paragraph in source.splitlines(keepends=True):
        remaining = paragraph
        while remaining:
            room = max_chars - len(page)
            if room <= 0:
                pages.append(page)
                page = ""
                room = max_chars
            if len(remaining) <= room:
                page += remaining
                remaining = ""
                continue
            # The slice endpoint is exclusive; keep the selected space inside the budget.
            cut = remaining.rfind(" ", 0, room)
            cut = cut + 1 if cut >= 0 else room
            page += remaining[:cut]
            remaining = remaining[cut:]
            pages.append(page)
            page = ""
    if page or not pages:
        pages.append(page)
    return pages

def validate_pages(pages, max_chars=4200):
    return bool(pages) and all(isinstance(page, str) and len(page) <= max_chars for page in pages)
