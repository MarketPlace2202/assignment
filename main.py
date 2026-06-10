import os
import argparse
import sys
import re

from Task.utility.logger import setup_logger
from Task.extractor.pdf_processor import PDFProcessor
from Task.extractor.table_extractor import TableExtractor
from Task.extractor.ocr_processor import OCRProcessor
from Task.extractor.table_merger import TableMerger
from Task.extractor.data_cleaner import DataCleaner
from Task.extractor.exporter import Exporter

def main():
    parser = argparse.ArgumentParser(description="PDF Table Extraction CLI Tool")
    parser.add_argument("--input", default="Task/docs", help="Path to input PDF file or folder containing PDFs")
    parser.add_argument("--output", default="Task/output", help="Path to output folder for extracted tables")
    args = parser.parse_args()

    # Initialize logger
    logger = setup_logger()
    logger.info("=" * 60)
    logger.info("Initializing PDF Table Extractor Pipeline...")
    logger.info(f"Input: {args.input}")
    logger.info(f"Output: {args.output}")

    input_path = args.input
    output_dir = args.output

    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)

    # Locate PDF files
    pdf_files = []
    if os.path.isfile(input_path):
        if input_path.lower().endswith(".pdf"):
            pdf_files.append(input_path)
    elif os.path.isdir(input_path):
        for f in os.listdir(input_path):
            # Process files ending with .pdf, ignoring the challenge brief itself
            if f.lower().endswith(".pdf") and f != "Interview_Task.pdf":
                pdf_files.append(os.path.join(input_path, f))
    else:
        logger.error(f"Error: Input path '{input_path}' is not a valid file or directory.")
        sys.exit(1)

    if not pdf_files:
        logger.warning("No PDF files found to process.")
        return

    logger.info(f"Found {len(pdf_files)} PDF file(s) to process.")

    # Initialize extraction pipeline components
    pdf_processor = PDFProcessor()
    table_extractor = TableExtractor()
    ocr_processor = OCRProcessor()
    table_merger = TableMerger()
    data_cleaner = DataCleaner()
    exporter = Exporter()

    for pdf_path in sorted(pdf_files):
        doc_name = os.path.basename(pdf_path)
        doc_id = os.path.splitext(doc_name)[0]
        logger.info("-" * 60)
        logger.info(f"Starting processing of: {doc_name}")

        try:
            pdf = pdf_processor.load_pdf(pdf_path)
            total_pages = pdf_processor.get_total_pages(pdf)
            logger.info(f"Loaded '{doc_name}' containing {total_pages} page(s).")

            raw_tables = []
            for page_idx in range(total_pages):
                page = pdf_processor.get_page(pdf, page_idx)
                
                # Check if page contains extractable text
                if pdf_processor.is_scanned_page(page):
                    logger.info(f"Page {page_idx + 1} detected as Scanned. Rendering page and running OCR...")
                    image = ocr_processor.convert_page_to_image(page)
                    page_tables = ocr_processor.extract_table_from_ocr(image)
                    for t in page_tables:
                        t['page_start'] = page_idx + 1
                        t['page_end'] = page_idx + 1
                    raw_tables.extend(page_tables)
                else:
                    logger.info(f"Page {page_idx + 1} detected as Digital. Extracting table layout...")
                    page_tables = table_extractor.extract_tables(page)
                    raw_tables.extend(page_tables)

            pdf.close()

            # Merge tables across pages (continuation detection)
            logger.info(f"Extracted {len(raw_tables)} raw table segment(s). Finding continuations...")
            merged_tables = table_merger.merge_tables(raw_tables)
            logger.info(f"Consolidated into {len(merged_tables)} logical table(s).")

            # Clean columns and row data
            cleaned_tables = []
            for t in merged_tables:
                cleaned_cols = data_cleaner.clean_columns(t.get('columns', []))
                cleaned_rows = data_cleaner.clean_rows(t.get('rows', []))
                
                if not cleaned_cols and not cleaned_rows:
                    logger.info(f"Table '{t.get('title')}' is empty after cleaning; skipping.")
                    continue
                    
                cleaned_tables.append({
                    "table_id": t.get('table_id', 1),
                    "page_start": t.get('page_start', 1),
                    "page_end": t.get('page_end', 1),
                    "title": t.get('title', 'Table'),
                    "columns": cleaned_cols,
                    "rows": cleaned_rows
                })

            # Export formatting outputs
            if cleaned_tables:
                # 1) JSON export
                json_data = {
                    "document_id": doc_id,
                    "tables": cleaned_tables
                }
                json_file = os.path.join(output_dir, f"{doc_id}_tables.json")
                exporter.export_json(json_data, json_file)
                logger.info(f"Successfully exported JSON to: {json_file}")

                # 2) CSV export (per table)
                for t in cleaned_tables:
                    clean_title_fn = re.sub(r'[^a-zA-Z0-9]', '_', t['title'].lower()).strip('_')
                    if not clean_title_fn:
                        clean_title_fn = "table"
                    csv_file = os.path.join(output_dir, f"{doc_id}_{clean_title_fn}_table_{t['table_id']}.csv")
                    exporter.export_csv(t, csv_file)
                    logger.info(f"Successfully exported CSV to: {csv_file}")

                # 3) Excel workbook export (all tables)
                excel_file = os.path.join(output_dir, f"{doc_id}_tables.xlsx")
                exporter.export_excel(cleaned_tables, excel_file)
                logger.info(f"Successfully exported Excel to: {excel_file}")
            else:
                logger.warning(f"No tables could be extracted from '{doc_name}'.")

        except Exception as e:
            logger.error(f"An error occurred while processing '{doc_name}': {e}", exc_info=True)

    logger.info("=" * 60)
    logger.info("PDF Table Extraction Pipeline run complete.")

if __name__ == "__main__":
    main()