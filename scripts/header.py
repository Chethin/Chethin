"""Render the profile header card and link pills as SVGs (run once, output is committed).

    python3 scripts/header.py
"""
import base64
import os
import random

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
ASSETS = os.path.join(ROOT, 'assets')
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = 'ui-monospace,SFMono-Regular,Menlo,Consolas,monospace'

ROLE = ('Forward Deployed Engineer', 'Lyra')
SUB = 'Co-founder of PaperSetter  ·  First-Class Honours @ ANU'
TAGLINE = 'I make software fast, and sometimes 3D.'


NAME = 'Chethin Weerakkody'
# where each letter of the name ends in name.png (1268px wide), so it can be revealed a letter at a time
NAME_ENDS = (90, 164, 239, 285, 358, 379, 472, 617, 693, 769, 827, 901, 972, 1043, 1117, 1191, 1268)
NAME_W = 392  # drawn width of the name
WPM = 120  # average typing speed, at the usual five characters to a word
LOOP = 32  # seconds before it all gets typed again

# ZSA Voyager, Colemak-DH. Left half reads outer column to inner, right half inner to outer.
LEFT = ('·12345', '·qwfpb', '·arstg', '⇧zxcdv')
RIGHT = ('67890·', 'jluy;·', 'mneio·', 'kh,./⇧')
STAGGER = (5, 5, 1.5, 0, 2, 4)  # how far each column sits below the middle-finger column, outer to inner
PITCH, KEY = 17, 14.6


def keyboard(x, y, presses):
    """Both halves of the board with top-left at (x, y). presses is [(key, down, up)] in seconds; those keys light up."""
    half = 6 * PITCH
    gap = 16
    keys = {}  # name -> (cx, cy, angle, width)
    for side, rows in ((0, LEFT), (1, RIGHT)):
        x0 = x + side * (half + gap)
        for r, row in enumerate(rows):
            for c, ch in enumerate(row):
                drop = STAGGER[c] if side == 0 else STAGGER[5 - c]
                name = ch if ch not in '·⇧' else f'{"LR"[side]}{ch}{r}'
                keys[name] = (x0 + c * PITCH + PITCH / 2, y + r * PITCH + PITCH / 2 + drop, 0, KEY)
        # two thumb keys under the inner columns, fanned toward the middle
        for i, (dx, dy, ang) in enumerate(((4.55, 4.5, 20), (5.6, 4.98, 32))):
            cx = x0 + dx * PITCH if side == 0 else x0 + half - dx * PITCH
            keys[f'{"LR"[side]}thumb{i}'] = (cx, y + dy * PITCH + 4, ang if side == 0 else -ang, KEY + 1.5)
    keys[' '] = keys.pop('Lthumb0')

    lit = {}
    for k, down, up in presses:
        lit.setdefault(k, []).append((down, up))

    def envelope(times):
        """Opacity keyframes: snap on at each press, hold, then fade."""
        pts = [(0, 0)]
        for i, (down, up) in enumerate(times):
            nxt = times[i + 1][0] if i + 1 < len(times) else LOOP
            if pts[-1][0] < down - .02:
                pts.append((down - .02, pts[-1][1] if pts[-1][0] > 0 and pts[-1][1] > 0 else 0))
            pts.append((down, 1))
            hold, fade = up + .06, up + .46
            if hold < nxt - .03:
                pts.append((hold, 1))
                end = min(fade, nxt - .03)
                pts.append((end, 1 - (end - hold) / (fade - hold)))
        pts.append((LOOP, 0))
        return (f'values="{";".join(f"{v:.2f}" for _, v in pts)}" keyTimes="{";".join(f"{t / LOOP:.4f}" for t, _ in pts)}" '
                f'dur="{LOOP}s" repeatCount="indefinite"')

    caps, glows, legends = [], [], []
    for name, (cx, cy, ang, w) in keys.items():
        turn = f' transform="rotate({ang} {cx:.1f} {cy:.1f})"' if ang else ''
        rect = f'x="{cx - w / 2:.1f}" y="{cy - KEY / 2:.1f}" width="{w:.1f}" height="{KEY}" rx="3.2"{turn}'
        caps.append(f'<rect {rect}/>')
        label = name if len(name) == 1 and name != ' ' else '⇧' if '⇧' in name else ''
        # blank keycaps carry a small dot, like the Voyager's own
        text = (f'<text x="{cx:.1f}" y="{cy + 2.6:.1f}">{label.upper() if label.isalpha() else label}</text>' if label
                else f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.15"/>')
        legends.append(text)
        if name in lit:  # a lit copy of the key, legend and all, that flashes over the plain one
            glows.append(f'<g opacity="0"><animate attributeName="opacity" {envelope(sorted(lit[name]))}/>'
                         f'<rect {rect} fill="#39d353"/>{text}</g>')
    font = f'font-family="{MONO}" font-size="7.4" font-weight="600" text-anchor="middle"'
    return (f'<g fill="#161b22" stroke="#30363d" stroke-width=".8">{"".join(caps)}</g>'
            f'<g fill="#7d8590" {font}>{"".join(legends)}</g><g fill="#0d1117" {font}>{"".join(glows)}</g>')


def typing(text, start, rng, pace=.075):
    """Key presses for a line of text: [(time, char)]. Words come out in quick bursts with a breath between them,
    the way it goes when you know what you are about to type. The rhythm is then stretched to average WPM."""
    t, out = 0, []
    for i, ch in enumerate(text):
        out.append((t, ch))
        nxt = text[i + 1] if i + 1 < len(text) else ''
        if ch == ' ':
            t += rng.uniform(.26, .5) + (.28 if text[i - 1] == ',' else 0)  # think, then the next word
        elif nxt == ch:
            t += pace * 1.25  # the same key twice is an even double tap
        elif nxt in ' ,.':
            t += pace * rng.uniform(.55, .8)  # space and punctuation roll straight off the end of the word
        else:
            t += pace * rng.uniform(.6, 1.3) + (pace if ch.isupper() or ch.isdigit() else 0)
    k = (len(text) - 1) * 12 / WPM / out[-1][0]
    return [(start + t * k, ch) for t, ch in out]


def presses(strokes):
    """Turn typed characters into key presses, holding the opposite hand's shift for capitals."""
    out = []
    for t, ch in strokes:
        k = ch.lower()
        out.append((k, t, t + .07))
        if ch.isupper():
            out.append(('R⇧3' if any(k in row for row in LEFT) else 'L⇧3', t - .13, t + .09))
    return out


def header():
    w, h = 720, 196
    name = base64.b64encode(open(os.path.join(ASSETS, 'name.png'), 'rb').read()).decode()
    rng = random.Random(4)
    cw = 7.25  # monospace advance at 12px
    prompt = '> '
    name_keys = typing(NAME, .7, rng)
    tag_keys = typing(TAGLINE, name_keys[-1][0] + 1.1, rng)
    wipe = LOOP - .5  # everything clears just before the loop restarts
    rep = f'dur="{LOOP}s" repeatCount="indefinite"'

    def steps(attr, pairs, first):
        """A stepped animation: `first` until the first time, then each value from its time on."""
        return (f'<animate attributeName="{attr}" values="{first};{";".join(f"{v:.1f}" for _, v in pairs)};{first}" '
                f'keyTimes="0;{";".join(f"{t / LOOP:.4f}" for t, _ in pairs)};{wipe / LOOP:.4f}" calcMode="discrete" {rep}/>')

    # the name is revealed up to the end of each letter as its key goes down
    scale, ends = NAME_W / 1268, iter(NAME_ENDS)
    name_w = [(t, NAME_W if ch == NAME[-1] else next(ends) * scale) for t, ch in name_keys if ch != ' ']
    tag_w = [(t, (len(prompt) + i + 1) * cw) for i, (t, _) in enumerate(tag_keys)]
    tag_start = tag_keys[0][0] - .5
    full = (len(prompt) + len(TAGLINE)) * cw

    # without animation support the clips stay wide open and everything simply shows
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
         '<style>@keyframes pulse{0%,100%{opacity:1}50%{opacity:.35}}.pulse{animation:pulse 2.4s ease-in-out infinite}'
         '@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}.cursor{animation:blink 1s step-end infinite}</style>',
         '<defs><clipPath id="card"><rect width="720" height="196" rx="10"/></clipPath>'
         f'<clipPath id="named"><rect x="40" y="30" height="56" width="{NAME_W}">{steps("width", name_w, 0)}</rect></clipPath>'
         f'<clipPath id="typed"><rect x="40" y="148" height="20" width="{full:.1f}">'
         f'{steps("width", [(tag_start, len(prompt) * cw)] + tag_w, 0)}</rect></clipPath></defs>',
         '<g clip-path="url(#card)">',
         '<rect width="100%" height="100%" fill="#0d1117"/>']

    # name with a bar cursor that hands over to the tagline's block cursor
    o.append(f'<image clip-path="url(#named)" x="40" y="36" width="{NAME_W}" height="{NAME_W * 140 / 1268:.1f}" href="data:image/png;base64,{name}"/>')
    o.append(f'<g opacity="0"><animate attributeName="opacity" values="1;0;0" keyTimes="0;{tag_start / LOOP:.4f};1" calcMode="discrete" {rep}/>'
             f'<rect class="cursor" y="36" width="2.5" height="42" fill="#e6edf3">'
             f'{steps("x", [(t, 40 + v + 5) for t, v in name_w], 40)}</rect></g>')
    o.append('<circle cx="45" cy="108" r="4" fill="none" stroke="#39d353">'
             '<animate attributeName="r" values="4;10" dur="2.4s" repeatCount="indefinite"/>'
             '<animate attributeName="opacity" values=".6;0" dur="2.4s" repeatCount="indefinite"/></circle>'
             '<circle class="pulse" cx="45" cy="108" r="3.5" fill="#39d353"/>')
    o.append(f'<text x="58" y="113" fill="#e6edf3" font-family="{SANS}" font-size="16" font-weight="500">{ROLE[0]} '
             f'<tspan fill="#7d8590" font-weight="400">@</tspan> <tspan fill="#39d353" font-weight="600">{ROLE[1]}</tspan></text>')
    o.append(f'<text x="40" y="137" fill="#9198a1" font-family="{SANS}" font-size="13" xml:space="preserve">{SUB}</text>')

    o.append(f'<g clip-path="url(#typed)"><text x="40" y="162" fill="#c9d1d9" font-family="{MONO}" font-size="12" '
             f'textLength="{full:.1f}" lengthAdjust="spacingAndGlyphs" xml:space="preserve">'
             f'<tspan fill="#484f58">{prompt.replace(">", "&gt;")}</tspan>{TAGLINE}</text></g>')
    o.append(f'<g><animate attributeName="opacity" values="0;1;0" keyTimes="0;{tag_start / LOOP:.4f};{wipe / LOOP:.4f}" calcMode="discrete" {rep}/>'
             f'<rect class="cursor" x="{40 + full:.1f}" y="152" width="7" height="13" fill="#c9d1d9" opacity=".8">'
             f'{steps("x", [(t, 40 + v) for t, v in [(tag_start, len(prompt) * cw)] + tag_w], 40)}</rect></g>')

    o.append(keyboard(486, 44, presses(name_keys + tag_keys)))

    o.append('</g></svg>')
    with open(os.path.join(ASSETS, 'header.svg'), 'w') as f:
        f.write(''.join(o))


ICONS = {
    'web': '<circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/><path d="M2 12h20"/>',
    'linkedin': '<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"/><rect width="4" height="12" x="2" y="9"/><circle cx="4" cy="4" r="2"/>',
    'papersetter': '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M10 9H8"/><path d="M16 13H8"/><path d="M16 17H8"/>',
    'email': '<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
}


def pill(key, label):
    cw = 7.8  # monospace advance at 13px
    w = round(14 + 16 + 9 + len(label) * cw + 16)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 34" width="{w}" height="34">'
           f'<rect width="{w}" height="34" rx="17" fill="#161b22"/>'
           f'<g transform="translate(14 9) scale(.6667)" fill="none" stroke="#9198a1" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">{ICONS[key]}</g>'
           f'<text x="39" y="21.5" fill="#e6edf3" font-family="{MONO}" font-size="13" '
           f'textLength="{len(label) * cw:.1f}" lengthAdjust="spacingAndGlyphs">{label}</text></svg>')
    with open(os.path.join(ASSETS, f'link-{key}.svg'), 'w') as f:
        f.write(svg)


if __name__ == '__main__':
    header()
    for key, label in (('web', 'chethin.me'), ('papersetter', 'PaperSetter'), ('linkedin', 'LinkedIn'), ('email', 'Email')):
        pill(key, label)
    print('wrote assets/header.svg and link pills')
