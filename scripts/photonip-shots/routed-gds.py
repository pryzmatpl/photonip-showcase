#!/usr/bin/env python3
"""Render a routed GDS to PNG: the die as it comes out of the metal stack.

This is the *photographic* view of a placed-and-routed die — the real metal
shapes, from the GDS the flow wrote, drawn with the palette the flow itself
uses (the same one `harden/def2gds.py` renders with).

    python3 routed-gds.py <top_routed.gds> <out.png> [--box x0 y0 x1 y1]

The optional box is in micrometres and zooms into a region of the die.

KLayout's layout viewer renders without a GUI, so this runs headless. The
same `klayout` module's `db` and `lay` interfaces come with the `klayout`
binary.
"""

import argparse
import sys

import klayout.db as db
import klayout.lay as lay

# The IHP SG13G2 layers, in the GDS numbering the flow's own converter writes.
# The colours are the ones `harden/def2gds.py` uses.
METALS = {
    (8, 0): 0x4A7FD4,  # Metal1
    (10, 0): 0x4AA9D4,  # Metal2
    (30, 0): 0x43C2C2,  # Metal3
    (50, 0): 0x4ECF9C,  # Metal4
    (67, 0): 0x8FCE53,  # Metal5
    (126, 0): 0xD4B24A,  # TopMetal1
}
VIAS = {
    (19, 0): 0x9AA4B2,  # Via1
    (29, 0): 0x9AA4B2,  # Via2
    (49, 0): 0x9AA4B2,  # Via3
    (66, 0): 0x9AA4B2,  # Via4
    (125, 0): 0xD4B24A,  # TopVia1
}
OTHER = {
    (6, 0): 0x9AA4B2,  # Cont
}


def render(gds_path: str, out_path: str, box, size: int, style: str) -> None:
    view = lay.LayoutView()
    view.load_layout(gds_path, 0)
    view.set_config("background-color", "#0a0c10")
    view.set_config("grid-visible", "false")
    view.set_config("text-visible", "false")

    # In the "depth" style the upper metals are drawn as outlines, so the
    # structure under them shows through; in the "flow" style every metal is
    # filled, which is how `harden/def2gds.py` draws it. "stack" fills the
    # lower three and leaves the upper ones as outlines.
    solid = {
        "flow": set(METALS),
        "depth": {(8, 0)},
        "stack": {(8, 0), (10, 0), (30, 0)},
    }[style]

    layers = view.begin_layers()
    while not layers.at_end():
        properties = layers.current()
        key = (properties.source_layer, properties.source_datatype)
        if key in METALS:
            properties.frame_color = METALS[key]
            properties.fill_color = METALS[key]
            properties.transparent = key not in solid
            properties.visible = True
            properties.width = 1
            properties.dither_pattern = 4 if key in solid else 1
        elif key in VIAS:
            properties.frame_color = VIAS[key]
            properties.fill_color = VIAS[key]
            properties.transparent = True
            properties.visible = True
            properties.width = 1
            properties.dither_pattern = 1
        elif key in OTHER:
            properties.frame_color = OTHER[key]
            properties.fill_color = OTHER[key]
            properties.transparent = True
            properties.visible = True
            properties.width = 1
        else:
            properties.visible = False
        layers.next()

    view.max_hier()
    if box:
        # The view's boxes are in micrometres.
        view.zoom_box(db.DBox(*box))
        view.save_image(out_path, size, size)
    else:
        view.save_image_with_options(out_path, size, size, 1, 2, 0, db.DBox())
    print(f"wrote {out_path}")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gds_path")
    parser.add_argument("out_path")
    parser.add_argument("--box", nargs=4, type=float, metavar=("X0", "Y0", "X1", "Y1"))
    parser.add_argument("--size", type=int, default=2400)
    parser.add_argument(
        "--style",
        choices=("flow", "depth", "stack"),
        default="flow",
        help="flow: every metal filled; stack: the lower three filled; depth: only Metal1",
    )
    args = parser.parse_args(argv)
    render(args.gds_path, args.out_path, args.box, args.size, args.style)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
