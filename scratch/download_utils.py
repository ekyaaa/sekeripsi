import json
import os
import re
import time
import urllib.parse
import requests

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,application/pdf,*/*;q=0.8'
}

def is_pdf(filepath):
    if not os.path.exists(filepath):
        return False
    if os.path.getsize(filepath) < 1000: # too small
        return False
    try:
        with open(filepath, 'rb') as f:
            header = f.read(5)
            return header == b'%PDF-'
    except Exception:
        return False

def download_url(url, dest_path):
    try:
        print(f"  Attempting download from: {url}")
        r = requests.get(url, headers=HEADERS, timeout=25, allow_redirects=True)
        if r.status_code == 200:
            content_type = r.headers.get('Content-Type', '').lower()
            # check if content is PDF
            if r.content[:5] == b'%PDF-':
                with open(dest_path, 'wb') as f:
                    f.write(r.content)
                print(f"  SUCCESS! Saved {len(r.content)} bytes to {dest_path}")
                return True
            else:
                print(f"  Response is not PDF (Content-Type: {content_type}, start: {r.content[:20]})")
                # Sometimes it is an HTML page that contains a direct iframe or embed or download link
                m = re.search(r'href=[\'"]([^\'"]+\.pdf[^\'"]*)[\'"]', r.text, re.I)
                if m:
                    sub_url = urllib.parse.urljoin(url, m.group(1))
                    print(f"  Found PDF link in HTML: {sub_url}")
                    r2 = requests.get(sub_url, headers=HEADERS, timeout=25, allow_redirects=True)
                    if r2.status_code == 200 and r2.content[:5] == b'%PDF-':
                        with open(dest_path, 'wb') as f:
                            f.write(r2.content)
                        print(f"  SUCCESS via sublink! Saved {len(r2.content)} bytes")
                        return True
        else:
            print(f"  Failed status code: {r.status_code}")
    except Exception as e:
        print(f"  Error downloading {url}: {e}")
    return False

def search_semanticscholar_pdf(title, doi):
    query = f"DOI:{doi}" if doi else title
    url = f"https://api.semanticscholar.org/graph/v1/paper/{urllib.parse.quote(query)}?fields=openAccessPdf,isOpenAccess,title,url"
    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        if r.status_code == 200:
            data = r.json()
            oa = data.get('openAccessPdf')
            if oa and oa.get('url'):
                return oa.get('url')
    except Exception:
        pass
    return None

def search_openalex_pdf(doi):
    if not doi:
        return None
    url = f"https://api.openalex.org/works/https://doi.org/{doi}"
    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        if r.status_code == 200:
            data = r.json()
            # check locations
            locations = data.get('locations', [])
            for loc in locations:
                if loc.get('pdf_url'):
                    return loc.get('pdf_url')
    except Exception:
        pass
    return None

def search_crossref_pdf(doi):
    if not doi:
        return None
    url = f"https://api.crossref.org/works/{doi}"
    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        if r.status_code == 200:
            data = r.json()
            links = data.get('message', {}).get('link', [])
            for link in links:
                if 'pdf' in link.get('content-type', '').lower():
                    return link.get('URL')
    except Exception:
        pass
    return None

def search_scihub(doi):
    if not doi:
        return None
    gateways = [
        f"https://sci-hub.se/{doi}",
        f"https://sci-hub.st/{doi}",
        f"https://sci-hub.ru/{doi}"
    ]
    for gw in gateways:
        try:
            r = requests.get(gw, headers=HEADERS, timeout=10)
            if r.status_code == 200:
                # search for pdf url in embed or iframe or button
                m = re.search(r'<embed[^>]+src=[\'"]([^\'"]+)[\'"]', r.text)
                if not m:
                    m = re.search(r'<iframe[^>]+src=[\'"]([^\'"]+)[\'"]', r.text)
                if not m:
                    m = re.search(r'location\.href\s*=\s*[\'"]([^\'"]+\.pdf[^\'"]*)[\'"]', r.text)
                if m:
                    pdf_url = m.group(1)
                    if pdf_url.startswith('//'):
                        pdf_url = 'https:' + pdf_url
                    elif pdf_url.startswith('/'):
                        pdf_url = urllib.parse.urljoin(gw, pdf_url)
                    return pdf_url
        except Exception:
            pass
    return None
