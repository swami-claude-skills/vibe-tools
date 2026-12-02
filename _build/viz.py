"""viz.py — diagrams for the Vector & Bitmap Graphic Finder (SVG images, embedded as base64).

Each diagram is written once here as data, so an edit updates the picture, its Key and its caption together.
figure(...) returns the vibe-dashboard `.subsec[data-tag=diagram]` markup with a colour Key and caption."""
import base64, html

BG, BORDER, TEXT, DIM, MUTE = '#141418', '#26262e', '#e8e8ec', '#9aa0aa', '#6a6f78'
CYAN, GREEN, YELLOW, ORANGE, PINK, MAGENTA, VIOLET, BLUE = ('#38dafa', '#38fa79', '#dafa38', '#fa9938',
                                                          '#fa3899', '#ea38fa', '#7938fa', '#3879fa')
MONO = "JetBrains Mono, DejaVu Sans Mono, Menlo, monospace"
SANS = "DM Sans, Helvetica Neue, Arial, sans-serif"
e = lambda s: html.escape(str(s), quote=True)


def _alpha(hexc, a=0.10):
    r, g, b = (int(hexc[i:i + 2], 16) for i in (1, 3, 5))
    return f'rgba({r},{g},{b},{a})'


class SVG:
    def __init__(self, w, h):
        self.w, self.h, self.out = w, h, []

    def box(self, x, y, w, h, c, title, notes=(), dashed=False, num=None, tsize=13, nsize=11.5, corner=False):
        d = ' stroke-dasharray="6 4"' if dashed else ''
        self.out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{_alpha(c)}" stroke="{c}" stroke-width="1.6"{d}/>')
        if corner:   # container box: title in the top-left corner, contents drawn separately
            self.out.append(f'<text x="{x + 16}" y="{y + 22}" text-anchor="start" font-family="{MONO}" font-size="{tsize}" font-weight="700" fill="{TEXT}">{e(title)}</text>')
            return
        lines = [title] if isinstance(title, str) else list(title)
        n = len(lines) + len(notes)
        lh_t, lh_n = tsize + 5, nsize + 4
        total = len(lines) * lh_t + len(notes) * lh_n
        ty = y + (h - total) / 2 + tsize - 1
        label = (f'{num} · ' if num else '')
        for i, t in enumerate(lines):
            self.out.append(f'<text x="{x + w / 2}" y="{ty}" text-anchor="middle" font-family="{MONO}" font-size="{tsize}" font-weight="700" fill="{TEXT}">{e((label if i == 0 else "") + t)}</text>')
            ty += lh_t
        for t in notes:
            self.out.append(f'<text x="{x + w / 2}" y="{ty}" text-anchor="middle" font-family="{SANS}" font-size="{nsize}" fill="{DIM}">{e(t)}</text>')
            ty += lh_n

    def arrow(self, pts, c=DIM, dashed=False):
        d = ' stroke-dasharray="6 4"' if dashed else ''
        mid = 'a' + c[1:]
        p = ' '.join(f'{x},{y}' for x, y in pts)
        self.out.append(f'<polyline points="{p}" fill="none" stroke="{c}" stroke-width="1.6"{d} marker-end="url(#{mid})"/>')

    def text(self, x, y, s, c=DIM, size=11.5, anchor='middle', font=SANS, weight=400):
        self.out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{c}">{e(s)}</text>')

    def raw(self, s):
        self.out.append(s)

    def render(self):
        cols = {CYAN, GREEN, YELLOW, ORANGE, PINK, MAGENTA, VIOLET, BLUE, DIM, MUTE}
        marks = ''.join(f'<marker id="a{c[1:]}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>' for c in cols)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}">'
                f'<defs>{marks}</defs><rect x="0.5" y="0.5" width="{self.w - 1}" height="{self.h - 1}" rx="12" fill="{BG}" stroke="{BORDER}"/>'
                + ''.join(self.out) + '</svg>')


def figure(svg, desc, tip, alt, caption, legend):
    b64 = base64.b64encode(svg.render().encode()).decode()
    lg = ''
    for item in legend:
        if item[0] in ('solid', 'dashed'):
            style, label, col = item
            cls = ' lg-dashed' if style == 'dashed' else ''
            lg += f'<span class="lg"><i class="lg-line{cls}" style="--c:{col}"></i>{e(label)}</span>'
        else:
            col, label = item
            lg += f'<span class="lg"><i class="lg-sw" style="--c:{col}"></i>{e(label)}</span>'
    return (f'      <div class="subsec" data-tag="diagram" data-desc="{e(desc)}" data-mm-tip="{e(tip)}"><figure class="viz">'
            f'<div class="viz-scroll"><img src="data:image/svg+xml;base64,{b64}" alt="{e(alt)}" style="max-width:{svg.w}px"></div>'
            f'<div class="viz-legend" aria-label="Colour key"><span class="lg-title">Key</span>{lg}</div>'
            f'<figcaption>{caption}</figcaption></figure></div>')


# ------------------------------------------------------------------ 1. how the finder works
def finder_flow():
    s = SVG(920, 430)
    s.text(460, 30, 'HOW THE FINDER WORKS', TEXT, 12, font=MONO, weight=700)
    ys = (60, 150, 240)
    for y, (t, n) in zip(ys, (('Describe It', 'words, e.g. "oak leaf"'), ('Image URL', 'a link to a picture'),
                              ('Upload Image', 'a file from your computer'))):
        s.box(24, y, 180, 64, CYAN, t, [n])
    s.box(270, 132, 190, 100, GREEN, 'Query builder', ['your words + filter terms', '(file type, style, 3D relief)'])
    for y in ys:
        s.arrow([(204, y + 32), (237, y + 32), (237, 182), (266, 182)], DIM)
    outs = [(30, 'Claude ranks sources', ['→ Results table, sortable'], GREEN, False),
            (124, 'Search engines', ['Google · Bing · Brave · DuckDuckGo'], YELLOW, True),
            (218, 'Vector repositories', ['SVGrepo · FreeSVG · Freepik'], ORANGE, True),
            (312, '3D relief sites', ['yeggi · STLFinder · ambientCG'], VIOLET, True)]
    for y, t, n, c, d in outs:
        s.box(540, y + 18, 230, 66, c, t, n, dashed=d)
        s.arrow([(460, 182), (500, 182), (500, y + 51), (536, y + 51)], DIM, dashed=d)
    s.box(800, 330, 100, 66, MAGENTA, ['Make a', 'relief'], ['Image to Relief'])
    s.arrow([(770, 363), (796, 363)], DIM, dashed=True)
    s.text(655, 418, 'dashed = opens that site in a new tab with the same query', MUTE, 11)
    return figure(s, 'How the finder works, input to results',
                  'Three ways in (describe, link, upload), one query builder, then Claude ranks sources or the buttons hand the same query to engines, repositories, and 3D relief sites.',
                  'Flow diagram: Describe It, Image URL, and Upload Image feed a query builder, which feeds Claude-ranked results, search engines, vector repositories, and 3D relief sites; the relief row leads on to Make a relief.',
                  'Read left to right. Every input ends in the <strong>same query</strong>, so a run here and a click on any hand-off button look for the same thing. Solid arrows stay on this page; dashed arrows open another site in a new tab.',
                  [(CYAN, 'input mode'), (GREEN, 'runs on this page'), (YELLOW, 'web search engines'), (ORANGE, 'vector repositories'),
                   (VIOLET, '3D relief sites'), (MAGENTA, 'Image to Relief Generator'),
                   ('solid', 'stays on this page', DIM), ('dashed', 'opens a new tab', DIM)])


# ------------------------------------------------------------------ 2. stroke vs fill
def stroke_vs_fill():
    s = SVG(860, 300)
    s.text(430, 30, 'STROKE vs FILL — WHAT CAD RECEIVES', TEXT, 12, font=MONO, weight=700)
    # left: stroked leaf outline (open)
    s.box(24, 50, 390, 230, PINK, 'Stroke (outline only)', [], tsize=12, corner=True)
    s.raw(f'<path d="M110,235 C110,150 170,105 250,95 C245,170 200,225 130,240" fill="none" stroke="{PINK}" stroke-width="3" stroke-linecap="round"/>')
    s.raw(f'<circle cx="130" cy="240" r="4" fill="{PINK}"/><circle cx="110" cy="235" r="4" fill="{PINK}"/>')
    s.text(300, 150, 'open path:', DIM, 11.5); s.text(300, 167, 'ends never meet', DIM, 11.5)
    s.text(300, 195, 'no region to', DIM, 11.5); s.text(300, 212, 'extrude', PINK, 11.5, weight=700)
    # right: filled leaf (closed) + extrusion hint
    s.box(446, 50, 390, 230, GREEN, 'Fill (closed shape)', [], tsize=12, corner=True)
    leaf = 'M520,235 C520,150 580,105 660,95 C655,170 610,225 520,235 Z'
    s.raw(f'<path d="{leaf}" transform="translate(14,-14)" fill="{_alpha(GREEN, .18)}" stroke="{GREEN}" stroke-width="1.2" stroke-dasharray="4 3"/>')
    s.raw(f'<path d="{leaf}" fill="{_alpha(GREEN, .35)}" stroke="{GREEN}" stroke-width="2.4"/>')
    s.text(740, 150, 'closed profile:', DIM, 11.5); s.text(740, 167, 'one region', DIM, 11.5)
    s.text(740, 195, 'extrudes into', DIM, 11.5); s.text(740, 212, 'a solid body', GREEN, 11.5, weight=700)
    return figure(s, 'Stroke vs fill, side by side',
                  'A stroked outline imports as an open path with nothing to extrude; a filled shape imports as a closed profile that becomes a solid.',
                  'Two leaf shapes: on the left a stroked outline whose ends do not meet, marked "no region to extrude"; on the right a filled leaf with a dashed copy behind it showing the extrusion into a solid body.',
                  'The same leaf drawn two ways. Before you download, check whether the shapes are <strong>filled</strong>; a stroked file needs stroke-to-fill in Inkscape or Illustrator before it will extrude.',
                  [(PINK, 'imports as an open path (rework needed)'), (GREEN, 'imports as a closed profile (ready to extrude)')])


# ------------------------------------------------------------------ 3. which file to grab
def which_file():
    s = SVG(900, 400)
    s.text(450, 30, 'WHICH FILE SHOULD I GRAB?', TEXT, 12, font=MONO, weight=700)
    s.box(330, 48, 240, 56, CYAN, 'What are you making?', [])
    s.box(40, 150, 240, 66, CYAN, 'Flat profile', ['cut, extrude, inlay, sign'])
    s.box(620, 150, 240, 66, CYAN, '3D relief', ['carve, engrave, lithophane'])
    s.arrow([(400, 104), (400, 126), (160, 126), (160, 146)])
    s.arrow([(500, 104), (500, 126), (740, 126), (740, 146)])
    s.box(24, 270, 170, 76, GREEN, 'SVG or DXF', ['closed fills, few nodes', '→ straight into CAD'])
    s.box(214, 270, 200, 76, YELLOW, 'Only a bitmap?', ['PNG, flat colors, >1000 px', '→ trace it first'])
    s.arrow([(120, 216), (110, 266)])
    s.arrow([(200, 216), (290, 266)], DIM, dashed=True)
    s.box(500, 270, 190, 76, YELLOW, 'Heightmap image', ['16-bit PNG, TIFF, EXR', '→ Aspire, Carveco, slicer'])
    s.box(708, 270, 170, 76, ORANGE, 'Relief model', ['STL or OBJ mesh', '→ Fusion, slicer'])
    s.arrow([(700, 216), (600, 266)])
    s.arrow([(780, 216), (790, 266)], DIM, dashed=True)
    s.text(450, 380, 'dashed = fallback when the first choice can\'t be found', MUTE, 11)
    return figure(s, 'Which file to grab, by what you are making',
                  'Flat profiles want a filled SVG or DXF, or a clean PNG to trace; reliefs want a 16-bit heightmap image, or a ready-made STL.',
                  'Decision tree: flat profile leads to SVG or DXF, with a clean bitmap to trace as the fallback; 3D relief leads to a heightmap image, with a relief STL or OBJ model as the alternative.',
                  'Start at the top and follow what you are making. Solid arrows are the first choice; dashed arrows are the fallback. Each format is described in the tables below.',
                  [(CYAN, 'your goal'), (GREEN, 'ready for CAD as is'), (YELLOW, 'image you prepare first'), (ORANGE, 'ready-made mesh'),
                   ('solid', 'first choice', DIM), ('dashed', 'fallback', DIM)])


# ------------------------------------------------------------------ 4. heightmap → relief
def heightmap_profile():
    s = SVG(880, 330)
    s.text(440, 30, 'BRIGHTNESS BECOMES HEIGHT', TEXT, 12, font=MONO, weight=700)
    s.raw('<defs><linearGradient id="hg" x1="0" x2="1"><stop offset="0" stop-color="#000"/><stop offset=".45" stop-color="#fff"/>'
          '<stop offset=".7" stop-color="#777"/><stop offset="1" stop-color="#000"/></linearGradient></defs>')
    s.box(24, 50, 832, 110, YELLOW, 'Heightmap (grayscale image)', [], tsize=12, corner=True)
    s.raw(f'<rect x="60" y="90" width="760" height="50" rx="4" fill="url(#hg)" stroke="{BORDER}"/>')
    s.text(60, 154, 'black = low', DIM, 11, 'start'); s.text(402, 154, 'white = high', DIM, 11); s.text(820, 154, 'black = low', DIM, 11, 'end')
    s.arrow([(440, 166), (440, 186)], DIM)
    s.box(24, 190, 832, 124, GREEN, 'Carved or printed relief (side view)', [], tsize=12, corner=True)
    s.raw(f'<path d="M60,300 C200,300 300,232 402,228 C480,226 520,262 592,262 C680,262 760,300 820,300 L820,304 L60,304 Z" '
          f'fill="{_alpha(GREEN, .30)}" stroke="{GREEN}" stroke-width="2"/>')
    s.raw(f'<line x1="836" y1="228" x2="836" y2="300" stroke="{ORANGE}" stroke-width="1.6" marker-end="url(#a{ORANGE[1:]})" marker-start="url(#a{ORANGE[1:]})"/>')
    s.text(842, 268, 'Z', ORANGE, 11, 'start', MONO, 700)
    return figure(s, 'How a heightmap becomes a relief',
                  'Each pixel\'s brightness sets the height at that spot; the software\'s maximum depth scales white to the top of the stock.',
                  'A grayscale strip, black at both ends and white near the middle, above a side view of the relief it makes: low at the black ends, highest under the white.',
                  'Top: a strip of the heightmap. Bottom: the relief cut from it. The <strong>maximum-depth</strong> setting (Z) decides how tall pure white is; the image width sets the part width.',
                  [(YELLOW, 'the image you find'), (GREEN, 'the 3D result'), (ORANGE, 'maximum depth (Z) set in the software')])


# ------------------------------------------------------------------ 5. where a heightmap goes
def relief_routes():
    s = SVG(900, 300)
    s.text(450, 30, 'WHERE A HEIGHTMAP GOES', TEXT, 12, font=MONO, weight=700)
    s.box(24, 110, 180, 70, YELLOW, 'Heightmap', ['16-bit PNG, TIFF, EXR'])
    s.box(290, 52, 220, 62, GREEN, 'Vectric Aspire / Carveco', ['import the image directly'], tsize=12)
    s.box(290, 176, 220, 62, MAGENTA, 'Image to Relief Generator', ['turns it into an STL'], tsize=12)
    s.box(600, 140, 270, 62, GREEN, 'Autodesk Fusion', ['insert the mesh, then CAM'], tsize=12)
    s.box(600, 222, 270, 62, GREEN, 'Slicer (3D printing)', ['lithophane or relief print'], tsize=12)
    s.box(600, 52, 270, 62, CYAN, 'CNC router / laser', ['3D carving or engraving'], tsize=12)
    s.arrow([(204, 130), (245, 130), (245, 83), (286, 83)])
    s.arrow([(204, 160), (245, 160), (245, 207), (286, 207)])
    s.arrow([(510, 83), (596, 83)])
    s.arrow([(510, 200), (555, 200), (555, 171), (596, 171)])
    s.arrow([(510, 214), (555, 214), (555, 253), (596, 253)])
    s.arrow([(114, 180), (114, 272), (596, 272)], DIM, dashed=True)
    s.text(340, 290, 'dashed: some slicers open the image directly', MUTE, 11)
    return figure(s, 'Where a heightmap goes',
                  'Aspire and Carveco take the image itself; Fusion needs an STL first (the Image to Relief Generator makes one); a slicer can use either.',
                  'Flow diagram: a heightmap goes straight into Vectric Aspire or Carveco and on to the CNC router or laser; or through the Image to Relief Generator into an STL for Autodesk Fusion or a slicer; a dashed path shows some slicers opening the image directly.',
                  'Pick the row for your software. Solid arrows are the usual route; the dashed arrow is the shortcut some slicers offer for lithophanes.',
                  [(YELLOW, 'the image'), (GREEN, 'software that uses it'), (MAGENTA, 'Image to Relief Generator'), (CYAN, 'machine'),
                   ('solid', 'usual route', DIM), ('dashed', 'shortcut in some slicers', DIM)])


# ------------------------------------------------------------------ 6. vectorize workflow
def vectorize_steps():
    steps = [('Find', ['biggest, cleanest', 'source'], CYAN), ('Simplify', ['flat colors or', 'black & white'], YELLOW),
             ('Trace', ['threshold or', 'color count'], ORANGE), ('Clean up', ['fewer nodes, close', 'gaps, stroke → fill'], ORANGE),
             ('Export', ['SVG (fills) or', 'DXF (polylines)'], GREEN), ('Import', ['into CAD, check', 'scale and closure'], GREEN)]
    w, gap = 132, 18
    s = SVG(24 * 2 + len(steps) * w + (len(steps) - 1) * gap, 190)
    s.text(s.w / 2, 30, 'BITMAP → VECTOR IN SIX STEPS', TEXT, 12, font=MONO, weight=700)
    for i, (t, n, c) in enumerate(steps):
        x = 24 + i * (w + gap)
        s.box(x, 56, w, 92, c, t, n, num=i + 1, tsize=12.5, nsize=11)
        if i:
            s.arrow([(x - gap, 102), (x - 3, 102)])
    s.text(s.w / 2, 176, 'step 4 is where most of the time goes', MUTE, 11)
    return figure(s, 'Vectorize workflow in six steps',
                  'Find a clean source, simplify its colors, trace, clean up, export SVG or DXF, then import and check scale.',
                  'Six boxes in a row: 1 Find, 2 Simplify, 3 Trace, 4 Clean up, 5 Export, 6 Import.',
                  'Left to right. Steps 3 and 4 happen in a tracer from the table below; step 4 (cleanup) decides whether the result is extrude-ready.',
                  [(CYAN, 'source image'), (YELLOW, 'prepare'), (ORANGE, 'in the tracer'), (GREEN, 'CAD-ready'), ('solid', 'next step', DIM)])


# ------------------------------------------------------------------ format tree (source for visuals_patch)
FORMAT_TREE = '''      <ul class="tree-src" data-desc="Every format the finder looks for, as a tree" data-mm-tip="Vector, bitmap, and 3D relief formats grouped by kind, with what each is best for." data-intro="Open a branch to see its formats; the note says what each is best for.">
        <li>Vector<span class="tnote">geometry CAD can use directly</span>
          <ul><li>SVG<span class="tnote">filled shapes → sketch profiles</span></li>
              <li>DXF<span class="tnote">lines, arcs, polylines → CAD and CAM</span></li></ul></li>
        <li>Bitmap<span class="tnote">pixels; trace before CAD</span>
          <ul><li>PNG<span class="tnote">lossless, best to trace</span></li>
              <li>JPG<span class="tnote">lossy; halos around edges</span></li>
              <li>GIF<span class="tnote">256 colors; simple icons</span></li>
              <li>WEBP<span class="tnote">modern web; convert if refused</span></li></ul></li>
        <li>3D relief<span class="tnote">for carving, engraving, and printed reliefs</span>
          <ul><li>Heightmap images<span class="tnote">brightness = height</span>
                <ul><li>16-bit PNG<span class="tnote">smooth slopes</span></li><li>TIFF<span class="tnote">16-bit, common in CG</span></li>
                    <li>EXR<span class="tnote">high precision</span></li><li>8-bit JPG<span class="tnote">shallow reliefs only</span></li></ul></li>
              <li>Relief models<span class="tnote">finished mesh</span>
                <ul><li>STL<span class="tnote">Fusion, slicers</span></li><li>OBJ<span class="tnote">same, with more tools</span></li></ul></li></ul></li>
      </ul>'''
