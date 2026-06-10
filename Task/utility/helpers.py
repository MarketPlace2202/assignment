import re

def get_table_prefix(title):
    """
    Extracts the prefix identifying the table (e.g., 'Table A' or 'Table 1') from a title string.
    """
    if not title:
        return ""
    # Match pattern like "Table A" or "Table 12"
    match = re.match(r'^(Table\s+[A-Za-z0-9]+)', title, re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return ""

def clean_title(title):
    """
    Cleans a table title by removing leading/trailing whitespaces and standardizing separators.
    """
    if not title:
        return ""
    # Strip whitespace, newlines, and trailing colons/dashes
    title = title.replace('\n', ' ').strip()
    title = re.sub(r'\s+', ' ', title)
    title = title.strip(':- ')
    return title

def headers_similar(h1, h2):
    """
    Compares two lists of header column names for similarity.
    Returns True if column count matches and content is similar enough.
    """
    if not h1 or not h2:
        return False
    if len(h1) != len(h2):
        return False
        
    h1_clean = [str(x).strip().lower() for x in h1]
    h2_clean = [str(x).strip().lower() for x in h2]
    
    if h1_clean == h2_clean:
        return True
        
    # Calculate Jaccard similarity or ratio of column overlaps
    matches = 0
    for col1, col2 in zip(h1_clean, h2_clean):
        if col1 == col2 or (col1 and col2 and (col1 in col2 or col2 in col1)):
            matches += 1
            
    similarity = matches / len(h1)
    return similarity >= 0.75
