#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast.

Writes one picture of a finished, plated one-egg breakfast to ``entry.png``
in the output folder. The picture lives in ``assets/`` next to this file and
is copied byte for byte. Standard library only, no network, no arguments.
"""
import os
import sys

MAX_BYTES = 1_048_576  # 1 MiB gate
OUTPUT_NAME = "entry.png"
ASSET_NAMES = ("plate.png", "plate.jpg")
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
JPEG_MAGIC = b"\xff\xd8\xff"


def output_dir():
    """Output folder from MAKEFUN_OUTPUT_DIR, falling back to /output."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip() or "/output"


def find_asset():
    """Path of the picture in the assets folder next to this file."""
    assets = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
    for name in ASSET_NAMES:
        path = os.path.join(assets, name)
        if os.path.isfile(path):
            return path
    raise FileNotFoundError("no plate.png or plate.jpg in " + assets)


def image_kind(data):
    """Return 'PNG' or 'JPEG' from the magic bytes, or None."""
    if data.startswith(PNG_MAGIC):
        return "PNG"
    if data.startswith(JPEG_MAGIC):
        return "JPEG"
    return None


def load_picture(path):
    """Read the asset and check signature and size."""
    with open(path, "rb") as handle:
        data = handle.read()
    if not data:
        raise ValueError("asset is empty: " + path)
    kind = image_kind(data)
    if kind is None:
        raise ValueError("asset is neither PNG nor JPEG: " + path)
    if len(data) > MAX_BYTES:
        raise ValueError("asset is %d bytes, over the %d byte limit" % (len(data), MAX_BYTES))
    return data, kind


def write_and_verify(data, folder):
    """Write the exact bytes to entry.png, then read the file back and compare."""
    if os.path.exists(folder) and not os.path.isdir(folder):
        raise NotADirectoryError("output path is not a folder: " + folder)
    os.makedirs(folder, exist_ok=True)  # never touches permissions or owner
    target = os.path.join(folder, OUTPUT_NAME)
    if os.path.isdir(target):
        raise IsADirectoryError("cannot write over a folder: " + target)
    with open(target, "wb") as handle:
        handle.write(data)
        handle.flush()
    with open(target, "rb") as handle:
        written = handle.read()
    if written != data:
        raise IOError("read-back of %s does not match the asset" % target)
    return target


def main():
    try:
        data, kind = load_picture(find_asset())
        target = write_and_verify(data, output_dir())
    except (OSError, ValueError) as error:
        print("error: %s" % error, file=sys.stderr)
        return 1
    print("wrote %s (%s, %d bytes)" % (target, kind, len(data)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
