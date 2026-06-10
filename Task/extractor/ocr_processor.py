import re
import pytesseract
from PIL import Image
from Task.utility.helpers import clean_title

class OCRProcessor:

    def convert_page_to_image(self, page):
        """
        Converts a pdfplumber page to a PIL Image.
        """
        # Render page to image at 150 DPI for good OCR quality
        im = page.to_image(resolution=150)
        return im.original

    def perform_ocr(self, image):
        """
        Performs OCR on a PIL Image and returns the extracted text.
        """
        return pytesseract.image_to_string(image)

    def extract_table_from_ocr(self, image):
        """
        Extracts structured tables from the image using OCR text layout parser.
        """
        # Use --psm 6 (assume a single uniform block of text) to preserve column spacing
        ocr_text = pytesseract.image_to_string(image, config='--psm 6')
        return self.parse_table_from_text(ocr_text)

    def parse_table_from_text(self, text):
        """
        Parses whitespace-aligned columns from raw text to identify table structures.
        """
        lines = text.split('\n')
        table_candidates = []
        current_table = []

        for idx, line in enumerate(lines):
            line_str = line.strip()
            if not line_str:
                if current_table:
                    table_candidates.append(current_table)
                    current_table = []
                continue

            # Split on two or more consecutive whitespace characters to separate columns
            cells = re.split(r'\s{2,}', line_str)
            
            # A valid table row has at least 2 columns and none of the columns are overly long paragraphs
            is_table_row = len(cells) >= 2 and all(len(c) < 60 for c in cells)

            if is_table_row:
                current_table.append((idx, cells))
            else:
                if current_table:
                    table_candidates.append(current_table)
                    current_table = []

        if current_table:
            table_candidates.append(current_table)

        extracted_tables = []
        for t in table_candidates:
            # A table needs at least a header row and one data row
            if len(t) < 2:
                continue

            # Standardize columns by finding the max number of cells in any row
            col_counts = [len(row[1]) for row in t]
            max_cols = max(col_counts)

            # Pad rows with empty strings if they have fewer columns
            formatted_rows = []
            for _, cells in t:
                if len(cells) < max_cols:
                    cells = cells + [''] * (max_cols - len(cells))
                formatted_rows.append(cells)

            columns = formatted_rows[0]
            data_rows = formatted_rows[1:]

            # Try to identify a title in the lines preceding this table
            first_row_idx = t[0][0]
            title = "Table"
            for offset in range(1, 4):
                prev_idx = first_row_idx - offset
                if 0 <= prev_idx < len(lines):
                    prev_line = lines[prev_idx].strip()
                    # Check if the line looks like a title
                    if prev_line and any(kw in prev_line.lower() for kw in ["table", "ledger", "summary", "payments", "report"]):
                        title = clean_title(prev_line)
                        break

            extracted_tables.append({
                "title": title,
                "columns": columns,
                "rows": data_rows
            })

        return extracted_tables