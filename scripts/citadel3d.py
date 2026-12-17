"""A small 3D model of the citadel, projected to SVG polygons.

The citadel is an oval mound with a continuous ring of house fronts on its rim,
a gate in the south face, dense roofs inside and a minaret. The model is built
in metres, seen from the south-west and a little above, lit by the low western
sun (light theme) or by floodlights at the foot of the walls (dark theme), and
drawn back to front. No libraries: a camera, a projection and painter's order.
"""
import math
import random


def _sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def _dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def _cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _norm(a):
    n = math.sqrt(_dot(a, a)) or 1
    return (a[0] / n, a[1] / n, a[2] / n)


def _hex(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _mix(a, b, t):
    a, b = _hex(a), _hex(b)
    return "#" + "".join(f"{round(a[i] + (b[i] - a[i]) * t):02X}" for i in range(3))


# Real proportions, in metres: the plateau is about 430 by 340 m and stands
# about 28 m above the plain; the houses on the rim are 11 to 15 m tall.
# Heights are drawn half as tall again as life, as the eye reads them from the plain.
A, B, HM = 215.0, 170.0, 40.0
SLOPE = 46.0
DEPTH = 15.0


class Citadel:
    def __init__(self, theme, box, mix_to):
        """box = (x0, x1, bottom): the drawing is fitted to this width and sits on bottom.
        mix_to is the card colour that distance fades into."""
        self.dark = theme == "dark"
        self.area, self.mix_to = box, mix_to
        self.rnd = random.Random(1966)
        cam = (-300.0, -720.0, 84.0)
        tgt = (-10.0, 0.0, 34.0)
        f = _norm(_sub(tgt, cam))
        r = _norm(_cross(f, (0, 0, 1)))
        u = _cross(r, f)
        self.cam, self.f, self.r, self.u = cam, f, r, u
        self.items = []          # (depth, svg)
        self.base = []           # drawn first: mound and plateau
        if self.dark:
            self.pal = dict(wall_lo="#5A4630", wall_hi="#D7B072", top="#4A3B2A", inner="#3A2F22",
                            mound_lo="#1E1B17", mound_hi="#3A3329", plateau="#2C2620",
                            win="#2A2118", lit="#FFD98A", deep="#120F0B", pole="#8C8F9A")
            self.light = None
        else:
            self.pal = dict(wall_lo="#A48960", wall_hi="#F2E4C8", top="#E4D3B2", inner="#C9B28A",
                            mound_lo="#B79D74", mound_hi="#DCC7A2", plateau="#D3BD96",
                            win="#8A7050", lit="#8A7050", deep="#5A4632", pole="#7D7466")
            self.light = _norm((-.62, -.48, .62))      # the low western sun
        self.scale, self.ox, self.oy = 1.0, 0.0, 0.0

    # --- camera -----------------------------------------------------------
    def raw(self, p):
        d = _sub(p, self.cam)
        z = _dot(d, self.f)
        return (_dot(d, self.r) / z, -_dot(d, self.u) / z, z)

    def fit(self):
        """Fit the plain-level footprint and the top of the minaret into the box."""
        pts = [self.raw(((A + SLOPE) * math.cos(t), (B + SLOPE) * math.sin(t), 0))
               for t in [k * math.pi / 32 for k in range(64)]]
        x0, x1, bottom = self.area
        lo, hi = min(p[0] for p in pts), max(p[0] for p in pts)
        self.scale = (x1 - x0) / (hi - lo)
        self.ox = x0 - lo * self.scale
        front = max(p[1] for p in pts)
        self.oy = bottom - front * self.scale

    def P(self, p):
        x, y, z = self.raw(p)
        return (self.ox + x * self.scale, self.oy + y * self.scale, z)

    def depth(self, pts):
        return sum(_dot(_sub(p, self.cam), self.f) for p in pts) / len(pts)

    def poly(self, pts, fill, extra=""):
        s = " ".join(f"{x:.1f},{y:.1f}" for x, y, _ in (self.P(p) for p in pts))
        return f'<polygon points="{s}" fill="{fill}" stroke="{fill}" stroke-width=".5" stroke-linejoin="round"{extra}/>'

    def visible(self, pts, n):
        return _dot(n, _sub(self.cam, pts[0])) > 0

    # --- light ------------------------------------------------------------
    def shade(self, n, lo, hi, d=None, top=False):
        if self.light:
            k = .22 + .78 * max(0.0, _dot(n, self.light))
        elif top:
            k = .12
        else:
            # floodlights at the foot of each wall: faces turned to the viewer glow
            v = _norm((self.cam[0], self.cam[1], 0))
            k = .25 + .75 * max(0.0, -_dot(n, (-v[0], -v[1], 0)))
        c = _mix(lo, hi, k)
        if d is not None:                       # a little air between near and far
            near, far = 560, 1100
            t = min(1, max(0, (d - near) / (far - near)))
            c = _mix(c, self.mix_to, .32 * t)
        return c

    # --- model ------------------------------------------------------------
    @staticmethod
    def rim(t, inset=0.0, z=HM, grow=0.0):
        a, b = A + grow - inset, B + grow - inset
        return (a * math.cos(t), b * math.sin(t), z)

    @staticmethod
    def out_n(t):
        return _norm((math.cos(t) / A, math.sin(t) / B, 0))

    def mound(self):
        pal, n = self.pal, 96
        for k in range(n):
            t0, t1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            a, b = self.rim(t0), self.rim(t1)
            c, d = self.rim(t1, z=0, grow=SLOPE), self.rim(t0, z=0, grow=SLOPE)
            nrm = _norm(_cross(_sub(b, a), _sub(d, a)))
            nrm = nrm if nrm[2] > 0 else tuple(-v for v in nrm)
            if not self.visible([a, b, c, d], nrm):
                continue
            jitter = self.rnd.uniform(-.06, .06)
            col = self.shade(nrm, pal["mound_lo"], pal["mound_hi"], self.depth([a, b, c, d]))
            col = _mix(col, "#000000" if jitter < 0 else "#FFFFFF", abs(jitter) * (.5 if self.dark else .6))
            self.base.append(self.poly([a, b, c, d], col))
        # gullies run down the slope; a few soft terraces cross it
        lines = []
        for k in range(36):
            t = self.rnd.uniform(-math.pi * .98, -math.pi * .02) if k < 30 else self.rnd.uniform(math.pi * .9, math.pi * 1.1)
            f0, f1 = self.rnd.uniform(.05, .3), self.rnd.uniform(.45, .9)
            p0 = self.P(self.rim(t, z=HM * (1 - f0), grow=SLOPE * f0))
            p1 = self.P(self.rim(t + self.rnd.uniform(-.004, .004), z=HM * (1 - f1), grow=SLOPE * f1))
            lines.append(f"M{p0[0]:.1f} {p0[1]:.1f}L{p1[0]:.1f} {p1[1]:.1f}")
        for f in (.35, .7):
            pts = [self.P(self.rim(t, z=HM * (1 - f), grow=SLOPE * f)) for t in
                   [-math.pi * .97 + k * math.pi * .94 / 40 for k in range(41)]]
            lines.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y, _ in pts))
        self.base.append(f'<path d="{"".join(lines)}" stroke="{pal["mound_lo"]}" stroke-width=".7" fill="none" opacity=".4"/>')
        # the plateau, seen from a little above
        top = [self.rim(2 * math.pi * k / 96) for k in range(96)]
        self.base.append(self.poly(top, pal["plateau"]))

    def box(self, corners_bottom, h, kind="house", windows=None):
        """A prism standing on a quad footprint (4 points, counter-clockwise from above)."""
        pal = self.pal
        bot = corners_bottom
        top = [(x, y, z + h) for x, y, z in bot]
        faces = []
        for i in range(4):
            a, b = bot[i], bot[(i + 1) % 4]
            q = [a, b, top[(i + 1) % 4], top[i]]
            nrm = _norm(_cross(_sub(b, a), (0, 0, 1)))
            if self.visible(q, nrm):
                faces.append((q, nrm, i))
        out = []
        for q, nrm, i in faces:
            d = self.depth(q)
            outer = kind != "inner" and i == 0
            lo, hi = (pal["wall_lo"], pal["wall_hi"]) if outer or kind == "inner" else (pal["wall_lo"], pal["wall_hi"])
            col = self.shade(nrm, lo, hi, d)
            if kind == "inner" and self.dark:
                col = _mix(col, pal["inner"], .55)
            out.append(self.poly(q, col))
            if self.dark and kind != "inner":
                out.append(self.poly(q, "url(#nightfade)").replace(f'stroke="url(#nightfade)" stroke-width=".5"', 'stroke="none"'))
            if outer and windows:
                out.append(windows(q, d))
            # the drip line under the parapet
            if outer or kind == "inner":
                out.append(self.line_on(q, .93, _mix(col, "#000000", .18), .7))
        nt = (0, 0, 1)
        if self.visible(top, nt):
            out.append(self.poly(top, self.shade(nt, self.pal["top"], self.pal["top"], self.depth(top), top=True)))
        self.items.append((self.depth(bot + top), "".join(out)))

    # --- details drawn on a face --------------------------------------------
    def on(self, q, u, v):
        """A point on face q at (u along, v up), both 0..1."""
        a, b, c, d = q
        bottom = tuple(a[k] + (b[k] - a[k]) * u for k in range(3))
        top = tuple(d[k] + (c[k] - d[k]) * u for k in range(3))
        return tuple(bottom[k] + (top[k] - bottom[k]) * v for k in range(3))

    def line_on(self, q, v, col, w):
        p0, p1 = self.P(self.on(q, 0, v)), self.P(self.on(q, 1, v))
        return f'<path d="M{p0[0]:.1f} {p0[1]:.1f}L{p1[0]:.1f} {p1[1]:.1f}" stroke="{col}" stroke-width="{w}"/>'

    def opening(self, q, u0, u1, v0, v1, fill, arch=0.0):
        """A window or door on face q; arch > 0 adds a pointed arch of that share of the height."""
        pts = [self.on(q, u0, v0), self.on(q, u1, v0)]
        if arch:
            vs = v1 - (v1 - v0) * arch
            um = (u0 + u1) / 2
            pts += [self.on(q, u1, vs)]
            for s in (.35, .7):
                pts.append(self.on(q, u1 - (u1 - um) * s, vs + (v1 - vs) * (s ** .6)))
            pts.append(self.on(q, um, v1))
            for s in (.7, .35):
                pts.append(self.on(q, u0 + (um - u0) * s, vs + (v1 - vs) * (s ** .6)))
            pts += [self.on(q, u0, vs)]
        else:
            pts += [self.on(q, u1, v1), self.on(q, u0, v1)]
        s = " ".join(f"{x:.1f},{y:.1f}" for x, y, _ in (self.P(p) for p in pts))
        return f'<polygon points="{s}" fill="{fill}"/>'

    # --- the whole citadel ---------------------------------------------------
    def build(self):
        self.fit()
        self.mound()
        rnd, pal = self.rnd, self.pal
        south = -math.pi / 2
        # the gate complex spans this arc of the south face
        g0, g1 = south - .16, south + .2
        ts, t = [], g1
        while t < g0 + 2 * math.pi - .02:
            ts.append(t)
            t += rnd.uniform(.11, .2)
        ts.append(g0 + 2 * math.pi)
        for i in range(len(ts) - 1):
            t0, t1 = ts[i], ts[i + 1]
            h = rnd.uniform(19, 25)
            near_gate = i < 2 or i > len(ts) - 4
            style = "slits" if near_gate else rnd.choice(("plain", "plain", "squares", "slits", "plain"))
            foot = [self.rim(t0), self.rim(t1), self.rim(t1, DEPTH), self.rim(t0, DEPTH)]
            self.box(foot, h, windows=self.windows(style))
        self.gate(g0, g1)
        self.inside()
        self.minaret()
        return self

    def windows(self, style):
        rnd, pal = self.rnd, self.pal
        seed = rnd.random()

        def draw(q, d):
            out = []
            width = math.dist(q[0][:2], q[1][:2])
            r = random.Random(seed)
            if style == "slits":
                n = max(3, int(width // 6))
                for k in range(n):
                    u = (k + .5) / n
                    out.append(self.opening(q, u - .012, u + .012, .66, .84, pal["win"], arch=.3))
            elif style == "squares":
                n = max(3, int(width // 7))
                for v in (.36, .62):
                    for k in range(n):
                        if r.random() < .7:
                            lit = self.dark and r.random() < .3
                            u = (k + .5) / n
                            out.append(self.opening(q, u - .016, u + .016, v, v + .1, pal["lit"] if lit else pal["win"]))
            return "".join(out)
        return draw

    def gate(self, g0, g1):
        """Square tower, the bay with its timber balcony and pointed arch, and the
        tall house of seven arched windows."""
        pal = self.pal
        span = g1 - g0
        cuts = [g0, g0 + span * .22, g0 + span * .48, g1]
        heights = [35, 28, 38]
        for k in range(3):
            t0, t1 = cuts[k], cuts[k + 1]
            # the gate stands slightly proud of the rim
            foot = [self.rim(t0, grow=1.5), self.rim(t1, grow=1.5), self.rim(t1, DEPTH), self.rim(t0, DEPTH)]

            def win(q, d, k=k):
                out = []
                if k == 0:     # tower: one arched window high up
                    out.append(self.opening(q, .42, .58, .72, .86, pal["win"], arch=.4))
                elif k == 1:   # bay: balcony recess, its posts, and the arch below
                    out.append(self.opening(q, .1, .9, .6, .84, pal["deep"]))
                    for u in (.36, .64):
                        out.append(self.opening(q, u - .025, u + .025, .6, .84, pal["wall_hi"]))
                    out.append(self.opening(q, .08, .92, .84, .88, pal["wall_lo"]))
                    out.append(self.opening(q, .24, .76, 0, .5, _mix(pal["wall_hi"], "#FFFFFF", .2), arch=.35))
                    out.append(self.opening(q, .29, .71, 0, .46, pal["deep"], arch=.35))
                else:          # the house of seven arches over rows of small windows
                    for j in range(7):
                        u = .08 + .84 * (j + .5) / 7
                        lit = self.dark and j in (1, 4, 5)
                        out.append(self.opening(q, u - .028, u + .028, .76, .9, pal["lit"] if lit else pal["win"], arch=.4))
                    for v in (.22, .4, .58):
                        for j in range(6):
                            u = .1 + .8 * (j + .5) / 6
                            lit = self.dark and (j + int(v * 10)) % 4 == 0
                            out.append(self.opening(q, u - .02, u + .02, v, v + .07, pal["lit"] if lit else pal["win"]))
                    out.append(self.line_on(q, .7, pal["wall_lo"], .7))
                return "".join(out)
            self.box(foot, heights[k], windows=win)
        # the stair climbing the slope to the arch
        t = cuts[1] + (cuts[2] - cuts[1]) / 2
        w = .028
        a, b = self.rim(t - w, grow=1.5), self.rim(t + w, grow=1.5)
        c, d = self.rim(t + w * 2.2, z=0, grow=SLOPE), self.rim(t - w * 2.2, z=0, grow=SLOPE)
        self.base.append(self.poly([a, b, c, d], _mix(pal["mound_hi"], "#FFFFFF", .12 if not self.dark else .04)))
        steps = []
        for s in range(1, 14):
            f = s / 14
            p0 = self.P(tuple(a[i] + (d[i] - a[i]) * f for i in range(3)))
            p1 = self.P(tuple(b[i] + (c[i] - b[i]) * f for i in range(3)))
            steps.append(f"M{p0[0]:.1f} {p0[1]:.1f}L{p1[0]:.1f} {p1[1]:.1f}")
        self.base.append(f'<path d="{"".join(steps)}" stroke="{pal["mound_lo"]}" stroke-width=".7"/>')
        # Flag Day: the giant flag spread down the slope beside the stair
        self.draped_flag(g0 - .42, g0 - .08, .06, .78)
        # the flag pole stands just inside the gate
        self.pole_foot = self.rim(t, inset=DEPTH + 4)
        self.pole_top = (self.pole_foot[0], self.pole_foot[1], HM + 64)
        self.items.append((self.depth([self.pole_foot]), self.pole()))


    def slope_point(self, t, f):
        """A point on the mound's face: t around the rim, f from the rim (0) to the plain (1)."""
        return self.rim(t, z=HM * (1 - f), grow=SLOPE * f)

    def draped_flag(self, t0, t1, f0, f1, n=64):
        """The giant flag spread down the slope on Flag Day. The cloth is cut into
        strips across its length; each strip is mapped onto the slope with its own
        affine transform, and a shadow rolls along the strips like wind under cloth."""
        fid, W_ = "drape", 1.5
        rays = []
        cx_, cy_, R, r_ = W_ / 2, .5, .27, .15
        for k in range(21):
            a = -math.pi / 2 + 2 * math.pi * k / 21
            da = math.pi / 21 * .55
            rays.append(f"M{cx_ + r_ * .9 * math.cos(a - da):.4f} {cy_ + r_ * .9 * math.sin(a - da):.4f}"
                        f"L{cx_ + R * math.cos(a):.4f} {cy_ + R * math.sin(a):.4f}"
                        f"L{cx_ + r_ * .9 * math.cos(a + da):.4f} {cy_ + r_ * .9 * math.sin(a + da):.4f}Z")
        dim = (lambda c: _mix(c, "#0B0D14", .45)) if self.dark else (lambda c: c)
        red, white, green, gold = dim("#ED2024"), dim("#FFFFFF"), dim("#278E43"), dim("#FEBD11")
        defs = [f'<g id="{fid}"><rect width="{W_}" height=".3334" fill="{red}"/><rect y=".3333" width="{W_}" height=".3334" fill="{white}"/>'
                f'<rect y=".6666" width="{W_}" height=".3334" fill="{green}"/><path d="{"".join(rays)}" fill="{gold}"/>'
                f'<circle cx="{cx_}" cy="{cy_}" r="{r_}" fill="{gold}"/></g>']
        out, css = [], []
        dx = W_ / n
        for i in range(n):
            u = i * dx
            # this strip's corners on the slope (the red edge lies uphill, by the wall)
            ta, tb = t0 + (t1 - t0) * u / W_, t0 + (t1 - t0) * (u + dx) / W_
            o, x1, y1 = self.P(self.slope_point(ta, f0)), self.P(self.slope_point(tb, f0)), self.P(self.slope_point(ta, f1))
            ax, ay = (x1[0] - o[0]) / dx, (x1[1] - o[1]) / dx
            cx2, cy2 = y1[0] - o[0], y1[1] - o[1]
            m = f"matrix({ax:.4f} {ay:.4f} {cx2:.4f} {cy2:.4f} {o[0] - u * ax:.3f} {o[1] - u * ay:.3f})"
            cid = f"dr{i}"
            defs.append(f'<clipPath id="{cid}"><rect x="{u - .012:.4f}" y="0" width="{dx + .024:.4f}" height="1"/></clipPath>')
            delay = -(20 - i * .05)
            css.append(f".dw{i}{{animation:dw{i} 1.7s cubic-bezier(.45,0,.55,1) {delay:.2f}s infinite alternate}}"
                       f"@keyframes dw{i}{{from{{opacity:0}}to{{opacity:.15}}}}"
                       f".dl{i}{{animation:dl{i} 1.7s cubic-bezier(.45,0,.55,1) {delay - .85:.2f}s infinite alternate}}"
                       f"@keyframes dl{i}{{from{{opacity:0}}to{{opacity:.11}}}}")
            out.append(f'<g transform="{m}" clip-path="url(#{cid})"><use href="#{fid}"/>'
                       f'<rect class="dw{i}" x="{u:.4f}" width="{dx:.4f}" height="1" fill="#000" opacity="0"/>'
                       f'<rect class="dl{i}" x="{u:.4f}" width="{dx:.4f}" height="1" fill="#FFF" opacity="0"/></g>')
        self.flag_css = "".join(css)
        self.base.append(f'<defs>{"".join(defs)}</defs>' + "".join(out))

    def pole(self):
        p0, p1 = self.P(self.pole_foot), self.P(self.pole_top)
        return (f'<path d="M{p0[0]:.1f} {p0[1]:.1f}L{p1[0]:.1f} {p1[1]:.1f}" stroke="{self.pal["pole"]}" stroke-width="1.5"/>'
                f'<circle cx="{p1[0]:.1f}" cy="{p1[1] - 1.5:.1f}" r="1.5" fill="{self.pal["pole"]}"/>')

    def inside(self):
        """The packed houses of the old quarter, seen over the wall."""
        rnd = self.rnd
        for _ in range(170):
            x, y = rnd.uniform(-A, A), rnd.uniform(-B, B)
            if (x / (A - DEPTH - 14)) ** 2 + (y / (B - DEPTH - 14)) ** 2 > 1:
                continue
            w, d = rnd.uniform(14, 26), rnd.uniform(12, 22)
            a = rnd.uniform(-.15, .15)
            ca, sa = math.cos(a), math.sin(a)
            pts = [(x + ca * dx - sa * dy, y + sa * dx + ca * dy, HM) for dx, dy in
                   ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
            self.box(pts, rnd.uniform(8, 13), kind="inner")

    def minaret(self):
        """The Grand Mosque's dome and minaret, rising over the roofs."""
        pal = self.pal
        mx, my = -40.0, 30.0
        base, top_z, r = HM, HM + 56, 3.2
        p0, p1 = self.P((mx, my, base + 6)), self.P((mx, my, top_z))
        w0 = r * self.scale / p0[2]
        w1 = w0 * .8
        col = self.shade((-.7, -.7, 0), pal["wall_lo"], pal["wall_hi"], p0[2])
        hi = _mix(col, "#FFFFFF", .15)
        s = (f'<polygon points="{p0[0] - w0:.1f},{p0[1]:.1f} {p0[0] + w0:.1f},{p0[1]:.1f} {p1[0] + w1:.1f},{p1[1]:.1f} {p1[0] - w1:.1f},{p1[1]:.1f}" fill="{col}"/>'
             f'<rect x="{p1[0] - w1 * 1.7:.1f}" y="{p1[1] + 3:.1f}" width="{w1 * 3.4:.1f}" height="1.6" fill="{hi}"/>'
             f'<path d="M{p1[0] - w1 * 1.1:.1f} {p1[1]:.1f}Q{p1[0]:.1f} {p1[1] - w1 * 5:.1f} {p1[0] + w1 * 1.1:.1f} {p1[1]:.1f}Z" fill="{hi}"/>')
        # the dome beside it
        dc = self.P((mx + 14, my + 4, HM + 9))
        dr = 9 * self.scale / dc[2]
        dome = (f'<path d="M{dc[0] - dr:.1f} {dc[1]:.1f}A{dr:.1f} {dr * .9:.1f} 0 0 1 {dc[0] + dr:.1f} {dc[1]:.1f}Z" fill="{_mix(col, "#FFFFFF", .08)}"/>')
        self.items.append((self.depth([(mx, my, HM)]) + 1, dome + s))

    def svg(self):
        self.items.sort(key=lambda it: -it[0])
        fade = ('<defs><linearGradient id="nightfade" x1="0" y1="1" x2="0" y2="0"><stop offset=".25" stop-color="#000" stop-opacity="0"/>'
                '<stop offset="1" stop-color="#000" stop-opacity=".32"/></linearGradient></defs>') if self.dark else ""
        return fade + "".join(self.base) + "".join(s for _, s in self.items)

    def flag_anchor(self):
        """Where the flag hangs, and its size in px."""
        p0, p1 = self.P(self.pole_foot), self.P(self.pole_top)
        length = p0[1] - p1[1]
        return p1[0], p1[1], length
