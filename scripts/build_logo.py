#!/usr/bin/env python3
"""Draw the Better Duero mark: the town's outline with the sun of the flag rising behind it.

    python3 scripts/build_logo.py

The outline comes from public/data/barangay-boundaries.geojson, so the mark follows the same boundary
as the maps. It writes three files to public/assets/images/logo/:
    mark.svg        blue outline, for light backgrounds (the header)
    mark-white.svg  white outline, for the dark footer
    favicon.svg     the blue mark on a white tile, for browser tabs
The words "Better Duero" are page text next to the mark, so they use the site's own font.
Only the Python standard library is used.
"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public/assets/images/logo"
BLUE, WHITE, SUN = "#0032a0", "#ffffff", "#fcd116"
W, H = 64, 56          # the outline is fitted into this box, then the mark is cropped to what it draws
PAD = 2


def simplify(points, tol):
    """Douglas-Peucker: drop points closer than tol to the line between their neighbours."""
    if len(points) < 3:
        return points
    (x1, y1), (x2, y2) = points[0], points[-1]
    dx, dy = x2 - x1, y2 - y1
    norm = math.hypot(dx, dy) or 1e-12
    far, idx = 0.0, 0
    for i, (x, y) in enumerate(points[1:-1], 1):
        d = abs(dy * x - dx * y + x2 * y1 - y2 * x1) / norm
        if d > far:
            far, idx = d, i
    if far <= tol:
        return [points[0], points[-1]]
    return simplify(points[:idx + 1], tol)[:-1] + simplify(points[idx:], tol)


def outline():
    ring = json.loads((ROOT / "public/data/barangay-boundaries.geojson").read_text(encoding="utf-8"))["outline"]
    lat0 = sum(p[1] for p in ring) / len(ring)
    k = math.cos(math.radians(lat0))
    pts = [(lng * k, -lat) for lng, lat in ring]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    # The outline sits low and left so the sun can rise behind its top right corner
    bw, bh = W - 2 * PAD - 6, H - 2 * PAD - 12
    s = min(bw / (max(xs) - min(xs)), bh / (max(ys) - min(ys)))
    ox = PAD + (bw - (max(xs) - min(xs)) * s) / 2
    oy = H - PAD - (max(ys) - min(ys)) * s
    pts = [((x - min(xs)) * s + ox, (y - min(ys)) * s + oy) for x, y in pts]
    # A closed ring starts and ends on the same point, so simplify it as two halves
    far = max(range(len(pts)), key=lambda i: math.dist(pts[0], pts[i]))
    pts = simplify(pts[:far + 1], 0.35)[:-1] + simplify(pts[far:], 0.35)[:-1]
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z", pts


def sun(cx, cy, r):
    """The flag's sun: a disc and eight rays, each ray three thin points."""
    rays = []
    for i in range(8):
        base = math.radians(i * 45 - 90)
        for off, length in ((-0.2, 1.8), (0, 2.35), (0.2, 1.8)):
            a = base + off
            half = math.radians(4.5)
            tip = (cx + math.cos(a) * r * length, cy + math.sin(a) * r * length)
            l = (cx + math.cos(a - half) * r * 1.15, cy + math.sin(a - half) * r * 1.15)
            rr = (cx + math.cos(a + half) * r * 1.15, cy + math.sin(a + half) * r * 1.15)
            rays.append(f"M{l[0]:.2f} {l[1]:.2f} L{tip[0]:.2f} {tip[1]:.2f} L{rr[0]:.2f} {rr[1]:.2f} Z")
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{SUN}"/><path d="{" ".join(rays)}" fill="{SUN}"/>'


SUN_R = 7.5


def layout(pts):
    """Where the sun goes and the box around everything, cropped so the mark has no empty margin."""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    # On the outline's top edge, toward the right, so the town covers the sun's lower half
    cx = max(xs) - (max(xs) - min(xs)) * 0.28
    edge = min((p for p in pts if abs(p[0] - cx) < 4), key=lambda p: p[1], default=(cx, min(ys)))
    cy = edge[1] + 2
    reach = SUN_R * 2.35
    x0, y0 = min(min(xs), cx - reach) - 0.5, min(min(ys), cy - reach) - 0.5
    x1, y1 = max(max(xs), cx + reach) + 0.5, max(ys) + 0.5
    return (cx, cy), (x0, y0, x1 - x0, y1 - y0)


def svg(fill, path, centre, box, extra=""):
    view = " ".join(f"{v:.1f}" for v in box)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}" aria-hidden="true">'
            f'{extra}{sun(*centre, SUN_R)}<path d="{path}" fill="{fill}" stroke="{fill}" stroke-width="0.8" '
            f'stroke-linejoin="round"/></svg>\n')


def main():
    path, pts = outline()
    centre, box = layout(pts)
    (OUT / "mark.svg").write_text(svg(BLUE, path, centre, box), encoding="utf-8")
    (OUT / "mark-white.svg").write_text(svg(WHITE, path, centre, box), encoding="utf-8")
    # The favicon: the same mark on a white square tile
    x, y, w, h = box
    side = max(w, h) + 4
    sq = (x + w / 2 - side / 2, y + h / 2 - side / 2, side, side)
    tile = f'<rect x="{sq[0]:.1f}" y="{sq[1]:.1f}" width="{side:.1f}" height="{side:.1f}" rx="{side * 0.18:.1f}" fill="{WHITE}"/>'
    (OUT / "favicon.svg").write_text(svg(BLUE, path, centre, sq, tile), encoding="utf-8")
    print(f"Wrote mark.svg, mark-white.svg and favicon.svg ({len(pts)} outline points, box {w:.1f} x {h:.1f})")


if __name__ == "__main__":
    main()
