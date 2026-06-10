import re

class DataCleaner:

    def clean_rows(self, rows):
        """
        Cleans and normalizes cell values, then filters out entirely empty rows.
        """
        if not rows:
            return []
        normalized = self.normalize_values(rows)
        cleaned = self.remove_empty_rows(normalized)
        return cleaned

    def remove_empty_rows(self, rows):
        """
        Removes rows that do not contain any content (all cells are empty strings or None).
        """
        cleaned_rows = []
        for row in rows:
            if any(cell is not None and str(cell).strip() != "" for cell in row):
                cleaned_rows.append(row)
        return cleaned_rows

    def normalize_values(self, rows):
        """
        Cleans cell values by stripping whitespace, converting None to empty strings,
        and flattening internal carriage returns/multiple spaces.
        """
        normalized_rows = []
        for row in rows:
            normalized_row = []
            for cell in row:
                if cell is None:
                    normalized_row.append("")
                else:
                    val = str(cell).strip()
                    val = val.replace('\n', ' ')
                    val = re.sub(r'\s+', ' ', val)
                    normalized_row.append(val)
            normalized_rows.append(normalized_row)
        return normalized_rows

    def clean_columns(self, columns):
        """
        Normalizes column header strings.
        """
        if not columns:
            return []
        cleaned_cols = []
        for col in columns:
            if col is None:
                cleaned_cols.append("")
            else:
                val = str(col).strip().replace('\n', ' ')
                val = re.sub(r'\s+', ' ', val)
                cleaned_cols.append(val)
        return cleaned_cols