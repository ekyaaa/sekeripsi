import json
import urllib.request
import urllib.parse
import re
import os
import requests
import time

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

def check_unpaywall(doi):
    if not doi:
        return None
    try:
        url = f"https://api.unpaywall.org/v2/{urllib.parse.quote(doi)}?email=academic_bot@university.edu"
        r = requests.get(url, headers=HEADERS, timeout=10)
        if r.status_code == 200:
            data = r.json()
            # best oa location
            oa_loc = data.get('best_oa_location')
            if oa_loc and oa_loc.get('url_for_pdf'):
                return oa_loc.get('url_for_pdf')
            if oa_loc and oa_loc.get('url'):
                return oa_loc.get('url')
    except Exception as e:
        pass
    return None

def check_openalex(doi):
    if not doi:
        return None
    try:
        url = f"https://api.openalex.org/works/https://doi.org/{doi}"
        r = requests.get(url, headers=HEADERS, timeout=10)
        if r.status_code == 200:
            data = r.json()
            primary = data.get('primary_location', {}) or {}
            if primary.get('pdf_url'):
                return primary.get('pdf_url')
            best = data.get('best_oa_location', {}) or {}
            if best.get('pdf_url'):
                return best.get('pdf_url')
            if primary.get('landing_page_url'):
                return primary.get('landing_page_url')
    except Exception as e:
        pass
    return None

def check_semanticscholar(doi, title):
    try:
        if doi:
            query = f"DOI:{doi}"
        else:
            query = title
        url = f"https://api.semanticscholar.org/graph/v1/paper/{urllib.parse.quote(query)}?fields=openAccessPdf,isOpenAccess,title,url"
        r = requests.get(url, headers=HEADERS, timeout=10)
        if r.status_code == 200:
            data = r.json()
            oa = data.get('openAccessPdf')
            if oa and oa.get('url'):
                return oa.get('url')
    except Exception as e:
        pass
    return None

def check_arxiv(doi):
    if not doi:
        return None
    m = re.search(r'arxiv\.(\d+\.\d+)', doi, re.I)
    if m:
        return f"https://arxiv.org/pdf/{m.group(1)}.pdf"
    return None

def main():
    with open('scratch/ordered_references.json', 'r') as f:
        papers = json.load(f)

    results = []
    for p in papers:
        num = p['number']
        doi = p.get('doi', '').strip()
        title = p.get('title', '').strip()
        print(f"Checking [{num:02d}] {p['key']} (DOI: {doi})...")
        
        pdf_url = None
        # 1. arXiv check
        pdf_url = check_arxiv(doi)
        source = "arXiv"
        
        # 2. Unpaywall
        if not pdf_url and doi:
            pdf_url = check_unpaywall(doi)
            source = "Unpaywall"
            
        # 3. OpenAlex
        if not pdf_url and doi:
            pdf_url = check_openalex(doi)
            source = "OpenAlex"
            
        # 4. Semantic Scholar
        if not pdf_url:
            pdf_url = check_semanticscholar(doi, title)
            source = "Semantic Scholar"
            
        print(f"  Found: {source} -> {pdf_url}")
        results.append({
            "number": num,
            "key": p['key'],
            "doi": doi,
            "title": title,
            "author": p.get('author', ''),
            "year": p.get('year', ''),
            "pdf_url": pdf_url,
            "source": source if pdf_url else None
        })
        time.sleep(0.5)

    with open('scratch/resolved_urls.json', 'w') as f:
        json.dump(results, f, indent=2)

if __name__ == "__main__":
    main()
