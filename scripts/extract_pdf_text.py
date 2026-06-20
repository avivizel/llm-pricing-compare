"""Extract text from llms 2.pdf for inspection."""
from pathlib import Path

import fitz

pdf_path = Path(__file__).resolve().parent.parent / "llms 2.pdf"
out_path = Path(__file__).resolve().parent.parent / "pdf_extract.txt"
doc = fitz.open(pdf_path)
parts = []
for page_num, page in enumerate(doc, start=1):
    parts.append(f"\n===== PAGE {page_num} =====\n")
    parts.append(page.get_text())
out_path.write_text("".join(parts), encoding="utf-8")
print(f"Wrote {len(doc)} pages to {out_path}")
