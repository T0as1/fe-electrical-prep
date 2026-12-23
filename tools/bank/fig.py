"""Vector figures for questions: circuits, logic gates, plots, block diagrams.

Every figure is a small SVG string built from these helpers, stored in the
question record as `figure.svg` and drawn by the app. Conventions:

* Ink is INK, accent is ACCENT; the app swaps INK for a light colour in dark
  mode, so use nothing else for strokes and text.
* Coordinates are in the figure's own view box; most circuits fit 340 × 180.
* Components are drawn on a segment from (x1, y1) to (x2, y2): leads run from
  the endpoints to the symbol in the middle. Labels sit on the perpendicular.

    f = Fig(340, 180)
    f.vsource(40, 140, 40, 40, "12 V")         # + at the start end by default
    f.wire(40, 40, 120, 40); f.resistor(120, 40, 200, 40, "4 Ω")
    ...
    svg = f.svg()
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from html import escape

INK = "#1F2933"
ACCENT = "#1F6FEB"
FONT = "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"


def _unit(x1: float, y1: float, x2: float, y2: float) -> tuple[float, float, float, float, float]:
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    return dx / L, dy / L, -dy / L, dx / L, L  # d, n (perpendicular, rotated +90°), length


def _f(v: float) -> str:
    return f"{v:.1f}".rstrip("0").rstrip(".")


def _rich(s: str, size: float) -> str:
    """Text with v_C and x^2 style subscripts and superscripts; _{ab} groups several characters."""
    chunks: list[tuple[str, str]] = []
    i = 0
    plain = ""
    while i < len(s):
        ch = s[i]
        if ch in "_^" and i + 1 < len(s):
            if s[i + 1] == "{" and "}" in s[i + 2:]:
                j = s.index("}", i + 2)
                sub, i = s[i + 2 : j], j + 1
            else:
                m = re.match(r"[A-Za-z0-9]+", s[i + 1 :])
                if not m:
                    plain += ch
                    i += 1
                    continue
                sub, i = m.group(0), i + 1 + len(m.group(0))
            if plain:
                chunks.append(("plain", plain))
                plain = ""
            chunks.append(("sub" if ch == "_" else "sup", sub))
        else:
            plain += ch
            i += 1
    if plain:
        chunks.append(("plain", plain))
    if all(k == "plain" for k, _ in chunks):
        return escape(s)
    out = ""
    shift = 0.0
    small = f"{size * 0.75:.0f}"
    for kind, txt in chunks:
        if kind == "plain":
            out += f'<tspan dy="{_f(-shift)}">{escape(txt)}</tspan>'
            shift = 0
        else:
            dy = 4 if kind == "sub" else -5
            out += f'<tspan dy="{_f(dy - shift)}" font-size="{small}">{escape(txt)}</tspan>'
            shift = dy
    return out


@dataclass
class Fig:
    width: float
    height: float
    parts: list[str] = field(default_factory=list)
    markers: bool = False

    # ------------------------------------------------------------ primitives
    def add(self, s: str) -> None:
        self.parts.append(s)

    def line(self, x1, y1, x2, y2, color=INK, width=2, dash: str | None = None) -> None:
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<line x1="{_f(x1)}" y1="{_f(y1)}" x2="{_f(x2)}" y2="{_f(y2)}" stroke="{color}" stroke-width="{width}" stroke-linecap="round"{d}/>')

    def path(self, d: str, color=INK, width=2, fill="none") -> None:
        self.add(f'<path d="{d}" stroke="{color}" stroke-width="{width}" fill="{fill}" stroke-linecap="round" stroke-linejoin="round"/>')

    def text(self, x, y, s, anchor="middle", size=13, color=INK, weight="normal", italic=False) -> None:
        st = ' font-style="italic"' if italic else ""
        self.add(f'<text x="{_f(x)}" y="{_f(y)}" text-anchor="{anchor}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{color}"{st}>{_rich(s, size)}</text>')

    def dot(self, x, y, r=3.2, color=INK) -> None:
        self.add(f'<circle cx="{_f(x)}" cy="{_f(y)}" r="{r}" fill="{color}"/>')

    def circle(self, x, y, r, color=INK, width=2, fill="none") -> None:
        self.add(f'<circle cx="{_f(x)}" cy="{_f(y)}" r="{r}" stroke="{color}" stroke-width="{width}" fill="{fill}"/>')

    def rect(self, x, y, w, h, color=INK, width=2, fill="none", rx=0) -> None:
        self.add(f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" rx="{rx}" stroke="{color}" stroke-width="{width}" fill="{fill}"/>')

    def arrow(self, x1, y1, x2, y2, color=INK, width=2, label: str | None = None, side=1, offset=12) -> None:
        self.markers = True
        self.add(f'<line x1="{_f(x1)}" y1="{_f(y1)}" x2="{_f(x2)}" y2="{_f(y2)}" stroke="{color}" stroke-width="{width}" marker-end="url(#arrow)"/>')
        if label:
            dx, dy, nx, ny, L = _unit(x1, y1, x2, y2)
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            self.text(mx - nx * offset * side, my - ny * offset * side + 4, label)

    # ------------------------------------------------------------ circuit parts
    def wire(self, x1, y1, x2, y2) -> None:
        self.line(x1, y1, x2, y2)

    def _label(self, x1, y1, x2, y2, label: str | None, side: int, offset: float) -> None:
        if not label:
            return
        dx, dy, nx, ny, L = _unit(x1, y1, x2, y2)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        lx, ly = mx - nx * offset * side, my - ny * offset * side
        # Horizontal segments: label above (side 1) or below; vertical: left or right.
        if abs(dx) > abs(dy):
            self.text(lx, ly + (4 if side < 0 else 4), label)
        else:
            self.text(lx, ly + 4, label, anchor="end" if (nx * side > 0) else "start")

    def resistor(self, x1, y1, x2, y2, label: str | None = None, side=1, offset=16) -> None:
        dx, dy, nx, ny, L = _unit(x1, y1, x2, y2)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        a, half = 6, 18
        p0 = (mx - dx * half, my - dy * half)
        pts = [p0, (p0[0] + dx * 3, p0[1] + dy * 3)]
        for i, s in enumerate(range(6, 31, 6)):
            sgn = 1 if i % 2 == 0 else -1
            pts.append((p0[0] + dx * s + nx * a * sgn, p0[1] + dy * s + ny * a * sgn))
        pts.append((p0[0] + dx * 33, p0[1] + dy * 33))
        pts.append((p0[0] + dx * 36, p0[1] + dy * 36))
        d = "M " + " L ".join(f"{_f(px)} {_f(py)}" for px, py in pts)
        self.line(x1, y1, *p0)
        self.path(d)
        self.line(pts[-1][0], pts[-1][1], x2, y2)
        self._label(x1, y1, x2, y2, label, side, offset)

    def capacitor(self, x1, y1, x2, y2, label: str | None = None, side=1, offset=18) -> None:
        dx, dy, nx, ny, L = _unit(x1, y1, x2, y2)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        g, h = 4, 9
        a = (mx - dx * g, my - dy * g)
        b = (mx + dx * g, my + dy * g)
        self.line(x1, y1, *a)
        self.line(a[0] - nx * h, a[1] - ny * h, a[0] + nx * h, a[1] + ny * h, width=2.5)
        self.line(b[0] - nx * h, b[1] - ny * h, b[0] + nx * h, b[1] + ny * h, width=2.5)
        self.line(b[0], b[1], x2, y2)
        self._label(x1, y1, x2, y2, label, side, offset)

    def inductor(self, x1, y1, x2, y2, label: str | None = None, side=1, offset=16) -> None:
        dx, dy, nx, ny, L = _unit(x1, y1, x2, y2)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        half, r = 18, 4.5
        p0 = (mx - dx * half, my - dy * half)
        self.line(x1, y1, *p0)
        d = f"M {_f(p0[0])} {_f(p0[1])}"
        for i in range(4):
            ex = p0[0] + dx * (2 * r * (i + 1))
            ey = p0[1] + dy * (2 * r * (i + 1))
            d += f" A {r} {r} 0 0 1 {_f(ex)} {_f(ey)}"
        self.path(d)
        self.line(p0[0] + dx * 36, p0[1] + dy * 36, x2, y2)
        self._label(x1, y1, x2, y2, label, side, offset)

    def vsource(self, x1, y1, x2, y2, label: str | None = None, plus="end", side=1, offset=22, ac=False) -> None:
        """Independent voltage source; the + terminal is at the `plus` end ('end' by default, so drawing bottom-to-top puts + on top)."""
        dx, dy, nx, ny, L = _unit(x1, y1, x2, y2)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        r = 12
        self.line(x1, y1, mx - dx * r, my - dy * r)
        self.circle(mx, my, r)
        self.line(mx + dx * r, my + dy * r, x2, y2)
        if ac:
            # a small sine inside
            self.path(f"M {_f(mx-7)} {_f(my)} q 3.5 -7 7 0 q 3.5 7 7 0", width=1.6)
        else:
            s = 1 if plus == "start" else -1
            px, py = mx - dx * 5.5 * s, my - dy * 5.5 * s
            qx, qy = mx + dx * 5.5 * s, my + dy * 5.5 * s
            self.text(px, py + 4, "+", size=12, weight="bold")
            self.text(qx, qy + 4, "−", size=12, weight="bold")
        self._label(x1, y1, x2, y2, label, side, offset)

    def isource(self, x1, y1, x2, y2, label: str | None = None, side=1, offset=22) -> None:
        """Independent current source; the arrow points from (x1, y1) toward (x2, y2)."""
        dx, dy, nx, ny, L = _unit(x1, y1, x2, y2)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        r = 12
        self.line(x1, y1, mx - dx * r, my - dy * r)
        self.circle(mx, my, r)
        self.line(mx + dx * r, my + dy * r, x2, y2)
        self.markers = True
        self.add(f'<line x1="{_f(mx-dx*6)}" y1="{_f(my-dy*6)}" x2="{_f(mx+dx*5)}" y2="{_f(my+dy*5)}" stroke="{INK}" stroke-width="2" marker-end="url(#arrow)"/>')
        self._label(x1, y1, x2, y2, label, side, offset)

    def switch(self, x1, y1, x2, y2, label: str | None = None, closed=False, side=1, offset=18) -> None:
        dx, dy, nx, ny, L = _unit(x1, y1, x2, y2)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        a = (mx - dx * 14, my - dy * 14)
        b = (mx + dx * 14, my + dy * 14)
        self.line(x1, y1, *a)
        self.line(b[0], b[1], x2, y2)
        self.circle(*a, 2.5, fill=INK)
        self.circle(*b, 2.5, fill=INK)
        if closed:
            self.line(*a, *b)
        else:
            ang = math.radians(32)
            # the blade swings open toward the label side
            ex = a[0] + 30 * (dx * math.cos(ang) + nx * math.sin(ang) * side)
            ey = a[1] + 30 * (dy * math.cos(ang) + ny * math.sin(ang) * side)
            self.line(a[0], a[1], ex, ey)
        self._label(x1, y1, x2, y2, label, side, offset)

    def ground(self, x, y) -> None:
        self.line(x, y, x, y + 8)
        self.line(x - 10, y + 8, x + 10, y + 8)
        self.line(x - 6, y + 13, x + 6, y + 13)
        self.line(x - 2, y + 18, x + 2, y + 18)

    def terminal(self, x, y, label: str | None = None, anchor="start", dx=8) -> None:
        self.circle(x, y, 3, width=1.8)
        if label:
            self.text(x + dx if anchor == "start" else x - dx, y + 4, label, anchor=anchor)

    def vlabel(self, x1, y1, x2, y2, label: str, side=1, offset=14) -> None:
        """A voltage marking + ... − across a segment (plus at the start end), with the label beside it."""
        dx, dy, nx, ny, L = _unit(x1, y1, x2, y2)
        self.text(x1 - nx * offset * side + dx * 8, y1 - ny * offset * side + dy * 8 + 4, "+", size=12, weight="bold")
        self.text(x2 - nx * offset * side - dx * 8, y2 - ny * offset * side - dy * 8 + 4, "−", size=12, weight="bold")
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        self.text(mx - nx * offset * side, my - ny * offset * side + 4, label, color=ACCENT, weight="bold")

    def ilabel(self, x1, y1, x2, y2, label: str, side=1, offset=12) -> None:
        """A current arrow drawn beside a segment, pointing from (x1, y1) toward (x2, y2)."""
        dx, dy, nx, ny, L = _unit(x1, y1, x2, y2)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ax, ay = mx - dx * 10 - nx * offset * side, my - dy * 10 - ny * offset * side
        bx, by = mx + dx * 10 - nx * offset * side, my + dy * 10 - ny * offset * side
        self.markers = True
        self.add(f'<line x1="{_f(ax)}" y1="{_f(ay)}" x2="{_f(bx)}" y2="{_f(by)}" stroke="{ACCENT}" stroke-width="2" marker-end="url(#arrow-accent)"/>')
        self.text(mx - nx * (offset + 12) * side, my - ny * (offset + 12) * side + 4, label, color=ACCENT, weight="bold")

    def diode(self, x1, y1, x2, y2, label: str | None = None, zener=False, side=1, offset=18) -> None:
        """Diode conducting from (x1, y1) to (x2, y2): anode at the start, cathode bar at the end."""
        dx, dy, nx, ny, L = _unit(x1, y1, x2, y2)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        h, w = 9, 8  # half-height of the triangle, half-length
        a = (mx - dx * w, my - dy * w)
        b = (mx + dx * w, my + dy * w)
        self.line(x1, y1, *a)
        self.path(f"M {_f(a[0]+nx*h)} {_f(a[1]+ny*h)} L {_f(b[0])} {_f(b[1])} L {_f(a[0]-nx*h)} {_f(a[1]-ny*h)} Z", fill=INK)
        self.line(b[0] + nx * h, b[1] + ny * h, b[0] - nx * h, b[1] - ny * h, width=2.5)
        if zener:
            self.line(b[0] + nx * h, b[1] + ny * h, b[0] + nx * h - dx * 4, b[1] + ny * h - dy * 4, width=2.5)
            self.line(b[0] - nx * h, b[1] - ny * h, b[0] - nx * h + dx * 4, b[1] - ny * h + dy * 4, width=2.5)
        self.line(b[0], b[1], x2, y2)
        self._label(x1, y1, x2, y2, label, side, offset)

    def npn(self, x, y, label: str | None = None) -> dict[str, tuple[float, float]]:
        """An npn BJT with its base bar at x, centred on y, collector up-right and emitter down-right."""
        self.line(x, y - 14, x, y + 14, width=3)
        self.line(x, y - 6, x + 16, y - 20)
        self.line(x, y + 6, x + 16, y + 20)
        self.markers = True
        self.add(f'<line x1="{_f(x+4)}" y1="{_f(y+9.5)}" x2="{_f(x+15)}" y2="{_f(y+19)}" stroke="{INK}" stroke-width="2" marker-end="url(#arrow)"/>')
        self.circle(x + 5, y, 22, width=1.5)
        if label:
            self.text(x + 32, y + 4, label, anchor="start")
        return {"b": (x - 22, y), "c": (x + 16, y - 28), "e": (x + 16, y + 28)}

    def nmos(self, x, y, label: str | None = None) -> dict[str, tuple[float, float]]:
        """An n-channel enhancement MOSFET: gate at the left, drain up-right, source down-right."""
        self.line(x - 6, y - 12, x - 6, y + 12, width=2.5)  # gate plate
        for yy in (-11, 0, 11):
            self.line(x, yy + y - 4, x, yy + y + 4, width=3)  # channel segments
        self.line(x, y - 11, x + 16, y - 11); self.line(x + 16, y - 11, x + 16, y - 28)
        self.line(x, y + 11, x + 16, y + 11); self.line(x + 16, y + 11, x + 16, y + 28)
        self.line(x + 16, y, x + 16, y + 11)
        self.markers = True
        self.add(f'<line x1="{_f(x+15)}" y1="{_f(y)}" x2="{_f(x+2)}" y2="{_f(y)}" stroke="{INK}" stroke-width="2" marker-end="url(#arrow)"/>')
        self.line(x - 6, y, x - 22, y)
        if label:
            self.text(x + 30, y + 4, label, anchor="start")
        return {"g": (x - 22, y), "d": (x + 16, y - 28), "s": (x + 16, y + 28)}

    def supply(self, x, y, label: str) -> None:
        """A supply rail stub pointing up with its voltage written above it."""
        self.line(x, y, x, y - 12)
        self.line(x - 8, y - 12, x + 8, y - 12, width=2.5)
        self.text(x, y - 18, label, size=12)

    def opamp(self, x, y, size=44, flip=False) -> dict[str, tuple[float, float]]:
        """Triangle op amp centred at (x, y) pointing right. Returns the terminal points: minus, plus, out."""
        h = size / 2
        self.path(f"M {_f(x-h)} {_f(y-h)} L {_f(x+h)} {_f(y)} L {_f(x-h)} {_f(y+h)} Z")
        top, bot = (y - h / 2, y + h / 2) if not flip else (y + h / 2, y - h / 2)
        self.text(x - h + 9, top + 4, "−", size=12, weight="bold")
        self.text(x - h + 9, bot + 4, "+", size=12, weight="bold")
        return {"minus": (x - h, top), "plus": (x - h, bot), "out": (x + h, y)}

    # ------------------------------------------------------------ logic gates
    def gate(self, kind: str, x, y, inputs: list[str] | None = None, output: str | None = None, w=44, h=36) -> dict[str, tuple[float, float]]:
        """A logic gate with its left edge at x, centred on y. Returns the input and output points."""
        k = kind.upper()
        bubble = k in ("NAND", "NOR", "NOT", "XNOR")
        base = {"NAND": "AND", "NOR": "OR", "XNOR": "XOR", "NOT": "NOT"}.get(k, k)
        n = len(inputs) if inputs else (1 if base == "NOT" else 2)
        ins = []
        if base == "NOT":
            self.path(f"M {_f(x)} {_f(y-h/2)} L {_f(x+w*0.8)} {_f(y)} L {_f(x)} {_f(y+h/2)} Z")
            ins = [(x, y)]
            ox = x + w * 0.8
        elif base == "AND":
            self.path(f"M {_f(x)} {_f(y-h/2)} L {_f(x+w*0.5)} {_f(y-h/2)} A {_f(h/2)} {_f(h/2)} 0 0 1 {_f(x+w*0.5)} {_f(y+h/2)} L {_f(x)} {_f(y+h/2)} Z")
            ox = x + w * 0.5 + h / 2
        else:  # OR / XOR
            xo = x + (6 if base == "XOR" else 0)
            self.path(f"M {_f(xo)} {_f(y-h/2)} Q {_f(xo+w*0.55)} {_f(y-h/2)} {_f(xo+w)} {_f(y)} Q {_f(xo+w*0.55)} {_f(y+h/2)} {_f(xo)} {_f(y+h/2)} Q {_f(xo+w*0.25)} {_f(y)} {_f(xo)} {_f(y-h/2)} Z")
            if base == "XOR":
                self.path(f"M {_f(x)} {_f(y-h/2)} Q {_f(x+w*0.25)} {_f(y)} {_f(x)} {_f(y+h/2)}")
            ox = xo + w
        if base != "NOT":
            ys = [y - h / 2 + (i + 1) * h / (n + 1) for i in range(n)]
            ins = [(x + (8 if base in ("OR", "XOR") else 0), yy) for yy in ys]
        if bubble:
            self.circle(ox + 4, y, 4)
            ox += 8
        for i, (ix, iy) in enumerate(ins):
            self.line(ix - 18, iy, ix, iy)
            if inputs:
                self.text(ix - 22, iy + 4, inputs[i], anchor="end")
        self.line(ox, y, ox + 18, y)
        if output:
            self.text(ox + 22, y + 4, output, anchor="start")
        return {"in": [(ix - 18, iy) for ix, iy in ins], "out": (ox + 18, y)}

    # ------------------------------------------------------------ plots and blocks
    def axes(self, x0, y0, x1, y1, xlabel="", ylabel="") -> None:
        """Axes with the origin at (x0, y0), x to the right to x1, y upward to y1."""
        self.markers = True
        self.add(f'<line x1="{_f(x0)}" y1="{_f(y0)}" x2="{_f(x1)}" y2="{_f(y0)}" stroke="{INK}" stroke-width="1.5" marker-end="url(#arrow)"/>')
        self.add(f'<line x1="{_f(x0)}" y1="{_f(y0)}" x2="{_f(x0)}" y2="{_f(y1)}" stroke="{INK}" stroke-width="1.5" marker-end="url(#arrow)"/>')
        if xlabel:
            self.text(x1 + 4, y0 + 4, xlabel, anchor="start", italic=True)
        if ylabel:
            self.text(x0, y1 - 6, ylabel, italic=True)

    def polyline(self, pts: list[tuple[float, float]], color=ACCENT, width=2.2, dash: str | None = None) -> None:
        d = "M " + " L ".join(f"{_f(px)} {_f(py)}" for px, py in pts)
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="{d}" stroke="{color}" stroke-width="{width}" fill="none" stroke-linejoin="round"{extra}/>')

    def tick(self, x, y, label: str, axis="x") -> None:
        if axis == "x":
            self.line(x, y - 4, x, y + 4, width=1.5)
            self.text(x, y + 16, label, size=12)
        else:
            self.line(x - 4, y, x + 4, y, width=1.5)
            self.text(x - 7, y + 4, label, anchor="end", size=12)

    def block(self, x, y, w, h, label: str) -> None:
        self.rect(x, y, w, h, rx=3)
        lines = label.split("\n")
        for i, ln in enumerate(lines):
            self.text(x + w / 2, y + h / 2 + 5 + (i - (len(lines) - 1) / 2) * 15, ln, weight="bold")

    def summer(self, x, y, signs: dict[str, str] | None = None, r=11) -> None:
        """Summing junction; signs is a dict of 'left'/'top'/'bottom'/'right' to '+' or '−'."""
        self.circle(x, y, r)
        self.line(x - r * 0.7, y - r * 0.7, x + r * 0.7, y + r * 0.7, width=1.2)
        self.line(x - r * 0.7, y + r * 0.7, x + r * 0.7, y - r * 0.7, width=1.2)
        for where, s in (signs or {}).items():
            px, py = {"left": (x - r - 6, y + 15), "top": (x + 9, y - r - 2), "bottom": (x + 9, y + r + 9), "right": (x + r + 5, y - 5)}[where]
            self.text(px, py, s, size=12, weight="bold")

    # ------------------------------------------------------------ output
    def svg(self) -> str:
        defs = ""
        if self.markers:
            defs = (
                '<defs>'
                f'<marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="{INK}"/></marker>'
                f'<marker id="arrow-accent" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="{ACCENT}"/></marker>'
                '</defs>'
            )
        body = "".join(self.parts)
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {_f(self.width)} {_f(self.height)}" width="{_f(self.width)}" height="{_f(self.height)}">{defs}{body}</svg>'


def figure(f: Fig, alt: str) -> dict:
    """The record stored in a question."""
    return {"svg": f.svg(), "width": f.width, "height": f.height, "alt": alt}
