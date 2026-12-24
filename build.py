"""Builds the panels: python scripts/build.py   (edit the text below, rerun, commit). The hero lives in hero.py."""
import math
from theme import *

# ───────────────────────── DOSSIER ─────────────────────────
rows = [("ROLE", "Application Developer Intern"), ("CORP", "PT Hartono Istana Teknologi (Polytron)"), ("TRAINING", "Computer Science, Binus University"),
        ("LEARNING", "LLM agents, RAG, privacy-first AI"), ("OFF-GRID", "Minecraft servers and custom plugins")]
b = f'<g transform="translate(0,2)">{cut(1,20,878,276,24,PANEL,"#2A3A66")}{head("DOSSIER","FILE D4V1DYL")}'
b += cut(28, 66, 196, 204, 20, Y)
def ball(phase, cols=23, lines=13):
    """One frame of a turning ASCII moon."""
    out = []
    for r in range(lines):
        y, row = (r + .5) / lines * 2 - 1, ""
        for c in range(cols):
            x = (c + .5) / cols * 2 - 1; d = x * x + y * y
            if d > 1: row += "\u00a0"; continue
            z = math.sqrt(1 - d); lon = math.atan2(x, z) + phase
            sea = math.sin(3 * lon + 2 * math.sin(3 * y)) * math.cos(4 * y + math.sin(3 * lon)) + .4 * math.sin(6 * lon - 5 * y)
            row += ".:-=+*oO0#%@"[max(0, min(11, int((z * .75 + .22 * sea + .12) * 12)))]
        out.append(row)
    return out
NF = 12
for n in range(NF):
    b += f'<g class="fr fr{n}" style="animation-delay:{n*.2-NF*.2:.1f}s">' + "".join(txt(126, 90 + i * 11.6, l, 14, BG, "t", 'text-anchor="middle"') for i, l in enumerate(ball(2 * math.pi / 3 * n / NF))) + "</g>"
b += txt(126, 258, "ID 2077-KDS", 18, BG, "t", 'text-anchor="middle"')
for i, (k, v) in enumerate(rows):
    y = 96 + i * 40
    b += txt(252, y, k, 16, C) + txt(350, y, v, 19, TXT, "d") + (f'<path d="M252,{y+14}H852" stroke="#1D2947"/>' if i < 4 else "")
save("dossier.svg", 880, 300, b + "</g>", title="Dossier: " + "; ".join(f"{k}: {v}" for k, v in rows),
     css="@keyframes fr{0%{opacity:1}8.333%,100%{opacity:0}}.fr{opacity:0;animation:fr 2.4s steps(1) infinite}@media(prefers-reduced-motion:reduce){.fr0{opacity:1}}")

# ───────────────────────── LOADOUT ─────────────────────────
slots = [("LANGUAGES", Y, ["PHP", "TypeScript", "JavaScript", "Python", "Java", "C#", "C++"]), ("FRONTEND + MOBILE", C, ["React", "Next.js", "React Native", "Angular", "Tailwind", "Xamarin"]),
         ("BACKEND", M, ["Laravel", "Node.js", "Express", "Spring", "FastAPI", ".NET"]), ("DATA", G, ["MySQL", "PostgreSQL", "SQL Server", "MongoDB", "Redis"]),
         ("HARDWARE", M, ["ESP32", "Arduino", "Raspberry Pi"]), ("OPS", C, ["Git", "Docker", "Linux", "Nginx", "GitHub Actions", "Postman"])]
b = f'<g transform="translate(0,2)">{cut(1,20,878,466,24,PANEL,"#2A3A66")}{head("LOADOUT","6 SLOTS ONLINE")}'
for i, (n, col, items) in enumerate(slots):
    x, y = 24 + (i % 2) * 422, 62 + (i // 2) * 138
    b += cut(x, y, 410, 126, 14, "#060913") + f'<rect x="{x}" y="{y}" width="5" height="112" fill="{col}"/>' + txt(x + 20, y + 27, n, 18, col, "t")
    b += f'<circle cx="{x+384}" cy="{y+21}" r="5" fill="{col}" class="bl" style="animation-delay:-{i*.37:.2f}s"/>'
    cx, cy = x + 20, y + 42
    for it in items:
        w = round(width(it, 17)) + 22
        if cx + w > x + 402: cx, cy = x + 20, cy + 38
        b += f'<path d="M{cx},{cy}h{w-8:.0f}l8,8v22h-{w:.0f}z" fill="#111A31" stroke="#33477A"/>' + txt(cx + 10, cy + 21, it, 17, TXT, "d")
        cx += round(w) + 8
save("loadout.svg", 880, 490, b + "</g>", title="Tech stack. " + ". ".join(f"{n}: {', '.join(i)}" for n, _, i in slots))

# ───────────────────────── GIGS ─────────────────────────
save("gigs-head.svg", 880, 44, f'<g transform="translate(0,2)">{head("GIGS","SELECTED WORK")}</g>', title="Gigs: selected work")
def icon(k, col):
    return {"wave": '<path d="M-30,-4q10,-14 20,0t20,0t20,0M-30,12q10,-14 20,0t20,0t20,0M-30,28q10,-14 20,0t20,0t20,0M0,-34v16M-8,-28l8,-8 8,8"/>',
     "chip": '<path d="M-18,-18h36v36h-36zM-7,-7h14v14h-14zM-10,-18v-12M0,-18v-12M10,-18v-12M-10,18v12M0,18v12M10,18v12M-18,-10h-12M-18,0h-12M-18,10h-12M18,-10h12M18,0h12M18,10h12"/>',
     "cube": '<path d="M0,-32L28,-16V16L0,32L-28,16V-16ZM0,0V32M0,0L28,-16M0,0L-28,-16"/>'}[k]
b = cut(1, 1, 878, 208, 22, PANEL, C) + f'<path d="M857,1h22v22z" fill="{C}"/><g transform="translate(58,64)" fill="none" stroke="{C}" stroke-width="3" stroke-linejoin="round">{icon("wave",C)}</g>'
b += txt(108, 58, "AQUASHIELD", 30, TXT, "d") + f'<circle cx="114" cy="80" r="5" fill="{C}" class="bl"/>' + txt(126, 86, "PROTOTYPE", 17, C) + txt(852, 58, "IOT FLOOD DETECTION", 19, "#D3DAEA", "t", 'text-anchor="end"')
for i, (t1, t2) in enumerate([("ESP32-C3", "SENSOR NODE"), ("MQTT", "UPLINK"), ("FASTAPI", "BACKEND"), ("REACT NATIVE", "MOBILE APP")]):
    x = 24 + i * 211
    b += cut(x, 114, 176, 74, 12, "#060913", "#33477A") + txt(x + 88, 146, t1, 21, TXT, "d", 'text-anchor="middle"') + txt(x + 88, 172, t2, 16, C, "t", 'text-anchor="middle"')
    if i < 3: b += f'<path d="M{x+180},151h27" stroke="{Y}" stroke-width="3" stroke-dasharray="6 5" class="flow"/>'
save("gig-aquashield.svg", 880, 210, b, title="AquaShield (prototype): IoT flood detection. ESP32-C3 sensor node, MQTT, FastAPI backend, React Native app", css="@keyframes fl{to{stroke-dashoffset:-22}}.flow{animation:fl .8s linear infinite}")
gigs = [("gig-dmtech", "DM TECH SUPPLY", "chip", M, ["Online store for components,", "Arduino modules and tools"], "DMTECHSUPPLY.COM", "LIVE"),
        ("gig-minecraft", "MINECRAFT", "cube", G, ["Running Minecraft servers and", "writing plugins for them"], "SERVERS / PLUGINS", "SIDE GIG")]
for f, n, ic, col, lines, stack, st in gigs:
    b = cut(1, 1, 430, 208, 22, PANEL, col) + f'<path d="M409,1h22v22z" fill="{col}"/>'
    b += f'<g transform="translate(58,64)" fill="none" stroke="{col}" stroke-width="3" stroke-linejoin="round">{icon(ic,col)}</g>'
    b += txt(108, 58, n, 30, TXT, "d") + f'<circle cx="114" cy="80" r="5" fill="{col}" class="bl"/>' + txt(126, 86, st, 17, col)
    b += "".join(txt(24, 130 + i * 24, l, 19, "#D3DAEA") for i, l in enumerate(lines))
    b += f'<rect x="24" y="172" width="{len(stack)*9.4+18:.0f}" height="25" fill="{col}"/>' + txt(33, 190, stack, 17, BG)
    save(f + ".svg", 432, 210, b, title=f"{n} ({st.lower()}): {' '.join(lines)}. {stack}")

# ───────────────────────── SMALL PARTS ─────────────────────────
save("grid-head.svg", 880, 44, f'<g transform="translate(0,2)">{head("ICE BREAKER","CONTRIBUTION GRID")}</g>', title="Contribution grid")
save("contact-head.svg", 880, 44, f'<g transform="translate(0,2)">{head("OPEN CHANNEL","SAY HI")}</g>', title="Open channel: contact")
for f, label, col in [("github", "GITHUB", Y), ("store", "DM TECH SUPPLY", M), ("linkedin", "LINKEDIN", C), ("email", "EMAIL", G)]:
    w = int(width(label, 21) + 62)
    save(f"btn-{f}.svg", w, 48, cut(1, 1, w - 2, 46, 12, col) + f'<path d="M18,16l9,8-9,8" fill="none" stroke="{BG}" stroke-width="4"/>' + txt(40, 32, label, 21, BG, "d"), title=label)
b = f'<path d="M0,30H300l20,-18H560l20,18H880" fill="none" stroke="{Y}" stroke-width="2"/><g clip-path="url(#k)"><rect class="sw" x="0" y="0" width="120" height="60" fill="{C}" opacity=".9"/></g>'
b += hazard(330, 22, 220, 12) + txt(440, 66, "END OF TRANSMISSION", 18, DIM, "t", 'text-anchor="middle"')
save("footer.svg", 880, 80, b, title="End of transmission", defs='<clipPath id="k"><path d="M0,29H300v2H0zM580,29H880v2H580z"/></clipPath>', css=".sw{animation:sweep 5s linear infinite}")
