"""Free text labels: user text rendered at the largest size that fits, as the same 1-bit 400x640 image
the coffee designs produce. Kept out of designs/ because everything there registers as a coffee design."""
from .designs.common import MARGIN, MIN_PX, W, H, finish, font, new_canvas, tw, wrap, draw_lines

MAX_PX = 300
LEADING = 1.15
MAX_CHARS = 2000


class FreeTextError(ValueError):
    """The text cannot be set legibly on one label; the message is shown to the user."""


def _lines(d, text, f, maxw, allow_split):
    """Wrap each user line separately (keeps line breaks and blank lines). None if a word is wider than
    the label and splitting it mid-word is not allowed."""
    out = []
    for para in text.split("\n"):
        if not para.strip():
            out.append("")
            continue
        if not allow_split and any(tw(d, w, f) > maxw for w in para.split()):
            return None
        out.extend(wrap(d, para, f, maxw))
    return out


def _layout(d, text, size, maxw, maxh):
    f = font(size, True)
    lines = _lines(d, text, f, maxw, allow_split=size <= MIN_PX)
    lh = int(size * LEADING)
    if lines is None or len(lines) * lh > maxh:
        return None
    return f, lines, lh


def render(text: str, align: str = "center"):
    text = "\n".join(ln.rstrip() for ln in (text or "").replace("\r\n", "\n").replace("\r", "\n").strip("\n").split("\n"))
    im, d = new_canvas()
    if not text.strip():
        return finish(im)
    if len(text) > MAX_CHARS:
        raise FreeTextError(f"Text is too long ({len(text)} characters; the limit is {MAX_CHARS}).")
    maxw, maxh = W - 2 * MARGIN, H - 2 * MARGIN
    lo, hi, best = MIN_PX, MAX_PX, None          # binary search: the largest size that fits
    while lo <= hi:
        mid = (lo + hi) // 2
        got = _layout(d, text, mid, maxw, maxh)
        if got:
            best, lo = (mid, got), mid + 1
        else:
            hi = mid - 1
    if not best:
        raise FreeTextError(f"The text does not fit on one label at the minimum legible size ({MIN_PX} px). Shorten it.")
    _, (f, lines, lh) = best
    y = (H - len(lines) * lh) / 2
    draw_lines(d, MARGIN, y, lines, f, lh, anchor="l" if align == "left" else "c", cx=W / 2)
    return finish(im)
