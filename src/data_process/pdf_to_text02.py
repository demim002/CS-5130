import pymupdf as fitz



'''
Convert each PDF to plain text.
'''
def extract_pdf_to_text(pdf_path):

    doc = fitz.open(pdf_path)

    pages = []

    for page_number, page in enumerate(doc, start=1):

        text = page.get_text("text")

        pages.append({
            "page": page_number,
            "text": text
        })

    doc.close()

    return pages