import json
import urllib.parse
import requests

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

def search_crossref(doi):
    try:
        r = requests.get(f"https://api.crossref.org/works/{doi}", headers=HEADERS, timeout=10)
        if r.status_code == 200:
            data = r.json().get('message', {})
            links = []
            for l in data.get('link', []):
                links.append((l.get('content-type'), l.get('URL')))
            return links
    except Exception:
        pass
    return []

def search_openalex_locations(doi):
    try:
        r = requests.get(f"https://api.openalex.org/works/https://doi.org/{doi}", headers=HEADERS, timeout=10)
        if r.status_code == 200:
            data = r.json()
            locs = []
            for l in data.get('locations', []):
                locs.append({
                    'pdf_url': l.get('pdf_url'),
                    'landing_page_url': l.get('landing_page_url'),
                    'is_oa': l.get('is_oa'),
                    'source': l.get('source', {}).get('display_name') if l.get('source') else None
                })
            return locs
    except Exception:
        pass
    return []

def search_semanticscholar(title):
    try:
        url = f"https://api.semanticscholar.org/graph/v1/paper/search?query={urllib.parse.quote(title)}&limit=3&fields=title,authors,year,openAccessPdf,url,externalIds"
        r = requests.get(url, headers=HEADERS, timeout=10)
        if r.status_code == 200:
            data = r.json().get('data', [])
            return data
    except Exception:
        pass
    return []

remaining_dois = {
    4: ("10.51594/ijmer.v6i3.964", "THE ROLE OF AI IN MARKETING PERSONALIZATION"),
    5: ("", "Defining Baseline Sales in a Competitive Environment"),
    6: ("10.1002/mar.21670", "Personalization in personalized marketing: Trends and ways forward"),
    7: ("10.1088/1742-6596/1869/1/012085", "A review of data mining methods in RFM-based customer segmentation"),
    8: ("10.1080/1051712x.2025.2481374", "Artificial Intelligence Applications in the B2B Sales Funnel"),
    9: ("10.30574/wjarr.2021.12.3.0658", "Data driven customer segmentation and personalization strategies in modern business intelligence frameworks"),
    11: ("10.1200/jco.2024.42.16_suppl.e13636", "A prospective study comparing AI-based clinical trial eligibility screening with traditional EMR-based screening"),
    14: ("10.1007/s00521-023-09339-6", "Customer profiling, segmentation, and sales prediction using AI in direct marketing"),
    19: ("10.61841/turcomat.v11i3.14792", "Optimizing Sales Funnels and Enhancing B2B Conversion Rates with Advanced Predictive Models and Sales Technology"),
    21: ("10.53935/jomw.v2024i2.275", "The use of artificial intelligence in marketing strategies: Automation, personalization and forecasting"),
    22: ("10.1109/sieds69358.2026.11540316", "LeadFlow: A Systems Engineering Approach to AI-Driven Sales Prospecting in Zero-Baseline Environments"),
    26: ("10.1080/10496491.2021.1987973", "Comparing AI-Based and Traditional Prospect Generating Methods"),
    27: ("10.1007/978-981-33-4183-8_2", "Human Intelligence Versus Artificial Intelligence: A Comparison of Traditional and AI-Based Methods for Prospect Generation"),
    31: ("10.2139/ssrn.6498298", "Generative AI and Business: A Review and Research Agenda")
}

for num, (doi, title) in remaining_dois.items():
    print(f"=== [{num:02d}] {title[:50]} ===")
    if doi:
        locs = search_openalex_locations(doi)
        if locs:
            print("  OpenAlex locations:")
            for l in locs:
                print(f"    pdf: {l.get('pdf_url')} | landing: {l.get('landing_page_url')} | oa: {l.get('is_oa')} | source: {l.get('source')}")
    s2 = search_semanticscholar(title)
    if s2:
        print("  Semantic Scholar:")
        for item in s2:
            oa = item.get('openAccessPdf')
            print(f"    title: {item.get('title')} | oa_pdf: {oa.get('url') if oa else None} | url: {item.get('url')}")
