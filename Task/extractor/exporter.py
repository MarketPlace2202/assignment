import json
import csv
import re
import pandas as pd

class Exporter:

    def export_json(self, data, file_path):
        """
        Exports the document tables structure to a JSON file.
        """
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def export_csv(self, table, file_path):
        """
        Exports a single table to a CSV file.
        """
        with open(file_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            # Write columns header
            if table.get('columns'):
                writer.writerow(table['columns'])
            # Write rows
            if table.get('rows'):
                writer.writerows(table['rows'])

    def export_excel(self, tables, file_path):
        """
        Exports multiple tables into a single Excel workbook with one sheet per table.
        """
        with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
            for idx, table in enumerate(tables):
                df = pd.DataFrame(table.get('rows', []), columns=table.get('columns', []))
                
                # Normalize sheet name for Excel (max 31 characters, remove prohibited chars \ / ? * : [ ])
                title = table.get('title', '') or f"Table {table.get('table_id', idx + 1)}"
                sheet_name = re.sub(r'[\\/*?:\[\]]', '', title).strip()
                sheet_name = sheet_name[:30]
                if not sheet_name:
                    sheet_name = f"Table_{table.get('table_id', idx + 1)}"

                df.to_excel(writer, sheet_name=sheet_name, index=False)