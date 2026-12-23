"""Reference layouts. All coordinates are body minima in U, never fine voxels."""

from itertools import product


def seat(arms):
    row = "H5" if arms else "R5"
    return [
        (row, 0, 0, 2, "-Y+X"),
        (row, 4, 0, 2, "+Y-X"),
        *(("D3", 1, y, 2, "+X+Y") for y in range(5)),
        *(("S2", x, y, 0, "-Z+Y") for x, y in product((0, 4), repeat=2)),
    ]


def chair():
    return [
        *seat(True),
        *(("D2", x, y, 3, "+Z+Y") for x, y in product((0, 4), repeat=2)),
        *(("H5", x, 0, 5, "+Y-X") for x in (0, 4)),
        ("D3", 1, 4, 5, "+X+Y"),
        *(("D2", x, 4, 6, "+Z+Y") for x in (0, 4)),
        ("R5", 0, 4, 8, "+X+Y"),
    ]


def plane():
    # A short nose, vertical propeller, staggered roots, two skids and a tailplane.
    rows = [
        ("H5", 7, 5, 3, "+Y-X"),
        ("S1", 7, 4, 4, "+Z+Y"),
        ("S2", 7, 14, 4, "+Z+Y"),
        ("H5", 7, 10, 3, "+Y-X"),
        ("S2", 7, 0, 4, "+Z+Y"),
        ("S2", 7, 0, 1, "-Z+Y"),
        *(("R5", x, 1, 0, "+Y+X" if x == 3 else "-Y-X") for x in (3, 11)),
    ]
    for z in (3, 6):
        rows += [
            ("H5", 7, 0 if z == 3 else 1, z, "+Y-X"),
            *(("H5", x, 1, z, "+Y-X") for x in (3, 11)),
            *(("D3", x, y, z, "+X+Y") for x in (4, 8) for y in (1, 2, 3, 5) if y < 4 or z == 3),
            ("S2", 1, 1, z, "-X+Y"),
            ("S2", 1, 2, z, "-X+Y"),
            ("S1", 2, 3, z, "-X+Y"),
            ("S2", 12, 1, z, "+X+Y"),
            ("S2", 12, 2, z, "+X+Y"),
            ("S1", 12, 3, z, "+X+Y"),
        ]
    for x in (3, 11):
        rows.append(("R5", x, 6, 3, "+Y-X" if x == 11 else "-Y+X"))
    rows += [("D3", x, y, 3, "+X+Y") for x, y in product((4, 8), (6, 10))]
    for y, n in ((13, 2), (14, 1)):
        rows += [(f"S{n}", 7 - n, y, 3, "-X+Y"), (f"S{n}", 8, y, 3, "+X+Y")]
    rows += [("D2", x, y, z, "+Z+Y") for x, y, z in product((3, 11), (1, 5), (1, 4))]
    return rows


def pavilion():
    # Side rails with balustrades, projecting eaves, five uprights forming a ridge.
    rows = [("H5", 5, 0, 0, "+Y+X")]
    for x in (2, 8):
        rows += [("R5", x, 0, 0, "-Y-X" if x == 8 else "+Y+X"), ("H5", x, 0, 3, "+Y+Z"), ("H5", x, 0, 7, "+Y+X")]
        rows += [("D2", x, y, 1, "+Z+Y") for y in (0, 4)]
        rows += [("S1", x, y, 2, "-Z+Y") for y in (1, 2, 3)]
        rows += [("D3", x, y, 4, "+Z+Y") for y in (0, 4)]
    for y in range(5):
        n = 2 if y in (0, 4) else 1
        rows += [
            ("D2", 3, y, 0, "+X+Y"),
            ("D2", 6, y, 0, "+X+Y"),
            ("H5", 5, y, 7, "+Z+X"),
            ("D2", 3, y, 7, "+X+Y"),
            ("D2", 6, y, 7, "+X+Y"),
            (f"S{n}", 2 - n, y, 7, "-X+Y"),
            (f"S{n}", 9, y, 7, "+X+Y"),
        ]
        for z, n in ((8, 2), (9, 2), (10, 1)):
            rows += [(f"S{n}", 5 - n, y, z, "-X+Y"), (f"S{n}", 6, y, z, "+X+Y")]
    rows += [("S1", 5, -1, 11, "-Y+X"), ("S1", 5, 5, 11, "+Y+X")]
    return [(k, x, y + 1, z, r) for k, x, y, z, r in rows]


def collection():
    return {
        "chair": ("扶手椅", chair()),
        "plane": ("双翼飞机", plane()),
        "pavilion": ("中式小亭", pavilion()),
        "stool": ("方凳", seat(False)),
    }
