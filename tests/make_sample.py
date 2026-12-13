#!/usr/bin/env python3
"""Build a small sample book (generic placeholder text) that follows the skill's page rules, for testing the scripts.
Front matter in lowercase roman, main matter restarting at arabic 1 on a recto, back matter continuing arabic,
every division opening on an odd page, mirror margins and odd/even headers on. Needs python-docx.
Usage: make_sample.py OUT.docx"""
import sys
from docx import Document
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches

def page_numbers(section, fmt, start=None):
    for old in section._sectPr.findall(qn('w:pgNumType')): section._sectPr.remove(old)   # add_section copies the previous one
    pg = OxmlElement('w:pgNumType'); pg.set(qn('w:fmt'), fmt)
    if start is not None: pg.set(qn('w:start'), str(start))
    section._sectPr.append(pg)

def footer_page_field(section):
    p = section.footer.paragraphs[0]; r = p.add_run()
    for tag, txt in (('begin', None), (None, ' PAGE '), ('end', None)):
        if tag:
            f = OxmlElement('w:fldChar'); f.set(qn('w:fldCharType'), tag); r._r.append(f)
        else:
            t = OxmlElement('w:instrText'); t.text = txt; r._r.append(t)

def setup(section):
    section.page_width, section.page_height = Inches(6), Inches(9)
    section.left_margin, section.right_margin = Inches(0.75), Inches(0.5)   # inside / outside with mirror margins
    section.top_margin = section.bottom_margin = Inches(0.75)
    section.different_first_page_header_footer = True                       # no head/folio on opening pages

doc = Document()
s = doc.settings.element
for tag in ('w:mirrorMargins', 'w:evenAndOddHeaders'): s.append(OxmlElement(tag))

front = doc.sections[0]; setup(front); page_numbers(front, 'lowerRoman', 1)
doc.add_paragraph('Sample Book Title').style = 'Title'
doc.add_page_break(); doc.add_paragraph('Copyright page placeholder.')
doc.add_page_break(); doc.add_heading('Contents', 1)
doc.add_heading('Preface', 1); doc.add_paragraph('Preface text. ' * 40)

def division(title, fmt=None, start=None, n=3):
    sec = doc.add_section(WD_SECTION.ODD_PAGE); setup(sec)
    page_numbers(sec, fmt or 'decimal', start)          # no start = continue the previous numbering
    footer_page_field(sec)
    doc.add_heading(title, 1)
    for _ in range(n): doc.add_paragraph('Body text for the sample book. ' * 30)

division('Opening Division One', 'decimal', 1)
division('Opening Division Two')
division('Glossary', n=1)
doc.save(sys.argv[1])
