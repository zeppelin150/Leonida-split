"""Block capitals for signs, as a five by seven grid of squares."""

ROWS = {
    "A": (14, 17, 17, 31, 17, 17, 17), "B": (30, 17, 17, 30, 17, 17, 30), "C": (14, 17, 16, 16, 16, 17, 14), "D": (30, 17, 17, 17, 17, 17, 30),
    "E": (31, 16, 16, 30, 16, 16, 31), "F": (31, 16, 16, 30, 16, 16, 16), "G": (14, 17, 16, 23, 17, 17, 15), "H": (17, 17, 17, 31, 17, 17, 17),
    "I": (14, 4, 4, 4, 4, 4, 14), "J": (7, 2, 2, 2, 2, 18, 12), "K": (17, 18, 20, 24, 20, 18, 17), "L": (16, 16, 16, 16, 16, 16, 31),
    "M": (17, 27, 21, 21, 17, 17, 17), "N": (17, 17, 25, 21, 19, 17, 17), "O": (14, 17, 17, 17, 17, 17, 14), "P": (30, 17, 17, 30, 16, 16, 16),
    "Q": (14, 17, 17, 17, 21, 18, 13), "R": (30, 17, 17, 30, 20, 18, 17), "S": (15, 16, 16, 14, 1, 1, 30), "T": (31, 4, 4, 4, 4, 4, 4),
    "U": (17, 17, 17, 17, 17, 17, 14), "V": (17, 17, 17, 17, 17, 10, 4), "W": (17, 17, 17, 21, 21, 21, 10), "X": (17, 17, 10, 4, 10, 17, 17),
    "Y": (17, 17, 17, 10, 4, 4, 4), "Z": (31, 1, 2, 4, 8, 16, 31),
}


def runs(bits):
    """Stretches of filled squares in one row: (first column, one past the last)."""
    out, start = [], None
    for col in range(6):
        on = col < 5 and bits >> (4 - col) & 1
        if on and start is None:
            start = col
        elif not on and start is not None:
            out.append((start, col))
            start = None
    return out


def write(b, paint, text, tall, place):
    """Draws text centred on the origin of place(across, up), which gives the 3D point."""
    unit = tall / 7
    left = -(len(text) * 6 - 1) * unit / 2
    for n, letter in enumerate(text):
        for row, bits in enumerate(ROWS.get(letter, ())):
            top = tall / 2 - row * unit
            for c0, c1 in runs(bits):
                u0, u1 = left + (n * 6 + c0) * unit, left + (n * 6 + c1) * unit
                b.face(paint, place(u0, top - unit), place(u1, top - unit), place(u1, top), place(u0, top))
