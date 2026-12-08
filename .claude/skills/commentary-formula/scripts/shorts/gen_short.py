"""Generate a HyperFrames composition for one Short: captions, hook banner, progress bar, graphics, SFX."""
import json, re, subprocess, sys, os, shutil

ROOT = 'video-projects/<slug>'  # EDIT: the project folder (reference copy from the gym-reaction project)
name = sys.argv[1]
D = f'{ROOT}/shorts/{name}'
TL = json.load(open(f'{D}/timeline.json'))
WORDS = json.load(open(f'{ROOT}/assets/gym.words.json'))['words']
DUR = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{D}/base.mp4']).decode())


def LAY(out_t):
    for p in TL:
        if p['out'][0] <= out_t < p['out'][1]:
            return p['layout']
    return 'C'


def FULL(out_t):
    return LAY(out_t) == 'U' and name in ('s1-pissed', 's4-ruin-my-day')


def T(src):
    """Source seconds -> Short seconds (None if that moment is not in the Short)."""
    for p in TL:
        s, e = p['src']
        if s <= src < e:
            return round(p['out'][0] + (src - s), 3)
    return None


# ---------- clip-space -> screen mapping for the bottom half ----------
def clip_xy(cx, cy, Y):
    return round((cx - 110) * 1080 / 1104), round(960 + (cy - Y) * 960 / 981)


CENSOR = {'fucking': 'F**KING', 'fuck': 'F**K', 'shit': 'SH*T', 'shit.': 'SH*T'}
clips, js, SFX = [], [], []


def timed(id_, start, end, track, cls, inner, style=''):
    st = f' style="{style}"' if style else ''
    clips.append(f'<div id="{id_}" class="{cls} clip" data-start="{start}" data-duration="{round(end - start, 3)}" data-track-index="{track}"{st}>{inner}</div>')


def J(s):
    js.append(s)


def sfx(t, n, v):
    if t is not None:
        SFX.append((round(t, 2), n, v))


# ---------- captions ----------
ws = []
for w in WORDS:
    t = T(w['start'])
    if t is None:
        continue
    txt = w['text'].strip()
    key = re.sub(r'[^a-z.]', '', txt.lower())
    disp = CENSOR.get(key) or re.sub(r'[^\w\'?!]', '', txt).upper()
    if not disp:
        continue
    ws.append(dict(t=t, e=T(min(w['end'], w['start'] + 1.2) - 0.001) or t + 0.3, d=disp, end_punct=txt[-1:] in '.?!,'))
ws.sort(key=lambda w: w['t'])
chunks, cur = [], []
for i, w in enumerate(ws):
    cur.append(w)
    nxt = ws[i + 1] if i + 1 < len(ws) else None
    if len(cur) >= 3 or w['end_punct'] or not nxt or nxt['t'] - w['e'] > 0.35 or sum(len(x['d']) for x in cur) > 13:
        chunks.append(cur)
        cur = []
CAP_END = {}
for i, ch in enumerate(chunks):
    a = max(0.0, ch[0]['t'] - 0.05)
    nxt = chunks[i + 1][0]['t'] - 0.05 if i + 1 < len(chunks) else DUR
    b = round(min(nxt, ch[-1]['e'] + 0.45), 3)
    if b - a < 0.2:
        b = round(a + 0.2, 3)
    inner = ' '.join(f'<span id="cw{i}_{j}">{w["d"]}</span>' for j, w in enumerate(ch))
    trk = next(k for k in (3, 4, 5, 13) if CAP_END.get(k, -1) <= a)
    CAP_END[trk] = b
    timed(f'cap{i}', round(a, 3), b, trk, 'cap', inner, 'top:1470px' if FULL(a + 0.06) else '')
    J(f'tl.fromTo("#cap{i}", {{ scale: 0.7, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.12, ease: "back.out(2.5)" }}, {round(a, 3)});')
    for j, w in enumerate(ch):
        J(f'tl.set("#cw{i}_{j}", {{ color: "#ffd60a" }}, {w["t"]});')
        if j + 1 < len(ch):
            J(f'tl.set("#cw{i}_{j}", {{ color: "#ffffff" }}, {ch[j + 1]["t"]});')

# ---------- shared graphics ----------
GHOST = '<svg width="150" height="190" viewBox="0 0 150 190"><path d="M75 8 C 30 8 14 44 14 84 L 14 170 L 34 152 L 54 172 L 75 152 L 96 172 L 116 152 L 136 170 L 136 84 C 136 44 120 8 75 8 Z" fill="rgba(246,242,236,0.92)" stroke="#15110f" stroke-width="6"/><ellipse cx="54" cy="78" rx="10" ry="15" fill="#15110f"/><ellipse cx="96" cy="78" rx="10" ry="15" fill="#15110f"/><ellipse cx="75" cy="118" rx="12" ry="16" fill="#15110f"/></svg>'


def hook(lines):
    end = 3.2
    timed('hook', 0, end, 6, 'hook', '<br>'.join(lines), 'left:50px;right:50px;top:70px')
    J('tl.fromTo("#hook", { y: -60, opacity: 0, scale: 0.9 }, { y: 0, opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)" }, 0.05);')
    J(f'tl.to("#hook", {{ y: -40, opacity: 0, duration: 0.25, ease: "power2.in" }}, {end - 0.25});')
    sfx(0.05, 'whoosh', 0.3)


def ghost(id_, src_t, x, y, souls=None, rise=380):
    t = T(src_t)
    if t is None:
        return
    end = round(t + 2.6, 3)
    inner = f'<div class="gw" id="{id_}-g" style="left:{x - 75}px;top:{y - 95}px">{GHOST}</div>'
    if souls:
        hy = 300 if FULL(t) else 1000
        inner += f'<div class="hud" id="{id_}-h" style="right:40px;top:{hy}px">SOULS LOST: <b>{souls}</b></div>'
    timed(id_, t, end, 7, 'fx', inner, 'inset:0')
    J(f'tl.fromTo("#{id_}-g", {{ scaleX: 0.3, scaleY: 0.15, opacity: 0, y: 40, transformOrigin: "50% 100%" }}, {{ scaleX: 1, scaleY: 1, opacity: 1, y: 0, duration: 0.45, ease: "back.out(2.4)" }}, {t});')
    J(f'tl.to("#{id_}-g", {{ y: -{rise}, duration: 2.1, ease: "sine.in" }}, {round(t + 0.45, 3)});')
    J(f'tl.fromTo("#{id_}-g", {{ x: -18 }}, {{ x: 18, duration: 0.42, repeat: 4, yoyo: true, ease: "sine.inOut" }}, {round(t + 0.45, 3)});')
    J(f'tl.to("#{id_}-g", {{ opacity: 0, duration: 0.5 }}, {round(end - 0.55, 3)});')
    if souls:
        J(f'tl.fromTo("#{id_}-h", {{ scale: 0.5, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.4, ease: "back.out(2.2)" }}, {round(t + 0.3, 3)});')
        J(f'tl.to("#{id_}-h", {{ opacity: 0, duration: 0.3 }}, {round(end - 0.35, 3)});')
    sfx(t, 'whoosh', 0.24)


def card(id_, src_a, src_b, html, reveals=(), style='left:40px;top:600px'):
    a, b = T(src_a), T(src_b)
    if a is None or b is None:
        return
    timed(id_, a, b, 8, 'card', html, style)
    J(f'tl.fromTo("#{id_}", {{ y: 24, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.4, ease: "power3.out" }}, {a});')
    for sel, st in reveals:
        t = T(st)
        J(f'tl.set("{sel}", {{ opacity: 0 }}, {a}); tl.fromTo("{sel}", {{ scale: 0.4, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.35, ease: "back.out(2.2)" }}, {t});')
        sfx(t, 'pop', 0.22)
    J(f'tl.to("#{id_}", {{ opacity: 0, duration: 0.3 }}, {round(b - 0.3, 3)});')
    sfx(a, 'whoosh', 0.2)


def slam(id_, src_t, src_end, text, style):
    t, e = T(src_t), T(src_end)
    if t is None or e is None:
        return
    timed(id_, t, e, 9, 'slam', text, style)
    J(f'tl.fromTo("#{id_}", {{ scale: 1.9, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.16, ease: "power4.in" }}, {t});')
    J(f'tl.fromTo("#{id_}", {{ x: -12 }}, {{ x: 12, duration: 0.05, repeat: 5, yoyo: true, ease: "none", immediateRender: false }}, {round(t + 0.16, 3)}).set("#{id_}", {{ x: 0 }}, {round(t + 0.48, 3)});')
    J(f'tl.to("#{id_}", {{ opacity: 0, duration: 0.25 }}, {round(e - 0.25, 3)});')
    sfx(round(t + 0.14, 2), 'thud', 0.17)


def toast(id_, src_t, title, sub, hold=2.6):
    t = T(src_t)
    if t is None:
        return
    timed(id_, t, round(t + hold + 0.4, 3), 10, 'ach', f'<div class="ach-k">{title}</div><div class="ach-t">{sub}</div>', 'left:60px;right:60px;top:50px')
    J(f'tl.fromTo("#{id_}", {{ y: -160, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.45, ease: "back.out(1.6)" }}, {t}); tl.to("#{id_}", {{ y: -160, opacity: 0, duration: 0.35, ease: "power2.in" }}, {round(t + hold, 3)});')
    sfx(t, 'chime', 0.3)


def counter(id_, src_a, src_b, times, total_src, total_html, label):
    a, b = T(src_a), T(src_b)
    plates = ''.join(f'<rect class="pl pl{i}" x="{150 - (i + 1) * 17}" y="10" width="14" height="80" rx="4"/><rect class="pr pr{i}" x="{330 + i * 17}" y="10" width="14" height="80" rx="4"/>' for i in range(len(times)))
    html = (f'<div class="eyebrow">{label}</div><div class="cnt" id="{id_}-n"></div>'
            f'<svg width="480" height="100" viewBox="0 0 480 100"><rect x="0" y="44" width="480" height="10" rx="5" fill="#bfb8ae"/><g fill="#ffb938" stroke="#15110f" stroke-width="3">{plates}</g></svg>'
            f'<div class="total" id="{id_}-t">{total_html}</div>')
    timed(id_, a, b, 8, 'card', html, 'left:40px;top:560px')
    J(f'tl.fromTo("#{id_}", {{ y: 24, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.35, ease: "power3.out" }}, {a});')
    J(f'tl.set(["#{id_} .pl", "#{id_} .pr", "#{id_}-t"], {{ opacity: 0 }}, {a});')
    for i, st in enumerate(times):
        t = T(st)
        J(f'tl.fromTo(["#{id_} .pl{i}", "#{id_} .pr{i}"], {{ opacity: 0, scaleY: 0.3, transformOrigin: "50% 50%" }}, {{ opacity: 1, scaleY: 1, duration: 0.16, ease: "back.out(2)" }}, {t}); tl.set("#{id_}-n", {{ textContent: "{i + 1}" }}, {t});')
        sfx(t, 'clank', 0.14)
    tt = T(total_src)
    J(f'tl.fromTo("#{id_}-t", {{ scale: 1.4, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.18, ease: "power4.in" }}, {tt});')
    J(f'tl.to("#{id_}", {{ opacity: 0, duration: 0.3 }}, {round(b - 0.3, 3)});')
    sfx(round(tt + 0.14, 2), 'thud', 0.14)


def qmarks(src_t):
    t = T(src_t)
    if t is None:
        return
    inner = ''.join(f'<div class="qm" style="left:{x}px;top:{y}px;font-size:{s}px">?</div>' for x, y, s in [(80, 120, 150), (830, 90, 190), (870, 500, 120)])
    end = round(min(DUR, t + 2.6), 3)
    timed('qms', t, end, 7, 'fx', inner, 'inset:0')
    J(f'tl.to("#qms", {{ opacity: 0, duration: 0.3 }}, {round(end - 0.3, 3)});')
    J(f'gsap.utils.toArray("#qms .qm").forEach((q, i) => tl.fromTo(q, {{ scale: 0.2, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.4, ease: "back.out(2.2)" }}, {t} + i * 0.16));')
    for i in range(3):
        sfx(round(t + i * 0.16, 2), 'pop', 0.2)




PLATE = ('<svg width="150" height="150" viewBox="0 0 150 150"><circle cx="75" cy="75" r="70" fill="#1c1a19" stroke="#000" stroke-width="5"/>'
         '<circle cx="75" cy="75" r="52" fill="none" stroke="#3a3634" stroke-width="4"/><circle cx="75" cy="75" r="14" fill="#9a948c" stroke="#000" stroke-width="4"/>'
         '<text x="75" y="44" text-anchor="middle" font-family="InterDisplay" font-weight="900" font-size="26" fill="#ffb938">45</text>'
         '<text x="75" y="124" text-anchor="middle" font-family="InterDisplay" font-weight="900" font-size="18" fill="#f6f2ec">LB</text></svg>')


def plates_rain(id_, src_t, xs=(90, 300, 520, 730, 900, 200, 640), floor=1770, dur=3.2):
    """45 lb plates drop into the bottom half, bounce, and pile up."""
    t = T(src_t)
    if t is None:
        return
    inner = ''.join(f'<div class="plate" style="left:{x - 75}px;top:{floor - 150 - (i % 3) * 30}px">{PLATE}</div>' for i, x in enumerate(xs))
    timed(id_, t, round(t + dur, 3), 12, 'fx', inner, 'inset:0')
    J(f'gsap.utils.toArray("#{id_} .plate").forEach((p, i) => tl.fromTo(p, {{ y: -1000 - i * 40, rotation: -40 + i * 23, opacity: 1 }}, {{ y: 0, rotation: i * 31, duration: 0.7, ease: "bounce.out" }}, {t} + i * 0.12));')
    J(f'tl.to("#{id_}", {{ opacity: 0, duration: 0.35 }}, {round(t + dur - 0.35, 3)});')
    for i in range(0, len(xs), 2):
        sfx(round(t + i * 0.12 + 0.35, 2), 'clank', 0.16)


def plates_fly(id_, src_t, cx=540, cy=1350, dur=1.6):
    """Plates burst off a bar and fly out sideways ("it's going to be flying off")."""
    t = T(src_t)
    if t is None:
        return
    inner = ''.join(f'<div class="plate" style="left:{cx - 75}px;top:{cy - 75}px">{PLATE}</div>' for _ in range(4))
    timed(id_, t, round(t + dur, 3), 12, 'fx', inner, 'inset:0')
    J(f'const fly{id_.replace("-", "")} = [[-760, -380], [760, -300], [-700, 220], [720, 300]];')
    J(f'gsap.utils.toArray("#{id_} .plate").forEach((p, i) => tl.fromTo(p, {{ x: 0, y: 0, scale: 0.5, rotation: 0, opacity: 1 }}, {{ x: fly{id_.replace("-", "")}[i][0], y: fly{id_.replace("-", "")}[i][1], scale: 1.1, rotation: (i % 2 ? 1 : -1) * 540, duration: 1.1, ease: "power2.out" }}, {t} + i * 0.05));')
    J(f'tl.to("#{id_}", {{ opacity: 0, duration: 0.3 }}, {round(t + dur - 0.3, 3)});')
    sfx(t, 'whoosh', 0.3)
    sfx(round(t + 0.05, 2), 'clank', 0.18)

# ---------- per-Short beats ----------
if name == 's1-pissed':
    hook(['GUIDE TO', '<b>INJURYMAXXING</b>'])
    ghost('g1', 33.1, 840, 1380, souls=1, rise=700)
    card('db', 43.0, 51.0, '<div class="eyebrow">One in each hand</div><div class="row"><span id="d1">150 LB</span><span id="dp" class="am">+</span><span id="d2">150 LB</span></div><div class="total" id="dt">= <b>300 LB</b></div>',
         reveals=[('#d1', 43.62), ('#dp', 44.2), ('#d2', 44.62), ('#dt', 45.4)], style='left:40px;top:1100px')
    slam('fv', 60.45, 61.89, 'FIRST VIDEO.<br><b>PISSED.</b>', 'left:30px;right:30px;top:1080px')
elif name == 's2-new-exercise':
    hook(['<b>INJURYMAXING:</b>', 'NEW EXERCISE UNLOCKED'])
    toast('a1', 123.96, 'Achievement unlocked', 'Invented a new exercise')
    card('risk', 138.6, 143.3, '<div class="eyebrow">Lower-back injury risk</div><div class="big x" id="rk">INJURYMAXING</div>', reveals=[('#rk', 139.6)])
    ghost('g2', 143.36, *clip_xy(355, 1340, 459), souls=1, rise=500)
    slam('ph', 163.0, 165.0, 'PHYSIO<br><b>NEEDED.</b>', 'left:40px;right:40px;top:1240px')
elif name == 's3-eight-plates':
    hook(['<b>INJURYMAXING</b> WITH', '8 PLATES A SIDE'])
    counter('cnt', 312.1, 321.0, [312.42, 312.96, 313.30, 313.66, 313.98, 314.36, 314.70, 315.12], 318.0, '8 × 45 × 2 + BAR = <b>765 LB</b>', 'Plates each side')
    ghost('g3', 325.38, *clip_xy(675, 340, 260), souls=1, rise=330)
    slam('nt', 328.4, 333.2, '<span class="green">NINJA TURTLE MODE</span>', 'left:40px;right:40px;top:1500px')
    toast('r1', 346.28, 'Respect +1', 'Holding his lower back right')
    toast('r2', 353.9, 'Respect +1', 'Respect level: 2')
elif name == 's4-ruin-my-day':
    qmarks(505.84)
    slam('rd', 416.6, 417.9, 'RUIN<br><b>MY DAY.</b>', 'left:40px;right:40px;top:1080px')
    plates_rain('rain', 418.6)                     # "I see all the 45s are taken"
    plates_fly('fly', 429.1)                       # "it's going to be flying off"
    card('ver', 430.4, 436.6, '<div class="eyebrow">The verdict</div><div class="row2"><span>Strength</span><b class="g">10/10</b></div><div class="row2" id="v2"><span>Gym etiquette</span><b class="x">0/10</b></div><div class="row2" id="v3"><span>Safety of everyone else</span><b class="x">✕</b></div>',
         reveals=[('#v2', 430.8), ('#v3', 431.6)], style='left:40px;right:40px;top:1080px')
    slam('cx', 436.75, 440.08, 'CANCEL YOUR<br><b>MEMBERSHIP.</b>', 'left:30px;right:30px;top:1060px')

# ---------- divider only while the screen is split ----------
for i, part in enumerate(TL):
    if part['layout'] in ('C', 'F', 'FC') or name not in ('s1-pissed', 's4-ruin-my-day'):
        clips.append(f'<div id="seam{i}" class="seam clip" data-start="{part["out"][0]}" data-duration="{round(part["out"][1] - part["out"][0], 3)}" data-track-index="2"></div>')

# ---------- progress bar ----------
clips.append(f'<div id="prog" class="clip" data-start="0" data-duration="{round(DUR, 3)}" data-track-index="11"></div>')
J(f'tl.fromTo("#prog", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {round(DUR, 3)}, ease: "none" }}, 0);')

# ---------- SFX tracks ----------
durs = {}
for f in ['pop', 'whoosh', 'thud', 'tick', 'buzz', 'chime', 'clank']:
    durs[f] = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{ROOT}/comp/assets/sfx/{f}.wav']).decode())
SFX.sort()
last, aud = {}, []
for i, (t, f, v) in enumerate(SFX):
    tr = next(k for k in range(20, 30) if last.get(k, -1) <= t - 0.02)
    last[tr] = t + durs[f]
    aud.append(f'<audio id="sfx-{i:02d}" data-start="{t:.2f}" data-duration="{durs[f]:.3f}" data-track-index="{tr}" data-volume="{v}" src="assets/sfx/{f}.wav"></audio>')

CSS = open(f'{ROOT}/shorts/short.css').read()
comp = f'{D}/comp'
os.makedirs(f'{comp}/assets', exist_ok=True)
for sub in ('sfx', 'fonts'):
    shutil.copytree(f'{ROOT}/comp/assets/{sub}', f'{comp}/assets/{sub}', dirs_exist_ok=True)
shutil.copy(f'{ROOT}/comp/assets/gsap.min.js', f'{comp}/assets/')
shutil.copy(f'{D}/base.mp4', f'{comp}/assets/base.mp4')
html = f'''<!doctype html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<title>{name}</title><script src="assets/gsap.min.js"></script><style>{CSS}</style></head>
<body>
  <div id="root" data-composition-id="{name}" data-start="0" data-duration="{round(DUR, 3)}" data-width="1080" data-height="1920">
    <div id="cam"><video id="footage" data-start="0" data-duration="{round(DUR, 3)}" data-track-index="0" src="assets/base.mp4" muted playsinline></video></div>
    <audio id="footage-audio" data-start="0" data-duration="{round(DUR, 3)}" data-track-index="1" data-volume="1" src="assets/base.mp4"></audio>
    {chr(10).join("    " + c for c in clips)}
    {chr(10).join("    " + a for a in aud)}
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join("    " + s for s in js)}
    window.__timelines["{name}"] = tl;
  </script>
</body></html>
'''
open(f'{comp}/index.html', 'w').write(html)
print(name, 'dur', round(DUR, 2), 'captions', len(chunks), 'sfx', len(SFX))
