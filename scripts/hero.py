"""Animated ASCII hero -> assets/hero.webp   (pip install numpy pillow opencv-python-headless)

Everything is procedural: moon, clouds, city, coder and sparks are drawn here,
then each 6x10 px cell becomes one character.
ASCII-in-motion idea inspired by @sungurcasina (credit in README); no code or art reused.
"""
import pathlib, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).resolve().parent
CW, CH, COLS, ROWS, FPS, N = 6, 10, 200, 62, 12, 72          # 6 s seamless loop
W, H = CW * COLS, CH * ROWS
rng = np.random.default_rng(2077)
GOLD, CREAM, BLUE, CYAN, PINK = map(np.float32, [(252, 214, 60), (255, 232, 190), (70, 120, 210), (0, 230, 255), (255, 42, 109)])

# --- glyph atlas, characters sorted by measured ink ---
font = ImageFont.truetype(str(HERE / "ShareTechMono.ttf"), 11)
def glyph(c):
    im = Image.new("L", (CW, CH)); ImageDraw.Draw(im).text((0, -1), c, 255, font); return np.asarray(im, np.float32) / 255
RAMP = sorted(" .,:;-~+=*!?ilcvxzoaesnuJYCLTFXZKHEAORQ0D8B%&#@$MWN", key=lambda c: glyph(c).sum())
EDGE, CODE = "|/-\\", "01{}<>;=$#"
chars = RAMP + list(EDGE) + list(CODE)
ATLAS = np.stack([glyph(c) for c in chars]); NR = len(RAMP); E0, C0 = NR, NR + 4

def noise(h, w, cells_y, cells_x):
    """Smooth noise that tiles horizontally."""
    g = rng.random((cells_y + 3, cells_x), np.float32); g = np.concatenate([g[:, -2:], g, g[:, :2]], 1)
    s = w / cells_x; big = cv2.resize(g, (round((cells_x + 4) * s), h + 60), interpolation=cv2.INTER_CUBIC)
    return big[30:30 + h, round(2 * s):round(2 * s) + w]

# --- static layers at 1/2 scale of the picture ---
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
MX, MY, MR = 850, 270, 246
dx, dy = (xx - MX) / MR, (yy - MY) / MR; r = np.sqrt(dx**2 + dy**2); z = np.sqrt(np.clip(1 - r**2, 0, 1)); disc = np.clip((1 - r) * MR / 2, 0, 1)
maria = sum(noise(H, W, c, 2 * c) * a for c, a in [(4, .5), (9, .28), (20, .15), (45, .09)])
alb = np.clip(.92 - 2.1 * np.clip(maria - .50, 0, .3), .22, 1)
for _ in range(60):                                          # craters: bright rim, dark floor, rays on the big ones
    a, q = rng.random() * 6.283, np.sqrt(rng.random()) * .9; cx, cy, cr = q * np.cos(a), q * np.sin(a), .018 + .07 * rng.random()**3
    d = np.hypot((dx - cx) / max(.35, np.sqrt(1 - q * q)), dy - cy) / cr
    alb += .22 * np.exp(-((d - 1) / .22)**2) - .16 * (d < .85) + .10 * np.exp(-d / 2.2)
light = np.clip(dx * -.22 + dy * -.10 + z**.6 * .97, .05, 1)
moon = np.clip(alb**1.35 * light * 1.08, 0, 1) * disc
halo = np.exp(-np.clip(r - 1, 0, None) * 6.5) * (1 - disc)
cloud = np.clip(sum(noise(H, 600, c, d) * a for c, d, a in [(10, 2, .55), (22, 5, .3), (50, 14, .15)]) - .50, 0, .3) / .3
stars = [(rng.integers(COLS), rng.integers(40), rng.random(), rng.integers(1, 4)) for _ in range(150)]

city = np.zeros((H, W), np.float32); wins = []
for base, lo, hi, tone in [(520, 40, 120, .07), (575, 40, 105, .035)]:
    x = -10
    while x < W:
        w, h = int(rng.integers(36, 78)), int(rng.integers(lo, hi)); h = min(h, base - 508) if x > 570 else h     # keep the moon clear
        cv2.rectangle(city, (x, base - h), (x + w, H), tone, -1)
        cv2.line(city, (x, base - h), (x + w, base - h), tone * 5, 2)
        if rng.random() < .4: cv2.line(city, (x + w // 2, base - h), (x + w // 2, base - h - 30), .3, 2)
        wins += [(cx, cy, rng.random(), rng.integers(3)) for cy in range((base - h) // CH + 1, ROWS) for cx in range(x // CW + 1, (x + w) // CW) if 0 <= cx < COLS and rng.random() < .13]
        x += w + 3

# --- coder on the rooftop, antialiased masks (S = supersample) ---
S = 3
def draw(fn):
    im = Image.new("L", (W * S, H * S)); fn(ImageDraw.Draw(im)); return np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255
K = 1.35                                                     # coder scale, anchored where he sits
P = lambda pts: [((850 + (x - 850) * K) * S, (500 + (y - 500) * K) * S) for x, y in pts]
def limb(d, pts, w, v=255):
    d.line(P(pts), v, int(w * K * S), joint="curve")
    for x, y in P(pts): e = w * K * S / 2; d.ellipse([x - e, y - e, x + e, y + e], v)
ROOF = 500
def body(d):
    limb(d, [(872, ROOF - 16), (786, ROOF - 20), (776, 572)], 32); limb(d, [(776, 572), (754, 579)], 20)
    limb(d, [(874, ROOF - 14), (808, ROOF - 14), (804, 577)], 30); limb(d, [(804, 577), (780, 583)], 20)
    d.polygon(P([(838, ROOF), (832, 446), (836, 404), (852, 384), (884, 380), (902, 402), (910, 446), (906, ROOF)]), 255)
    limb(d, [(862, 408), (838, 454), (800, 454)], 22)
    d.polygon(P([(846, 392), (840, 372), (833, 367), (840, 352), (842, 336), (858, 318), (882, 315), (902, 330), (909, 354), (904, 380), (888, 396), (864, 398)]), 255)
def roof(d):
    global K
    k, K = K, 1
    d.polygon(P([(738, ROOF), (W, ROOF), (W, H), (752, H)]), 255); d.rectangle([1090 * S, 440 * S, 1160 * S, ROOF * S], 255)
    limb(d, [(1136, 440), (1136, 300)], 6); limb(d, [(1106, 326), (1166, 326)], 6); limb(d, [(1116, 352), (1156, 352)], 6); K = k
def lap(d): limb(d, [(762, 462), (822, 462)], 7); limb(d, [(762, 462), (742, 412)], 7)
def screen(d): limb(d, [(767, 456), (749, 412)], 4)
def cable(d): limb(d, [(904, 404), (940, 430), (970, 474), (1000, 490), (1028, 488)], 6)
body_m, roof_m, lap_m, scr_m, cab_m = map(draw, (body, roof, lap, screen, cable)); solid = np.clip(body_m + roof_m + lap_m + cab_m, 0, 1)
soft = cv2.GaussianBlur(body_m, (0, 0), 3); gx = cv2.Sobel(soft, cv2.CV_32F, 1, 0) * body_m
gy = cv2.Sobel(np.clip(cv2.GaussianBlur(roof_m, (0, 0), 2), 0, 1), cv2.CV_32F, 0, 1) * roof_m
rim_gold = np.clip(-gx * 2.2, 0, 1); rim_cyan = np.clip(gx * 2.2, 0, .8) * (yy < 500) * (xx < 850)
beam = draw(lambda d: d.polygon(P([(766, 454), (750, 412), (836, 356), (842, 400)]), 255)) * (1 - solid) * .42
vis = draw(lambda d: limb(d, [(838, 362), (860, 361)], 7))
stripes = draw(lambda d: [limb(d, [(886, y), (903, y - 5)], 4) for y in (420, 438, 456)])

name_f = ImageFont.truetype(str(HERE / "ChakraPetch-Bold.ttf"), 116); tag_f = ImageFont.truetype(str(HERE / "ShareTechMono.ttf"), 27)
def text_mask(items):
    im = Image.new("L", (W, H)); d = ImageDraw.Draw(im)
    for x, y, s, f in items: d.text((x, y), s, 255, f, anchor="ls")
    return np.asarray(im, np.float32)[..., None] / 255
NAME = text_mask([(50, 232, "DAVID", name_f), (50, 336, "YULIANTO", name_f)])
TAG = text_mask([(54, 118, "KUDUS, ID // APPLICATION DEVELOPER", tag_f)]); SUB = text_mask([(54, 392, "FULL-STACK / MOBILE / IOT / AI", tag_f)])
quiet = np.clip(cv2.GaussianBlur((cv2.dilate(np.maximum.reduce([NAME, TAG, SUB])[..., 0], np.ones((25, 25))) > .1).astype(np.float32), (0, 0), 12), 0, 1)
sparks = [dict(ph=rng.random(), x=rng.uniform(706, 780), amp=rng.uniform(8, 46), up=rng.uniform(210, 430), lean=rng.uniform(-190, 60), k=rng.integers(1, 3), c=rng.integers(len(CODE))) for _ in range(110)]
jit = (rng.random((ROWS, COLS)) - .5) * .07
cell = lambda a: cv2.resize(a, (COLS, ROWS), interpolation=cv2.INTER_AREA)

def frame(i):
    t = i / N; tau = 2 * np.pi * t
    cl = np.tile(np.roll(cloud, int(600 * t), 1), (1, 2))[:, :W]
    m = moon * (1 - .5 * cl * (r < 1.02))
    col = m[..., None] * (CREAM * (1 - .35 * (dy[..., None] * .5 + .5)) + np.float32([10, 4, 0])) 
    col += halo[..., None] * BLUE * (.40 + .04 * np.sin(tau)) + (cl * halo)[..., None] * np.float32([60, 60, 90]) * .6
    cm = (city > 0)[..., None]; col = np.where(cm, city[..., None] * np.float32([120, 160, 255]) * 1.3, col)
    s = solid[..., None]; col = col * (1 - s) + s * np.float32([5, 7, 14]) + (roof_m * (1 - body_m))[..., None] * np.float32([9, 13, 34])
    flick = .85 + .15 * np.sin(3 * tau)
    col += rim_gold[..., None] * GOLD + rim_cyan[..., None] * CYAN * .8 * flick + np.clip(gy * 2, 0, 1)[..., None] * GOLD * .8 + beam[..., None] * CYAN * flick
    for mk, c in ((scr_m, CYAN), (vis, CYAN), (stripes, GOLD)): col = col * (1 - mk[..., None]) + mk[..., None] * c
    pulse = np.clip(1 - np.abs(((xx - 923) / 167 - (2 * t) % 1)) * 7, 0, 1) * cab_m; col += (cab_m * .25 + pulse)[..., None] * GOLD
    c = np.clip(cell(col), 0, 255); lum = c.max(2) / 255
    idx = np.clip(((lum**.7 + jit * (lum > .05)) * (NR - 1)), 0, NR - 1).astype(int)
    ex, ey = cv2.Sobel(lum, cv2.CV_32F, 1, 0), cv2.Sobel(lum, cv2.CV_32F, 0, 1); mag = np.hypot(ex, ey)
    o = (np.round(np.arctan2(ey * .6, ex) / (np.pi / 4)).astype(int)) % 4; idx = np.where((mag > 1.25) & (lum > .12), E0 + np.array([0, 1, 2, 3])[o], idx)
    tone = np.clip(c / np.maximum(lum[..., None], 1e-3), 0, 255) * np.clip(.30 + lum[..., None] * .9, 0, 1); tone[lum < .02] = 0
    sky = (cell(solid) < .05) & (cell(disc) < .05) & (cell(city) == 0)
    for x, y, p, k in stars:
        if sky[y, x]: idx[y, x] = RAMP.index("+*."[k - 1]); tone[y, x] = np.float32([190, 205, 255]) * (.45 + .4 * np.sin(k * tau + p * 6.28))
    cs = cell(solid)
    for x, y, p, k in wins:
        if cs[y, x] < .05: idx[y, x] = RAMP.index("#"); tone[y, x] = (GOLD, CYAN, PINK)[k] * (.12 if p > .9 and int(p * 97 + t * 6) % 3 == 0 else .55)
    for q in sparks:
        a = (t + q["ph"]) % 1; x = q["x"] + q["lean"] * a**1.4 + q["amp"] * np.sin(q["k"] * 2 * np.pi * a + q["ph"] * 6.28) * a; y = 432 - q["up"] * a
        cx, cy = int(x // CW), int(y // CH)
        if 0 <= cx < COLS and 0 <= cy < ROWS and cs[cy, cx] < .3:
            idx[cy, cx] = C0 + (q["c"] + int(a * 9)) % len(CODE); tone[cy, cx] = GOLD * np.clip(1.25 * (1 - a)**.6, 0, 1.1)
    px = ATLAS[idx].transpose(0, 2, 1, 3).reshape(H, W)[..., None] * np.repeat(np.repeat(tone, CH, 0), CW, 1).astype(np.float32)
    fill = np.repeat(np.repeat(tone * (lum[..., None] * .42), CH, 0), CW, 1).astype(np.float32)
    px = px * 1.25 + fill + cv2.GaussianBlur(px, (0, 0), 7) * .55
    px *= 1 - .88 * quiet[..., None]; px += np.float32([4, 6, 13])
    g = {60: 10, 61: -7, 63: 14, 64: -5}.get(i, 0)
    for off, c in ((-5 - g, CYAN), (5 + g, PINK)):
        gm = np.roll(NAME, off, 1); band = ((yy // 14 + i // 6 * (g != 0)) % 3 == (off > 0))[..., None]; px = px * (1 - gm * band) + gm * band * c
    nm = NAME
    if g: nm = NAME.copy(); nm[170:192] = np.roll(NAME[170:192], g * 2, 1); nm[290:306] = np.roll(NAME[290:306], -g * 2, 1)
    for mk, c in ((nm, np.float32([252, 238, 10])), (TAG, np.float32([252, 238, 10])), (SUB, np.float32([243, 239, 250]))): px = px * (1 - mk) + mk * c
    return Image.fromarray(np.clip(px, 0, 255).astype(np.uint8))

if __name__ == "__main__":
    if len(sys.argv) > 1: frame(int(sys.argv[1])).save(sys.argv[2])
    else:
        fr = [frame(i) for i in range(N)]
        fr[0].save(HERE.parent / "assets/hero.webp", save_all=True, append_images=fr[1:], duration=round(1000 / FPS), loop=0, quality=62, method=4)
