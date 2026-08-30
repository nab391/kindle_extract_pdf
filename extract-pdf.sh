#!/bin/bash
VENV_PY="./.venv/bin/python"

# PDFを抽出
for f in */*/*.kfx; do
    "$VENV_PY" extract-pdf.py "$f" --output extracted_pdfs
done

