import camelot
import pdfplumber
import re
from Task.utility.helpers import clean_title

class TableExtractor:

    def extract_tables(self, page):
        """
        Extracts tables from a digital pdfplumber page.
        Tries pdfplumber first (for bordered tables) and falls back to
        Camelot stream mode (for borderless tables) if no tables are found.
        """
        extracted = []
        pdf_path = page.pdf.stream.name
        page_num = page.page_number

        # 1. Try pdfplumber first (Bordered tables)
        tables = page.find_tables()
        if tables:
            for idx, t in enumerate(tables):
                rows = t.extract()
                if not rows or len(rows) < 2:
                    continue

                columns = rows[0]
                data_rows = rows[1:]

                # Extract title from text just above the table bbox
                bbox = t.bbox  # (x0, y0, x1, y1) top-left origin
                title = self.get_table_title(page, bbox)

                extracted.append({
                    "title": title or f"Table {idx + 1}",
                    "columns": columns,
                    "rows": data_rows,
                    "page_start": page_num,
                    "page_end": page_num
                })
        else:
            # 2. Try Camelot stream mode (Borderless tables)
            try:
                camelot_tables = camelot.read_pdf(pdf_path, flavor='stream', pages=str(page_num))
                for ct_idx, ct in enumerate(camelot_tables):
                    df = ct.df
                    if df.shape[1] < 2:
                        continue  # Skip single column text blocks

                    rows = df.values.tolist()
                    if not rows or len(rows) < 2:
                        continue

                    # Check if the title is embedded in row 0 of Camelot's result
                    title = ""
                    start_row = 0
                    first_row_non_empty = [c for c in rows[0] if str(c).strip()]
                    
                    if len(first_row_non_empty) == 1:
                        cell_val = first_row_non_empty[0]
                        # Verify if it resembles a title
                        if any(kw in cell_val.lower() for kw in ["table", "ledger", "summary", "payments", "report"]):
                            title = clean_title(cell_val)
                            start_row = 1  # Skip the title row for table data

                    cleaned_rows = rows[start_row:]
                    if len(cleaned_rows) < 2:
                        continue

                    columns = cleaned_rows[0]
                    data_rows = cleaned_rows[1:]

                    # Fallback title lookup using Camelot's bounding box coordinates
                    if not title:
                        cx0, cy0, cx1, cy1 = ct._bbox
                        H = page.height
                        px0 = cx0
                        py0 = H - cy1
                        px1 = cx1
                        py1 = H - cy0
                        title = self.get_table_title(page, (px0, py0, px1, py1))

                    extracted.append({
                        "title": title or f"Table {ct_idx + 1}",
                        "columns": columns,
                        "rows": data_rows,
                        "page_start": page_num,
                        "page_end": page_num
                    })
            except Exception:
                pass

        return extracted

    def get_table_title(self, page, bbox):
        """
        Locates the table title/header string by examining text directly above the table's bounding box.
        """
        try:
            x0, y0, x1, y1 = bbox
            # Crop 45 points above the top of the table
            crop_top = max(0, y0 - 45)
            top_crop = page.crop((0, crop_top, page.width, y0))
            text_above = top_crop.extract_text()
            if text_above:
                # Find the closest non-empty line pointing to the table title
                lines = [l.strip() for l in text_above.split('\n') if l.strip()]
                if lines:
                    for line in reversed(lines):
                        if any(kw in line.lower() for kw in ["table", "ledger", "summary", "payments", "report"]):
                            return clean_title(line)
                    return clean_title(lines[-1])
        except Exception:
            pass
        return ""