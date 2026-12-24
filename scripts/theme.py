"""Shared look for every SVG in this profile (stdlib only)."""
import base64, pathlib
from html import escape as esc
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
Y, C, M, G, BG, PANEL, TXT, DIM = "#FCEE0A", "#00F0FF", "#FF2A6D", "#39FF88", "#05070F", "#0A0F1E", "#F1F3FA", "#97A3C2"

def _font(name, family):
    b = base64.b64encode((ROOT / "scripts" / f"{name}.woff2").read_bytes()).decode()
    return f"@font-face{{font-family:{family};src:url(data:font/woff2;base64,{b}) format('woff2')}}"

FONTS = _font("chakra", "D") + _font("mono", "T")
BASE = FONTS + (".d{font-family:D,'Arial Narrow',sans-serif;font-weight:700}.t{font-family:T,Consolas,monospace}"
  "@keyframes bl{0%,49%{opacity:1}50%,100%{opacity:.15}}.bl{animation:bl 1.2s infinite}"
  "@keyframes sweep{from{transform:translateX(-200px)}to{transform:translateX(1080px)}}")
CALM = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"

# Advance widths of the display font for ASCII 32-126, per 1000 em
ADV = [272, 274, 460, 717, 637, 875, 662, 256, 348, 348, 349, 564, 238, 432, 238, 522, 652, 382, 574, 603, 579, 606, 622, 522, 638, 627, 232, 232, 614, 564, 614, 562, 835, 646, 670, 655, 688, 606, 576, 676, 698, 276, 580, 651, 561, 801, 697, 700, 646, 700, 675, 637, 584, 700, 650, 879, 652, 634, 592, 344, 537, 344, 657, 482, 240, 575, 600, 558, 602, 583, 400, 602, 594, 272, 287, 567, 262, 861, 592, 592, 602, 595, 409, 536, 414, 591, 510, 729, 528, 593, 498, 377, 264, 377, 586]
def width(s, size):
    return sum(ADV[ord(c) - 32] if 32 <= ord(c) < 127 else 600 for c in s) * size / 1000

def save(name, w, h, body, css="", defs="", title=""):
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(title)}">'
        f'<title>{esc(title)}</title><style>{BASE}{css}{CALM}</style><defs>{defs}</defs>{body}</svg>', encoding="utf-8")

def txt(x, y, s, size=16, fill=TXT, cls="t", extra=""):
    return f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" fill="{fill}" {extra}>{esc(str(s))}</text>'

def cut(x, y, w, h, c=18, fill=PANEL, stroke=None, extra=""):
    """Rectangle with the top-right and bottom-left corners sliced off."""
    s = f'stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<path d="M{x},{y}H{x+w-c}L{x+w},{y+c}V{y+h}H{x+c}L{x},{y+h-c}Z" fill="{fill}" {s} {extra}/>'

def hazard(x, y, w, h, color=Y, step=16):
    p = "".join(f"M{x+i},{y+h}l{h},{-h}h{step/2}l{-h},{h}z" for i in range(0, int(w - h - step/2) + 1, step))
    return f'<path d="{p}" fill="{color}"/>'

def head(title, tag, w=880):
    """Yellow title slab used on top of each panel."""
    tw = round(width(title, 26)) + 50
    return (f'<path d="M0,0H{tw}l-26,40H0Z" fill="{Y}"/>' + txt(18, 29, title, 26, BG, "d")
            + hazard(tw + 4, 14, 110, 12) + txt(w - 24, 13, tag, 16, DIM, "t", 'text-anchor="end"'))
