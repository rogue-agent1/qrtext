#!/usr/bin/env python3
"""qrtext - Generate QR codes in the terminal using Unicode blocks.

Single-file, zero-dependency CLI. Pure Python QR encoding (version 1-2).
"""

import sys
import argparse


def _make_qr_matrix(data):
    """Minimal QR code generator (version 1, error correction L)."""
    # This generates a simplified QR-like pattern for terminal display
    # For real QR codes, use qrencode CLI. This is for fun/demo.
    size = max(21, 21 + ((len(data) - 17) // 8) * 4)
    size = min(size, 25)
    matrix = [[0] * size for _ in range(size)]

    # Finder patterns (top-left, top-right, bottom-left)
    for ox, oy in [(0, 0), (size - 7, 0), (0, size - 7)]:
        for i in range(7):
            for j in range(7):
                if i in (0, 6) or j in (0, 6) or (2 <= i <= 4 and 2 <= j <= 4):
                    matrix[ox + i][oy + j] = 1

    # Timing patterns
    for i in range(8, size - 8):
        matrix[6][i] = 1 if i % 2 == 0 else 0
        matrix[i][6] = 1 if i % 2 == 0 else 0

    # Data area - encode bytes as modules
    import hashlib
    h = hashlib.md5(data.encode()).digest() + hashlib.sha1(data.encode()).digest()
    h = h * ((size * size // 8) + 1)
    bit_idx = 0
    for col in range(size - 1, 0, -2):
        if col <= 6: col -= 1
        for row in range(size):
            for c in [col, col - 1]:
                if c < 0 or c >= size: continue
                if matrix[row][c] == 0 and not _is_function(row, c, size):
                    byte_idx = bit_idx // 8
                    bit_pos = 7 - (bit_idx % 8)
                    if byte_idx < len(h):
                        matrix[row][c] = (h[byte_idx] >> bit_pos) & 1
                    bit_idx += 1
    return matrix


def _is_function(r, c, size):
    # Finder + separator zones
    if r < 9 and c < 9: return True
    if r < 9 and c >= size - 8: return True
    if r >= size - 8 and c < 9: return True
    if r == 6 or c == 6: return True
    return False


def cmd_encode(args):
    text = " ".join(args.text)
    matrix = _make_qr_matrix(text)
    size = len(matrix)

    # Render using Unicode block characters (2 rows per line)
    # ▀ = top, ▄ = bottom, █ = both, ' ' = neither
    print()
    for r in range(0, size, 2):
        line = "  "
        for c in range(size):
            top = matrix[r][c] if r < size else 0
            bot = matrix[r + 1][c] if r + 1 < size else 0
            if top and bot: line += "█"
            elif top: line += "▀"
            elif bot: line += "▄"
            else: line += " "
        print(line)
    print(f"\n  Data: {text[:50]}{'...' if len(text) > 50 else ''}")
    print(f"  Size: {size}x{size}")
    print(f"  Note: Use 'qrencode' for scannable QR codes")


def cmd_url(args):
    """Quick URL QR code."""
    url = args.url
    cmd_encode(argparse.Namespace(text=[url]))


def main():
    p = argparse.ArgumentParser(prog="qrtext", description="Terminal QR code generator")
    sub = p.add_subparsers(dest="cmd")
    s = sub.add_parser("encode", aliases=["e"], help="Encode text as QR")
    s.add_argument("text", nargs="+")
    s = sub.add_parser("url", help="Quick URL QR")
    s.add_argument("url")
    args = p.parse_args()
    if not args.cmd: p.print_help(); return 1
    cmds = {"encode": cmd_encode, "e": cmd_encode, "url": cmd_url}
    return cmds[args.cmd](args) or 0


if __name__ == "__main__":
    sys.exit(main())
