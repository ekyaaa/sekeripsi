import re
import os
import json

def parse_bib():
    bib_path = 'latex/article-review/references.bib' if os.path.exists('latex/article-review/references.bib') else 'latex/references.bib'
    with open(bib_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Split by @article or @inproceedings etc
    entries = re.split(r'\n@', content)
    bib_data = {}
    for entry in entries:
        if not entry.strip():
            continue
        entry = '@' + entry if not entry.startswith('@') else entry
        m = re.match(r'@(\w+)\s*\{\s*([^,]+),', entry)
        if not m:
            continue
        entry_type = m.group(1)
        key = m.group(2).strip()
        
        # Extract title
        title_m = re.search(r'title\s*=\s*[\{"](.*?)(?<!\\)[\}"]', entry, re.DOTALL)
        title = title_m.group(1).strip() if title_m else ""
        title = re.sub(r'\s+', ' ', title)
        title = title.replace('{', '').replace('}', '')
        
        # Extract author
        author_m = re.search(r'author\s*=\s*[\{"](.*?)(?<!\\)[\}"]', entry, re.DOTALL)
        author = author_m.group(1).strip() if author_m else ""
        author = re.sub(r'\s+', ' ', author)
        
        # Extract year
        year_m = re.search(r'year\s*=\s*[\{"]?(\d{4})[\}"]?', entry)
        year = year_m.group(1).strip() if year_m else ""
        
        # Extract doi
        doi_m = re.search(r'doi\s*=\s*[\{"](.*?)(?<!\\)[\}"]', entry)
        doi = doi_m.group(1).strip() if doi_m else ""
        
        # Extract journal
        journal_m = re.search(r'(?:journal|booktitle)\s*=\s*[\{"](.*?)(?<!\\)[\}"]', entry, re.DOTALL)
        journal = journal_m.group(1).strip() if journal_m else ""
        
        bib_data[key] = {
            "key": key,
            "type": entry_type,
            "title": title,
            "author": author,
            "year": year,
            "doi": doi,
            "journal": journal
        }
    return bib_data

def get_bbl_order():
    bbl_path = 'latex/article-review/main.bbl' if os.path.exists('latex/article-review/main.bbl') else 'latex/main.bbl'
    with open(bbl_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # match \bibitem[...]{key}
    # note that [...] can span lines
    items = re.findall(r'\\bibitem\[(?:[^\]]*)\]\{([^}]+)\}', content)
    return items

def main():
    bib_data = parse_bib()
    bbl_order = get_bbl_order()
    print(f"Total entries in bib: {len(bib_data)}")
    print(f"Total items in bbl: {len(bbl_order)}")
    
    ordered_papers = []
    for idx, key in enumerate(bbl_order, 1):
        info = bib_data.get(key, {"key": key, "title": "Unknown", "author": "", "year": "", "doi": ""})
        ordered_papers.append({
            "number": idx,
            "key": key,
            "title": info.get("title", ""),
            "author": info.get("author", ""),
            "year": info.get("year", ""),
            "doi": info.get("doi", ""),
            "journal": info.get("journal", "")
        })
    
    with open('scratch/ordered_references.json', 'w', encoding='utf-8') as f:
        json.dump(ordered_papers, f, indent=2)
        
    for p in ordered_papers:
        print(f"[{p['number']:02d}] {p['key']} ({p['year']}) - DOI: {p['doi']}")
        print(f"     Title: {p['title']}")
        print(f"     Author: {p['author'][:60] if p['author'] else 'No author'}")
        print()

if __name__ == "__main__":
    main()
