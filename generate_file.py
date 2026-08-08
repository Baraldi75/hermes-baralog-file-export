#!/usr/bin/env python3
"""
Gera arquivos para download no dashboard baralog, expostos via
https://baralog.openmundi.com.br/downloads/<arquivo>

Uso:
  python3 generate_file.py --format xlsx --name relatorio --title "Relatório" \
      --headers "Col1,Col2" --rows "a,b|c,d"
  python3 generate_file.py --format docx --name doc --title "Doc" --paragraphs "txt1|txt2"
  python3 generate_file.py --format csv  --name dados --headers "A,B" --rows "1,2|3,4"
  python3 generate_file.py --format txt  --name notas --text "linha1\nlinha2"
  python3 generate_file.py --format pdf  --name relatorio --title "Relatório" --text "conteudo..."

Formatos suportados: xlsx, docx, csv, txt, pdf
Saída: /root/baralog-downloads/<name>.<ext>
Retorna o caminho e a URL pública de download.
"""
import argparse, csv, os, sys

OUT_DIR = "/var/www/baralog-downloads"
PUBLIC_BASE = "https://baralog.openmundi.com.br/downloads"

def ensure_dir():
    os.makedirs(OUT_DIR, exist_ok=True)

def parse_rows(rows):
    if not rows:
        return []
    return [r.split("|") if "|" in r else [r] for r in rows.split("||")]

def gen_xlsx(name, title, headers, rows):
    from openpyxl import Workbook
    from openpyxl.styles import Font
    wb = Workbook(); ws = wb.active
    if title:
        ws.append([title]); ws["A1"].font = Font(bold=True, size=14)
    hdr = headers.split(",") if headers else []
    if hdr: ws.append(hdr)
    for r in parse_rows(rows):
        ws.append(r)
    path = os.path.join(OUT_DIR, f"{name}.xlsx")
    wb.save(path); return path

def gen_docx(name, title, paragraphs):
    from docx import Document
    d = Document()
    if title: d.add_heading(title, level=1)
    for p in (paragraphs or "").split("|"):
        if p.strip(): d.add_paragraph(p)
    path = os.path.join(OUT_DIR, f"{name}.docx")
    d.save(path); return path

def gen_csv(name, headers, rows):
    path = os.path.join(OUT_DIR, f"{name}.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if headers: w.writerow(headers.split(","))
        for r in parse_rows(rows): w.writerow(r)
    return path

def gen_txt(name, text):
    path = os.path.join(OUT_DIR, f"{name}.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text or "")
    return path

def gen_pdf(name, title, text):
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    path = os.path.join(OUT_DIR, f"{name}.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4)
    styles = getSampleStyleSheet(); elems = []
    if title: elems.append(Paragraph(title, styles["Title"]))
    for p in (text or "").split("\n"):
        if p.strip(): elems.append(Paragraph(p, styles["BodyText"]))
        else: elems.append(Spacer(1, 8))
    doc.build(elems); return path

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--format", required=True, choices=["xlsx","docx","csv","txt","pdf"])
    ap.add_argument("--name", required=True)
    ap.add_argument("--title", default="")
    ap.add_argument("--headers", default="")
    ap.add_argument("--rows", default="")
    ap.add_argument("--paragraphs", default="")
    ap.add_argument("--text", default="")
    a = ap.parse_args()
    ensure_dir()
    fmt = a.format
    if fmt == "xlsx": path = gen_xlsx(a.name, a.title, a.headers, a.rows)
    elif fmt == "docx": path = gen_docx(a.name, a.title, a.paragraphs)
    elif fmt == "csv": path = gen_csv(a.name, a.headers, a.rows)
    elif fmt == "txt": path = gen_txt(a.name, a.text)
    elif fmt == "pdf": path = gen_pdf(a.name, a.title, a.text)
    else:
        print("formato invalido"); sys.exit(1)
    url = f"{PUBLIC_BASE}/{os.path.basename(path)}"
    print(f"ARQUIVO: {path}")
    print(f"URL: {url}")

if __name__ == "__main__":
    main()
