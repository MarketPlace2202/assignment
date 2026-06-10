from Task.utility.helpers import headers_similar, get_table_prefix

class TableMerger:

    def merge_tables(self, tables):
        """
        Merges adjacent/consecutive page table segments that belong to the same logical table.
        """
        if not tables:
            return []

        merged_tables = []
        current_table = None

        for table in tables:
            if current_table is None:
                current_table = dict(table)
                # Ensure we make a shallow copy of lists
                current_table['rows'] = list(table['rows'])
                current_table['columns'] = list(table['columns'])
                continue

            # If this table segment is continuous with current_table, merge it
            if self.are_tables_continuous(current_table, table):
                # Detect if the first row of data is a repeated header
                start_idx = 0
                if table['rows']:
                    row_clean = [str(c).strip().lower() for c in table['rows'][0]]
                    col_clean = [str(c).strip().lower() for c in current_table['columns']]
                    if row_clean == col_clean:
                        start_idx = 1
                
                # Append rows from the table continuation
                current_table['rows'].extend(table['rows'][start_idx:])
                current_table['page_end'] = table['page_end']
            else:
                # Add the finished table to output and begin tracking the next
                merged_tables.append(current_table)
                current_table = dict(table)
                current_table['rows'] = list(table['rows'])
                current_table['columns'] = list(table['columns'])

        if current_table:
            merged_tables.append(current_table)

        # Assign final clean table IDs sequentially
        for idx, table in enumerate(merged_tables):
            table['table_id'] = idx + 1

        return merged_tables

    def are_tables_continuous(self, t1, t2):
        """
        Checks if table t2 is a continuation of table t1 on the next/same page.
        """
        # 1. Must be consecutive or same page
        if t2['page_start'] not in (t1['page_end'], t1['page_end'] + 1):
            return False

        # 2. Must share column counts
        if len(t1['columns']) != len(t2['columns']):
            return False

        # 3. Match prefixes (e.g., "Table C" and "Table C (continued)")
        p1 = get_table_prefix(t1['title'])
        p2 = get_table_prefix(t2['title'])

        title_match = False
        if p1 and p2 and p1.lower() == p2.lower():
            title_match = True
        elif t1['title'].lower() == t2['title'].lower():
            title_match = True
        elif "continued" in t2['title'].lower() and p1 and p1.lower() in t2['title'].lower():
            title_match = True

        # 4. Check for header similarity
        headers_match = headers_similar(t1['columns'], t2['columns'])
        
        # Or check if t2's first row is a repeated header
        if not headers_match and t2['rows']:
            headers_match = headers_similar(t1['columns'], t2['rows'][0])

        return title_match and headers_match
