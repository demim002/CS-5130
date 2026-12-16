import pymupdf as fitz



'''
Convert each PDF to plain text.
'''
def extract_pdf_to_text(pdf_path):

    # open the pdf file
    doc = fitz.open(pdf_path)

    # setup container for each page content
    pages = []

    # read content and store to content container
    for page_number, page in enumerate(doc, start=1):

        # extrac text from pdf
        text = page.get_text("text")
        pages.append({
            "page": page_number,
            "text": text
        })

    doc.close()

    return pages