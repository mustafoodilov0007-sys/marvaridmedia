"""Ikki skrinshot papkasini solishtiradi: har bir rasm uchun o'zgargan piksellar ulushi. Ishlatish: python -m tests.shots_diff eski yangi"""
import sys
from pathlib import Path

from PIL import Image, ImageChops


def main(a: Path, b: Path):
    for f in sorted(a.glob("*.png")):
        g = b / f.name
        if not g.exists():
            print(f"{f.name}: yangi papkada yo'q")
            continue
        x, y = Image.open(f).convert("RGB"), Image.open(g).convert("RGB")
        if x.size != y.size:
            print(f"{f.name}: o'lcham farq {x.size} -> {y.size}")
            continue
        d = ImageChops.difference(x, y).convert("L").point(lambda v: 255 if v > 24 else 0)
        n = sum(1 for v in d.getdata() if v)
        print(f"{f.name:34s} {100 * n / (x.size[0] * x.size[1]):6.2f}% o'zgargan")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
