"""
make_sample_formats.py
------------------------
Takes a handful of the generated .txt resumes and re-saves them as .pdf and
.docx too, so the demo dataset showcases all three formats the parser
supports. Run after generate_demo_dataset.py.
"""

import os
import glob
from docx import Document
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch

styles = getSampleStyleSheet()


def txt_to_docx(txt_path, docx_path):
    with open(txt_path) as f:
        lines = f.read().splitlines()
    doc = Document()
    for line in lines:
        doc.add_paragraph(line)
    doc.save(docx_path)


def txt_to_pdf(txt_path, pdf_path):
    with open(txt_path) as f:
        text = f.read()
    doc = SimpleDocTemplate(pdf_path, pagesize=letter,
                             topMargin=0.7 * inch, bottomMargin=0.7 * inch,
                             leftMargin=0.8 * inch, rightMargin=0.8 * inch)
    story = []
    for line in text.split("\n"):
        if line.strip() == "":
            story.append(Spacer(1, 8))
        else:
            story.append(Paragraph(line.replace("&", "&amp;"), styles["Normal"]))
    doc.build(story)


def main():
    txt_files = sorted(glob.glob("data/resumes/*.txt"))
    # convert the first 3 to docx and the next 3 to pdf, leave the rest as txt
    for path in txt_files[0:3]:
        docx_path = path.replace(".txt", ".docx")
        txt_to_docx(path, docx_path)
        os.remove(path)
        print("Converted to DOCX:", docx_path)

    for path in txt_files[3:6]:
        pdf_path = path.replace(".txt", ".pdf")
        txt_to_pdf(path, pdf_path)
        os.remove(path)
        print("Converted to PDF:", pdf_path)


if __name__ == "__main__":
    main()
