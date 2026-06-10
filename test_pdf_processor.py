from Task.extractor.pdf_processor import PDFProcessor

pdf_path = "Task/docs/doc_01.pdf"

processor = PDFProcessor()

pdf = processor.load_pdf(pdf_path)

print("Pages:", processor.get_total_pages(pdf))

page = processor.get_page(pdf, 1)

print("Scanned:", processor.is_scanned_page(page))
