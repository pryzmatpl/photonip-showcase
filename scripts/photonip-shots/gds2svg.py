#!/usr/bin/env python3
"""Render a PhotonIP device GDS to SVG, straight from the layout database.

This is the *actual* geometry the DRC reads, not the blueprint drawing, so it
is the honest picture of what the floorplan contains: the pad ring, the seal
ring, the block footprints, the power grid and the bus spines.

    python3 gds2svg.py <run>/layout.gds <out>.svg

Requires the `klayout` Python module (the `klayout` binary ships it).
"""

import sys

import klayout.db as db


def render(src: str, out: str) -> None:
    layout = db.Layout()
    layout.read(src)
    dbu = layout.dbu

    cells = [c.name for c in layout.each_cell()]
    cell = layout.cell("photonip_xr64_lp") if "photonip_xr64_lp" in cells else layout.top_cell()

    layers = []
    for li in layout.layer_indices():
        info = layout.get_info(li)
        items = []
        it = layout.begin_shapes(cell, li)
        while not it.at_end():
            items.append(it.shape())
            it.next()
        if items:
            layers.append((info, items))

    if not layers:
        raise SystemExit("the layout has no shapes to render")

    xs: list[float] = []
    ys: list[float] = []
    for _, items in layers:
        for shape in items:
            if shape.is_box():
                box = shape.box
                xs.extend([box.left, box.right])
                ys.extend([box.bottom, box.top])

    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    w, h = x1 - x0, y1 - y0
    margin = max(w, h) * 0.04

    # A dark, high-contrast palette, one hue per layer.
    palette = ["#6ea8fe", "#7ee787", "#f2cc60", "#ff7b72", "#d2a8ff", "#56d4dd", "#ffa657"]
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0 - margin} {y0 - margin} '
        f'{w + 2 * margin} {h + 2 * margin}" width="1600" height="1600">',
        f'<rect x="{x0 - margin}" y="{y0 - margin}" width="{w + 2 * margin}" '
        f'height="{h + 2 * margin}" fill="#0d1117"/>',
    ]
    for index, (_, items) in enumerate(layers):
        colour = palette[index % len(palette)]
        svg.append(
            f'<g fill="{colour}" fill-opacity="0.62" stroke="{colour}" '
            f'stroke-width="{max(w, h) * 0.0015}">'
        )
        for shape in items:
            if shape.is_box():
                box = shape.box
                svg.append(
                    f'<rect x="{box.left}" y="{box.bottom}" width="{box.width()}" height="{box.height()}"/>'
                )
                continue
            poly = None
            if shape.is_polygon():
                poly = shape.polygon
            elif shape.is_path():
                poly = shape.path.to_polygon()
            if poly is None:
                continue
            points = " ".join(f"{p.x},{p.y}" for p in poly.each_point_hull())
            svg.append(f'<polygon points="{points}"/>')
        svg.append("</g>")

    svg.append(
        f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="none" stroke="#e6edf3" '
        f'stroke-width="{max(w, h) * 0.006}"/>'
    )
    svg.append(
        f'<text x="{x0}" y="{y0 + max(w, h) * 0.14}" fill="#8b949e" font-family="DejaVu Sans, sans-serif" '
        f'font-size="{max(w, h) * 0.035}">PRIZM XR64 · GDS floorplan {w * dbu:.0f} x {h * dbu:.0f} um '
        f"· pad ring, seal ring, blocks, power grid, bus spines</text>"
    )
    svg.append("</svg>")
    with open(out, "w") as handle:
        handle.write("\n".join(svg))
    print(f"wrote {out}: {len(layers)} layers, {w * dbu:.0f} x {h * dbu:.0f} um")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    render(sys.argv[1], sys.argv[2])
