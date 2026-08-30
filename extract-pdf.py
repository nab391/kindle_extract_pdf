#!/usr/bin/env python3
"""Extract the embedded original PDF from a KFX ebook file, if present.

Usage:
    <venv python> extract-pdf.py <input.kfx> [--output DIR]

On success, writes "<title>.pdf" into the output directory (current working
directory by default, or the directory given via --output; created if it
does not exist yet) and prints "OK: <input> -> <output>" to stdout.

On failure (no embedded PDF resource, DRM-protected file, or any decode
error), prints an "error: ..." message to stderr and exits with a non-zero
status. No fallback conversion is attempted here by design; a different
tool handles files this one cannot process.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from kfxlib import YJ_Book, KFXDRMError, file_write_binary  # noqa: E402

INVALID_FILENAME_CHARS = re.compile(r'[\\/:*?"<>|\r\n\t]')


def sanitize_filename(name: str) -> str:
    name = INVALID_FILENAME_CHARS.sub("", name)
    name = name.strip().strip(".")
    return name or "untitled"


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("input", type=Path, help="path to the input .kfx file")
    parser.add_argument(
        "--output", type=Path, default=Path.cwd(),
        help="output directory for the extracted PDF (default: current directory)")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    input_path = args.input

    if not input_path.is_file():
        print(f"error: {input_path}: file not found", file=sys.stderr)
        return 1

    try:
        args.output.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        print(f"error: failed to create output directory {args.output}: {e}", file=sys.stderr)
        return 1

    try:
        book = YJ_Book(str(input_path))
        book.decode_book(retain_yj_locals=True)
    except KFXDRMError as e:
        print(f"error: {input_path.name}: DRM protected, cannot convert: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"error: {input_path.name}: failed to decode KFX: {e}", file=sys.stderr)
        return 1

    if not book.has_pdf_resource:
        print(f"error: {input_path.name}: no embedded PDF resource found", file=sys.stderr)
        return 1

    try:
        pdf_data = book.convert_to_pdf()
    except Exception as e:
        print(f"error: {input_path.name}: failed to extract embedded PDF: {e}", file=sys.stderr)
        return 1

    if not pdf_data:
        print(f"error: {input_path.name}: PDF extraction returned no data", file=sys.stderr)
        return 1

    title = None
    try:
        title = book.get_yj_metadata_from_book().title
    except Exception:
        title = None

    base_name = sanitize_filename(title) if title else input_path.stem
    output_path = args.output / f"{base_name}.pdf"

    try:
        file_write_binary(str(output_path), pdf_data)
    except Exception as e:
        print(f"error: {input_path.name}: failed to write {output_path}: {e}", file=sys.stderr)
        return 1

    print(f"OK: {input_path} -> {output_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
