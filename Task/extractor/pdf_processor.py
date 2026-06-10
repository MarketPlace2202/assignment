import pdfplumber


class PDFProcessor:

    def load_pdf(self, pdf_path):
        return pdfplumber.open(pdf_path)

    def get_total_pages(self, pdf):
        return len(pdf.pages)

    def get_page(self, pdf, page_number):
        return pdf.pages[page_number]

    def extract_text(self, page):
        return page.extract_text()

    def is_scanned_page(self, page):
        text = page.extract_text()
        return not text or len(text.strip()) == 0