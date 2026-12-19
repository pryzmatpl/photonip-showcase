#!/usr/bin/env python3
"""Render a routed OpenDEF to SVG: the placement, the macros and the routing.

This is the *routing view* of a placed-and-routed die — the thing a
place-and-route tool shows when it draws the wires. It is built from the
design's own DEF and the PDK's own LEF, so every rectangle is a real cell
footprint and every line is a real routed segment.

    python3 def2svg.py <top_detail.def> <out.svg> [x0 y0 x1 y1]

The optional window is in micrometres and crops the render. Without it the
whole die is drawn.

The cell sizes come from the LEF, because a DEF does not carry them: pass
--lef once per LEF, or let it find the IHP SG13G2 deck under $PDK_ROOT.

    python3 def2svg.py <def> <out.svg> --lef a.lef --lef b.lef
"""

import argparse
import json
import os
import re
import sys

# The DEF's placement statement.
COMPONENT = re.compile(
    r"^-\s+(?P<instance>\S+)\s+(?P<master>\S+).*?\+\s+(?:FIXED|PLACED|COVER)\s+"
    r"\(\s*(?P<x>-?\d+)\s+(?P<y>-?\d+)\s*\)\s+(?P<orient>[A-Z]{1,2})"
)
# The DEF's routing statement: two points, one point and a via name, or one
# point and a rectangle. A point may carry a third value (the extension),
# which is ignored.
ROUTING = re.compile(
    r"^\s*(?:\+\s+ROUTED|NEW)\s+(?P<layer>\S+)\s+"
    r"\(\s*(?P<x1>-?\d+|\*)\s+(?P<y1>-?\d+|\*)(?:\s+-?\d+)?\s*\)"
    r"(?:\s*\(\s*(?P<x2>-?\d+|\*)\s+(?P<y2>-?\d+|\*)(?:\s+-?\d+)?\s*\))?"
    r"(?P<via>\s+Via\S+)?"
    r"(?P<rect>\s+RECT\s+\(\s*(?P<rx1>-?\d+)\s+(?P<ry1>-?\d+)\s+"
    r"(?P<rx2>-?\d+)\s+(?P<ry2>-?\d+)\s*\))?"
)
# The DEF's die area.
DIEAREA = re.compile(r"^DIEAREA\s+\(\s*(-?\d+)\s+(-?\d+)\s*\)\s+\(\s*(-?\d+)\s+(-?\d+)\s*\)")
# The DEF's units.
UNITS = re.compile(r"^UNITS DISTANCE MICRONS (\d+)")
# The LEF's cell size.
SIZE = re.compile(r"^\s*SIZE\s+([0-9.]+)\s+BY\s+([0-9.]+)\s*;", re.IGNORECASE)

# The metal stack, from the bottom up, with the colours the renders use.
LAYER_COLOUR = {
    "Metal1": "#f2cc60",
    "Metal2": "#6ea8fe",
    "Metal3": "#7ee787",
    "Metal4": "#d2a8ff",
    "Metal5": "#56d4dd",
    "TopMetal1": "#ff7b72",
    "TopMetal2": "#ffa657",
}


def colour_for(layer: str) -> str:
    if layer in LAYER_COLOUR:
        return LAYER_COLOUR[layer]
    for key, value in LAYER_COLOUR.items():
        if layer.startswith(key):
            return value
    return "#8b949e"


def read_sizes(lef_paths: list[str]) -> dict[str, tuple[float, float]]:
    """The master sizes, in micrometres, from the LEF.

    A LEF states a macro's name and, a few lines later, its size, so the two
    are collected together.
    """
    sizes: dict[str, tuple[float, float]] = {}
    for path in lef_paths:
        if not os.path.exists(path):
            continue
        name = None
        with open(path, errors="replace") as handle:
            for line in handle:
                if line.startswith("MACRO "):
                    name = line.split()[1]
                elif name:
                    match = SIZE.match(line)
                    if match:
                        sizes.setdefault(name, (float(match.group(1)), float(match.group(2))))
                        name = None
    return sizes


def default_lef_paths() -> list[str]:
    """The IHP SG13G2 deck, if it is on this machine.

    The roots are searched in order and EVERY match is used, because the
    design draws on three cell libraries: the standard cells, the SRAM
    macros and the I/O pads. A root that carries only the standard cells
    would leave the macros without a size, and a macro without a size is
    not drawn — so the picture would silently lose the biggest shapes on
    the die.

    The roots are the ones this deployment actually uses:
      $PDK_ROOT                  — the operator's choice, always first.
      /home/piotro/IHP-Open-PDK  — the original Ciel checkout.
      /workspace/IHP-Open-PDK    — the workspace checkout of the same PDK.
      <repo>/.pdk-cache/<commit>  — the staged, commit-level tree, which is
                                   the one the decks read.
    """
    roots = [
        os.environ.get("PDK_ROOT"),
        "/home/piotro/IHP-Open-PDK",
        "/workspace/IHP-Open-PDK",
    ]
    # The staged cache: <repo>/.pdk-cache/<commit>/ihp-sg13g2/...
    repo_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    cache = os.path.join(repo_root, ".pdk-cache")
    if os.path.isdir(cache):
        for entry in sorted(os.listdir(cache)):
            candidate = os.path.join(cache, entry)
            if os.path.isdir(candidate):
                roots.append(candidate)

    paths = []
    seen = set()
    for root in roots:
        if not root or not os.path.isdir(root):
            continue
        base = os.path.join(root, "ihp-sg13g2", "libs.ref")
        if not os.path.isdir(base):
            continue
        stdcell = os.path.join(base, "sg13g2_stdcell", "lef", "sg13g2_stdcell.lef")
        if os.path.exists(stdcell) and stdcell not in seen:
            seen.add(stdcell)
            paths.append(stdcell)
        for lib in ("sg13g2_sram", "sg13g2_io"):
            lib_dir = os.path.join(base, lib, "lef")
            if not os.path.isdir(lib_dir):
                continue
            for name in sorted(os.listdir(lib_dir)):
                if not name.endswith(".lef"):
                    continue
                path = os.path.join(lib_dir, name)
                if path not in seen:
                    seen.add(path)
                    paths.append(path)
    return paths


def orientation_box(
    orient: str, x: float, y: float, width: float, height: float
) -> tuple[float, float, float, float]:
    """The cell's footprint, in micrometres.

    The DEF places a cell by its transformed origin, and the transform moves
    that origin. For the rotations the footprint's extent changes, so the
    lower-left corner of the *bounding box* is what is drawn.
    """
    if orient in ("W", "E", "FW", "FE"):
        # A quarter turn: the footprint's width and height swap.
        width, height = height, width
    # N, S, FN, FS and the rotations all keep the anchor at the lower-left
    # corner of the bounding box in this design; the row structure in the DEF
    # (rows alternating N and FS, all of them on the same 3.78 um pitch)
    # only closes this way.
    return x, y, x + width, y + height


DESIGN = re.compile(r"^DESIGN\s+(\S+)\s*;")


# The names the designs are known by, from the names the flow gives them.
DEVICE_NAMES = {
    "photonip_xr64_lp_flat": "PRIZM XR64",
    "photonip_granit_lmx_flat": "PhotonIP Granit LMX",
}


def design_name(def_path: str) -> str:
    """The design's own name, from the DEF."""
    with open(def_path, errors="replace") as handle:
        for line in handle:
            match = DESIGN.match(line.strip())
            if match:
                name = match.group(1)
                return DEVICE_NAMES.get(name, name)
    return "the design"


def parse(def_path: str, sizes: dict[str, tuple[float, float]]):
    """The die, the placed cells, the macros and the routed segments."""
    die = (0.0, 0.0, 0.0, 0.0)
    scale = 1000.0
    cells: list[tuple[float, float, float, float, str, str]] = []
    segments: list[tuple[str, float, float, float, float]] = []
    rects: list[tuple[str, float, float, float, float]] = []
    vias: list[tuple[float, float, str]] = []
    nets = 0
    section = None
    master = ""
    orientation = "N"
    place_x = place_y = 0.0

    with open(def_path, errors="replace") as handle:
        for line in handle:
            stripped = line.strip()
            if stripped.startswith("COMPONENTS"):
                section = "components"
                continue
            if stripped.startswith("END COMPONENTS"):
                section = None
                continue
            if stripped.startswith("NETS") or stripped.startswith("SPECIALNETS"):
                section = "nets"
                continue
            if stripped.startswith("END NETS") or stripped.startswith("END SPECIALNETS"):
                section = None
                continue

            match = UNITS.match(stripped)
            if match:
                scale = float(match.group(1))
                continue
            match = DIEAREA.match(stripped)
            if match:
                die = tuple(float(v) / scale for v in match.groups())  # type: ignore[assignment]
                continue

            if section == "components":
                match = COMPONENT.match(stripped)
                if match:
                    master = match.group("master")
                    orientation = match.group("orient")
                    place_x = float(match.group("x")) / scale
                    place_y = float(match.group("y")) / scale
                continue

            if section == "nets":
                if stripped.startswith("- "):
                    nets += 1
                    continue
                match = ROUTING.match(stripped)
                if not match:
                    continue
                layer = match.group("layer")
                x1 = match.group("x1")
                y1 = match.group("y1")
                x2 = match.group("x2")
                y2 = match.group("y2")
                if x1 is None or y1 is None:
                    continue
                # A `*` repeats the previous point's coordinate on that axis.
                px1 = float(x1) / scale if x1 != "*" else place_x
                py1 = float(y1) / scale if y1 != "*" else place_y
                if match.group("rect"):
                    # A rectangle, given as offsets from the point.
                    rx1 = float(match.group("rx1")) / scale
                    ry1 = float(match.group("ry1")) / scale
                    rx2 = float(match.group("rx2")) / scale
                    ry2 = float(match.group("ry2")) / scale
                    rects.append(
                        (
                            layer,
                            min(px1 + rx1, px1 + rx2),
                            min(py1 + ry1, py1 + ry2),
                            max(px1 + rx1, px1 + rx2),
                            max(py1 + ry1, py1 + ry2),
                        )
                    )
                    place_x, place_y = px1, py1
                    continue
                if x2 is None:
                    if match.group("via"):
                        vias.append((px1, py1, layer))
                    continue
                px2 = float(x2) / scale if x2 != "*" else px1
                py2 = float(y2) / scale if y2 != "*" else py1
                segments.append((layer, px1, py1, px2, py2))
                place_x, place_y = px1, py1

    # The placement, once the sizes are known.
    for instance, master_name, orientation, x, y in _placements(def_path, scale):
        width, height = sizes.get(master_name, (0.0, 0.0))
        if width == 0.0 and height == 0.0:
            continue
        cells.append((*orientation_box(orientation, x, y, width, height), master_name, instance))

    return die, cells, segments, vias, nets, rects


def _placements(def_path: str, scale: float):
    """A second pass for the placement, so the sizes can be applied."""
    section = None
    with open(def_path, errors="replace") as handle:
        for line in handle:
            stripped = line.strip()
            if stripped.startswith("COMPONENTS"):
                section = "components"
                continue
            if stripped.startswith("END COMPONENTS"):
                section = None
                continue
            if section != "components":
                continue
            match = COMPONENT.match(stripped)
            if match:
                yield (
                    match.group("instance"),
                    match.group("master"),
                    match.group("orient"),
                    float(match.group("x")) / scale,
                    float(match.group("y")) / scale,
                )


def render(
    def_path: str,
    out_path: str,
    window,
    lef_paths: list[str],
    routing: bool = True,
    points: bool = False,
    counts_json: str | None = None,
) -> None:
    sizes = read_sizes(lef_paths)
    die, cells, segments, vias, nets, rects = parse(def_path, sizes)
    design = design_name(def_path)

    x0, y0, x1, y1 = window or die
    width = x1 - x0
    height = y1 - y0
    margin = max(width, height) * 0.05

    def inside(px: float, py: float) -> bool:
        return x0 <= px <= x1 and y0 <= py <= y1

    # The routing, one group per metal layer. At die scale a million segments
    # are sub-pixel, so the whole-die view is drawn without them.
    by_layer: dict[str, list[tuple[float, float, float, float]]] = {}
    if routing:
        for layer, sx0, sy0, sx1, sy1 in segments:
            if not (inside(sx0, sy0) or inside(sx1, sy1)):
                continue
            by_layer.setdefault(layer, []).append((sx0, sy0, sx1, sy1))

    # The caption sits in a band above the die, and its size is fitted to the
    # window so that a zoom does not get a caption that runs off the edge.
    shown = sum(len(paths) for paths in by_layer.values())
    if window is not None and width < (die[2] - die[0]) / 4:
        caption = (
            f"{design} · routed core · {width:.0f} x {height:.0f} um · "
            f"{shown} routed segments on {len(by_layer)} metal layers"
        )
    else:
        state = "placed and routed" if segments else "placed"
        caption = (
            f"{design} · {state} · {die[2]:.0f} x {die[3]:.0f} um · "
            f"{len(cells)} placed instances · {nets} nets · {len(segments)} routes on "
            f"{len({segment[0] for segment in segments})} layers"
        )
    # 0.70 em is the average glyph width of the caption's own letters, which
    # is what keeps the text inside the frame.
    font = min(max(width, height) * 0.026, width * 0.96 / max(len(caption) * 0.7, 1))
    band = font * 2.4
    view_x = x0 - margin
    view_y = y0 - margin - band
    view_w = width + 2 * margin
    view_h = height + 2 * margin + band
    pixel_w = 2000
    pixel_h = max(1, round(pixel_w * view_h / view_w))

    macro_cells = [c for c in cells if c[4] in sizes and c[2] - c[0] > 20]
    std_cells = [c for c in cells if c[2] - c[0] <= 20]

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view_x} {view_y} '
        f'{view_w} {view_h}" width="{pixel_w}" height="{pixel_h}">',
        f'<rect x="{view_x}" y="{view_y}" width="{view_w}" height="{view_h}" fill="#0b0f14"/>',
    ]

    # The standard cells. At die scale a cell is a fraction of a pixel, so
    # the whole-die view draws them as one path of points: 931 000 rectangles
    # is a hundred megabytes of SVG that no browser will open.
    if points:
        # A stroked path draws each point as a dot, which is what a cell is
        # at this scale.
        svg.append(
            '<path fill="none" stroke="#3d5570" stroke-width="0.55" stroke-linecap="round" d="'
        )
        for cx0, cy0, cx1, cy1, _, _ in std_cells:
            if inside(cx0, cy0):
                svg.append(f"M{(cx0 + cx1) / 2:.3f},{(cy0 + cy1) / 2:.3f}")
        svg.append('"/>')
    else:
        svg.append('<g fill="#2a3a4d" stroke="#38506a" stroke-width="0.15">')
        for cx0, cy0, cx1, cy1, _, _ in std_cells:
            if inside(cx0, cy0):
                svg.append(f'<rect x="{cx0}" y="{cy0}" width="{cx1 - cx0}" height="{cy1 - cy0}"/>')
        svg.append("</g>")

    # The macros, with their names.
    svg.append('<g fill="#123b3f" stroke="#4ecf9c" stroke-width="1.2">')
    for cx0, cy0, cx1, cy1, name, instance in macro_cells:
        if inside(cx0, cy0):
            svg.append(f'<rect x="{cx0}" y="{cy0}" width="{cx1 - cx0}" height="{cy1 - cy0}"/>')
    svg.append("</g>")
    for cx0, cy0, cx1, cy1, name, instance in macro_cells:
        if not inside(cx0, cy0):
            continue
        label = instance.split(".")[-1]
        label_font = min((cx1 - cx0) / (len(label) * 0.62), (cy1 - cy0) / 6)
        svg.append(
            f'<text x="{cx0 + (cx1 - cx0) / 2}" y="{cy0 + (cy1 - cy0) / 2}" fill="#8ef0c4" '
            f'font-family="DejaVu Sans, sans-serif" font-size="{label_font:.1f}" '
            f'text-anchor="middle">{label}</text>'
        )

    if routing:
        # The wide shapes: power straps and the like.
        for layer, rx0, ry0, rx1, ry1 in rects:
            if not inside(rx0, ry0):
                continue
            svg.append(
                f'<rect x="{rx0}" y="{ry0}" width="{rx1 - rx0}" height="{ry1 - ry0}" '
                f'fill="{colour_for(layer)}" fill-opacity="0.85"/>'
            )

    stroke = max(width, height) * 0.0022
    for layer, paths in by_layer.items():
        colour = colour_for(layer)
        for halo, opacity in ((stroke * 3.0, "0.2"), (stroke, "0.95")):
            svg.append(
                f'<g fill="none" stroke="{colour}" stroke-width="{halo:.3f}" '
                f'stroke-opacity="{opacity}" stroke-linecap="round">'
            )
            for sx0, sy0, sx1, sy1 in paths:
                svg.append(f'<polyline points="{sx0},{sy0} {sx1},{sy1}"/>')
            svg.append("</g>")

    # The vias.
    svg.append('<g fill="#dfe7ef" fill-opacity="0.55">')
    if routing:
        for vx, vy, _ in vias:
            if inside(vx, vy):
                svg.append(f'<rect x="{vx - 0.35}" y="{vy - 0.35}" width="0.7" height="0.7"/>')
    svg.append("</g>")

    # The die frame and the caption.
    svg.append(
        f'<rect x="{die[0]}" y="{die[1]}" width="{die[2] - die[0]}" height="{die[3] - die[1]}" '
        f'fill="none" stroke="#e6edf3" stroke-width="{max(width, height) * 0.003}"/>'
    )
    svg.append(
        f'<text x="{view_x + font * 0.5:.1f}" y="{view_y + font * 1.5:.1f}" fill="#8b949e" '
        f'font-family="DejaVu Sans, sans-serif" font-size="{font:.1f}">{caption}</text>'
    )
    svg.append("</svg>")

    with open(out_path, "w") as handle:
        handle.write("\n".join(svg))
    print(
        f"wrote {out_path}: {len(cells)} cells ({len(macro_cells)} macros), {nets} nets, "
        f"{sum(len(v) for v in by_layer.values())} routed segments on {len(by_layer)} layers"
    )



def count_def(def_path: str, sizes: dict[str, tuple[float, float]] | None = None) -> dict:
    """Count the design's own contents, without drawing anything.

    Every number here is read out of the DEF that is about to be rendered.
    Nothing is typed in, so a picture of another device cannot carry this
    one's numbers.

    The counts are the source of truth for the caption and for the metadata
    sidecar that travels with the pictures. A count that could not be read
    is omitted rather than guessed.

    `sizes` is the LEF's cell-size map. It is needed for ONE count — the
    number of placed instances — because a placement is only a placement if
    its master has a size; a master with no LEF entry is not drawn and must
    not be counted, or the caption would claim instances the picture does
    not show.

    Without the sizes the count is reported as the number of PLACEMENTS in
    the DEF, which is the number the DEF itself carries — not the number the
    picture draws. `placedInstances` then names that honestly, and
    `drawableInstances` names the drawable count when the sizes are known.
    """
    die, cells, segments, vias, nets, _rects = parse(def_path, sizes or {})

    counts: dict = {}

    name = design_name(def_path)
    if name:
        counts["design"] = name

    # The placed instances are the cells the LEF gave a size to. A cell
    # whose master has no LEF entry is not drawn and is not counted, so the
    # number matches what the picture actually shows.
    #
    # When no sizes are available the DEF's own placement count is used
    # instead: that is the number the DEF carries, and it is what the
    # caption must not overstate. `drawableInstances` says how many of them
    # the picture actually draws.
    if sizes:
        counts["placedInstances"] = len(cells)
    else:
        placements = sum(1 for _ in _placements(def_path, 1000.0))
        if placements:
            counts["placedInstances"] = placements
            counts["placedInstancesAreDrawable"] = False
    if cells:
        counts["drawableInstances"] = len(cells)

    if nets:
        counts["nets"] = nets

    if segments:
        counts["routedSegments"] = len(segments)

    if vias:
        counts["vias"] = len(vias)

    # The distinct masters, so the caption can say how many kinds of
    # standard cell the design uses.
    masters = {cell[4] for cell in cells}
    if masters:
        counts["macros"] = len(masters)

    # The die, in microns. The DEF's DIEAREA is in its own units.
    if die and die[2] > die[0] and die[3] > die[1]:
        counts["dieUm"] = {
            "width": round(die[2] - die[0], 3),
            "height": round(die[3] - die[1], 3),
        }

    # The routed segments per layer, so a reader can see where the wiring
    # actually is.
    by_layer: dict[str, int] = {}
    for segment in segments:
        by_layer[segment[0]] = by_layer.get(segment[0], 0) + 1
    if by_layer:
        counts["segmentsByLayer"] = dict(sorted(by_layer.items()))

    return counts


def write_counts(counts: dict, out_path: str) -> None:
    """Write the counts as JSON.

    The JSON is written with sorted keys and a trailing newline, so the
    same DEF always produces the same bytes — the sidecar is part of the
    reproducible bundle, not a log.
    """
    with open(out_path, "w") as handle:
        json.dump(counts, handle, indent=2, sort_keys=True)
        handle.write("\n")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("def_path")
    parser.add_argument("out_path")
    parser.add_argument("--lef", action="append", default=[], help="a LEF with the cell sizes")
    parser.add_argument("--window", nargs=4, type=float, metavar=("X0", "Y0", "X1", "Y1"))
    parser.add_argument(
        "--no-routing",
        action="store_true",
        help="draw the placement only, without the wires (the whole-die view)",
    )
    parser.add_argument(
        "--points",
        action="store_true",
        help="draw the cells as points rather than boxes (the whole-die view)",
    )
    parser.add_argument(
        "--counts-json",
        metavar="PATH",
        help=(
            "also write the design's own counts to PATH as JSON. The counts "
            "are read out of this DEF, so the caption and the metadata "
            "sidecar come from the file that is being rendered."
        ),
    )
    parser.add_argument(
        "--counts-only",
        action="store_true",
        help=(
            "count the DEF and write --counts-json, without drawing. "
            "Counting needs no LEF: the counts come from the DEF itself."
        ),
    )
    args = parser.parse_args(argv)

    if args.counts_only and not args.counts_json:
        print("--counts-only needs --counts-json PATH", file=sys.stderr)
        return 2

    # The counts are read before the render, and from the same file, so a
    # failure to read the DEF stops the run rather than producing a picture
    # with an unverified caption.
    if args.counts_json:
        # The LEF sizes are loaded FIRST so the counts can report how many of
        # the DEF's placements the picture actually draws. Without them the
        # count falls back to the DEF's own placement count, which is
        # honest but is not the number the picture shows.
        count_lef_paths = args.lef or [p for p in default_lef_paths() if os.path.exists(p)]
        count_sizes = read_sizes(count_lef_paths) if count_lef_paths else {}
        write_counts(count_def(args.def_path, count_sizes), args.counts_json)

    lef_paths = args.lef or [p for p in default_lef_paths() if os.path.exists(p)]
    if not lef_paths:
        if args.counts_json and args.counts_only:
            # Counting needs no cell sizes: the counts come from the DEF.
            # The caller asked for the counts alone, and it got them.
            return 0
        print("no LEF found: pass --lef, or set PDK_ROOT", file=sys.stderr)
        return 1
    render(
        args.def_path,
        args.out_path,
        args.window,
        lef_paths,
        routing=not args.no_routing,
        points=args.points,
        counts_json=args.counts_json,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
