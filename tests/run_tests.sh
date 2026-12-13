#!/usr/bin/env bash
# Builds a sample book, renders it with LibreOffice, and runs every script against it. Also checks that the seeded
# ordering is identical across two runs. Needs: python3, python-docx, LibreOffice (soffice), poppler-utils.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; s="$here/../scripts"; t="$(mktemp -d)"
python3 "$here/make_sample.py" "$t/sample.docx"
python3 "$s/check_docx.py" "$t/sample.docx"
soffice --headless --convert-to 'pdf:writer_pdf_Export:{"IsSkipEmptyPages":{"type":"boolean","value":"false"}}' --outdir "$t" "$t/sample.docx" >/dev/null 2>&1
printf 'Opening Division One\nOpening Division Two\nGlossary\n' > "$t/recto.txt"
python3 "$s/check_pdf.py" "$t/sample.pdf" --trim 6x9 --recto-starts "$t/recto.txt" || true   # the bare sample may end on an odd page
main=$(python3 - "$t/sample.pdf" <<'P'
import subprocess,sys
pages=subprocess.run(['pdftotext','-layout',sys.argv[1],'-'],capture_output=True,text=True).stdout.split('\f')
print(next(i+1 for i,p in enumerate(pages) if 'Opening Division One' in p))
P
)
echo '[{"text":"Preface","page":"iii"},{"text":"Opening Division One","page":"1"}]' > "$t/toc.json"
python3 "$s/check_toc.py" "$t/sample.pdf" "$t/toc.json" --main-start "$main" || true
echo '[[24,150,0.375],[151,300,0.5]]' > "$t/bands.json"
python3 "$s/gutter.py" --bands "$t/bands.json" --pages 148 --current 0.375
echo '[{"id":"q1","key":"Correct","distractors":["Wrong one","Wrong two"]},{"id":"q2","key":"30 days","distractors":["10 days","60 days"]}]' > "$t/items.json"
a=$(python3 "$s/seeded_order.py" "$t/items.json" --seed test 2>/dev/null); b=$(python3 "$s/seeded_order.py" "$t/items.json" --seed test 2>/dev/null)
[ "$a" = "$b" ] && echo "seeded_order: identical across runs" || { echo "seeded_order: NOT deterministic"; exit 1; }
echo "done ($t)"
