"""Apply bundled fonts to Bengali and Devanagari runs in Kivy markup text."""

def apply_script_fonts(value):
    """Wrap Bengali and Devanagari text runs without changing English or markup."""
    source = str(value or "")
    output = []
    chunk = []
    current = None

    def flush():
        nonlocal chunk, current
        if not chunk:
            return
        rendered = "".join(chunk)
        if current:
            output.append("[font=" + current + "]" + rendered + "[/font]")
        else:
            output.append(rendered)
        chunk = []

    index = 0
    while index < len(source):
        char = source[index]
        if char == "[":
            end = source.find("]", index + 1)
            if end >= 0:
                flush()
                output.append(source[index:end + 1])
                index = end + 1
                current = None
                continue
        code = ord(char)
        if 0x0980 <= code <= 0x09FF:
            target = "JyotiBengali"
        elif 0x0900 <= code <= 0x097F or 0x1CD0 <= code <= 0x1CFF:
            target = "JyotiDevanagari"
        elif 0x0000 <= code <= 0x024F:
            target = "JyotiLatin"
        elif code in (0x200C, 0x200D, 0xFE00, 0xFE01) and current:
            target = current
        else:
            target = None
        if target != current:
            flush()
            current = target
        chunk.append(char)
        index += 1
    flush()
    return "".join(output)
