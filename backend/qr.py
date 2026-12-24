"""Draws a QR code as an SVG picture, written by hand so no extra package is needed.

A QR code is a grid of dark and light squares:
  1. the text becomes bytes, then bits
  2. Reed-Solomon adds spare bytes, so a scratched code can still be read
  3. the bits are laid out in a zigzag around fixed patterns the camera looks for
  4. a mask flips some squares, so there are no large blank areas

Only what a short web link needs is supported: byte mode, medium error correction
(about 15% damage) and sizes 1 to 6, which is up to 106 characters.
"""
# size: (spare bytes per block, blocks, data bytes per block), from the QR standard
SIZES = {1: (10, 1, 16), 2: (16, 1, 28), 3: (26, 1, 44), 4: (18, 2, 32), 5: (24, 2, 43), 6: (16, 4, 27)}

# Lookup tables for multiplying in the 256-number field that Reed-Solomon uses.
EXP, LOG = [0] * 512, [0] * 256
_x = 1
for _i in range(255):
    EXP[_i], LOG[_x] = _x, _i
    _x = (_x << 1) ^ (0x11D if _x & 0x80 else 0)
for _i in range(255, 512):
    EXP[_i] = EXP[_i - 255]


def _multiply(a, b):
    return EXP[LOG[a] + LOG[b]] if a and b else 0


def _spare_bytes(data, count):
    """The remainder of dividing the data by a fixed polynomial (Reed-Solomon)."""
    divisor = [1]
    for i in range(count):
        divisor = [a ^ _multiply(b, EXP[i]) for a, b in zip(divisor + [0], [0] + divisor)]
    remainder = list(data) + [0] * count
    for i in range(len(data)):
        factor = remainder[i]
        for j, value in enumerate(divisor):
            remainder[i + j] ^= _multiply(value, factor)
    return remainder[-count:]


def _codewords(data, size):
    spare, blocks, length = SIZES[size]
    bits = "0100" + f"{len(data):08b}" + "".join(f"{byte:08b}" for byte in data)
    bits += "0" * min(4, blocks * length * 8 - len(bits))
    bits += "0" * (-len(bits) % 8)
    words = [int(bits[i:i + 8], 2) for i in range(0, len(bits), 8)]
    words += [(0xEC, 0x11)[i % 2] for i in range(blocks * length - len(words))]
    parts = [words[i * length:(i + 1) * length] for i in range(blocks)]
    spares = [_spare_bytes(part, spare) for part in parts]
    # Blocks are mixed together, so one scratch damages each block only a little.
    return [byte for group in (parts, spares) for column in zip(*group) for byte in column]


def matrix(text):
    """Rows of True (dark) and False (light)."""
    data = text.encode()
    size = next((s for s, (_, blocks, length) in SIZES.items() if len(data) + 2 <= blocks * length), None)
    if size is None:
        raise ValueError("The link is too long for a QR code.")
    n = 17 + 4 * size
    grid = [[None] * n for _ in range(n)]

    def square(row, column, radius, rings):
        for r in range(row - radius, row + radius + 1):
            for c in range(column - radius, column + radius + 1):
                if 0 <= r < n and 0 <= c < n:
                    grid[r][c] = max(abs(r - row), abs(c - column)) in rings

    for row, column in ((3, 3), (3, n - 4), (n - 4, 3)):
        square(row, column, 4, (0, 1, 3))      # the three big corner squares
    if size > 1:
        square(n - 7, n - 7, 2, (0, 2))        # the small square that shows tilt
    for i in range(8, n - 8):
        grid[6][i] = grid[i][6] = i % 2 == 0   # the dotted ruler lines

    # Format: error correction M (00) and mask 0 (000), protected by the BCH code below.
    code = 0b101010000010010
    for i in range(15):
        bit = bool(code >> i & 1)
        row = i if i < 6 else i + 1 if i < 8 else n - 15 + i
        column = n - 1 - i if i < 8 else 7 if i == 8 else 14 - i
        grid[row][8] = bit
        grid[8][column] = bit
    grid[n - 8][8] = True

    bits = iter("".join(f"{byte:08b}" for byte in _codewords(data, size)))
    upwards = True
    for right in [*range(n - 1, 6, -2), 5, 3, 1]:  # two columns at a time, skipping the ruler
        for row in (range(n - 1, -1, -1) if upwards else range(n)):
            for column in (right, right - 1):
                if grid[row][column] is None:
                    grid[row][column] = (next(bits, "0") == "1") != ((row + column) % 2 == 0)
        upwards = not upwards
    return grid


def svg(text):
    """The code with the 4-square white border that scanners need."""
    grid = matrix(text)
    n = len(grid) + 8
    dark = "".join(f"M{c + 4} {r + 4}h1v1h-1z" for r, row in enumerate(grid) for c, on in enumerate(row) if on)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n} {n}" width="{n * 10}" height="{n * 10}" '
            f'shape-rendering="crispEdges"><path fill="#fff" d="M0 0h{n}v{n}H0z"/><path d="{dark}"/></svg>')
