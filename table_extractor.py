# table_extractor.py
from typing import List, Dict, Optional

def extract_tables_from_text(text: str) -> List[Dict]:
    tables = []
    lines = text.splitlines()
    current = []
    in_table = False

    for ln in lines:
        line = ln.strip()
        is_row = '|' in line and line.count('|') >= 2
        is_sep = line.replace('-', '').replace(' ', '').replace('|', '') == ''
        if is_row and not is_sep:
            if not in_table:
                in_table = True
                current = []
            current.append(line)
        else:
            if in_table and len(current) >= 2:
                t = process_table(current)
                if t:
                    tables.append(t)
            current = []
            in_table = False

    # last
    if in_table and len(current) >= 2:
        t = process_table(current)
        if t:
            tables.append(t)

    return tables

def process_table(lines: List[str]) -> Optional[Dict]:
    cleaned = []
    for l in lines:
        l2 = l.strip()
        if l2.replace('-', '').replace(' ', '').replace('|', '') == '':
            continue
        cleaned.append(l2)

    if len(cleaned) < 2:
        return None

    headers = [c.strip() for c in cleaned[0].split('|') if c.strip()]
    rows = []
    for r in cleaned[1:]:
        cells = [c.strip() for c in r.split('|') if c.strip()]
        if cells:
            rows.append(cells)

    if not headers or not rows:
        return None

    return {
        "headers": headers,
        "rows": rows,
        "total_rows": len(rows),
        "total_columns": len(headers)
    }
