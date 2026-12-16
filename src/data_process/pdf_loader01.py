
'''
Loading pdf files through local directory
'''
def load_pdf_files(directory):

    # get pdf names in asceding order
    pdf_files = sorted(directory.glob("*.pdf"))
    return pdf_files
