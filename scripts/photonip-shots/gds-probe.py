#!/usr/bin/env python3
"""What geometry is this GDS actually?

    python3 gds-probe.py <gds>

Prints the top cell, its bounding box, the total shape count, the per-layer
shape counts (every layer, not only the metals), and the instance count. The
question it answers is "which die is this?", so it counts the geometry rather
than trusting a filename or a manifest.
"""

from __future__ import annotations

import sys

import klayout.db as db


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        raise SystemExit("usage: gds-probe.py <gds>")
    layout = db.Layout()
    layout.read(argv[0])
    top = layout.top_cell()
    bbox = top.dbbox()
    print(f"file: {argv[0]}")
    print(f"topCell: {top.name}")
    print(f"bbox um: {bbox.left:.3f} {bbox.bottom:.3f} .. {bbox.right:.3f} {bbox.top:.3f}")
    print(f"size um: {bbox.width():.3f} x {bbox.height():.3f}")
    print(f"cells in layout: {layout.cells()}")
    instances = sum(1 for _ in top.each_inst())
    print(f"direct instances of the top cell: {instances}")

    total = 0
    per_layer = []
    for layer_index in layout.layer_indices():
        info = layout.get_info(layer_index)
        count = sum(1 for _ in layout.begin_shapes(top, layer_index).each())
        total += count
        if count:
            per_layer.append((info.layer, info.datatype, count))
    per_layer.sort()
    print(f"total shapes on the top cell: {total}")
    for layer, datatype, count in per_layer:
        print(f"  layer {layer}/{datatype}: {count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
