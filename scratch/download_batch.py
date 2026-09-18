import json
import os
import re
import urllib.parse
import requests

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,application/pdf,*/*;q=0.8'
}

def is_pdf(filepath):
    if not os.path.exists(filepath):
        return False
    if os.path.getsize(filepath) < 1000:
        return False
    try:
        with open(filepath, 'rb') as f:
            header = f.read(5)
            return header == b'%PDF-'
    except Exception:
        return False

def try_download(url, dest_path):
    if not url:
        return False
    try:
        r = requests.get(url, headers=HEADERS, timeout=30, allow_redirects=True)
        if r.status_code == 200:
            if r.content[:5] == b'%PDF-':
                with open(dest_path, 'wb') as f:
                    f.write(r.content)
                return True
            # Maybe html with pdf link
            m = re.findall(r'href=[\'\"]([^\'\"]+\.pdf[^\'\"]*)[\'\"]', r.text, re.I)
            for sub in m:
                full_sub = urllib.parse.urljoin(url, sub)
                try:
                    r2 = requests.get(full_sub, headers=HEADERS, timeout=30, allow_redirects=True)
                    if r2.status_code == 200 and r2.content[:5] == b'%PDF-':
                        with open(dest_path, 'wb') as f:
                            f.write(r2.content)
                        return True
                except Exception:
                    pass
    except Exception as e:
        print(f"Error {url}: {e}")
    return False

def try_scihub(doi, dest_path):
    if not doi:
        return False
    gateways = [
        "https://sci-hub.se",
        "https://sci-hub.st",
        "https://sci-hub.ru"
    ]
    for gw in gateways:
        url = f"{gw}/{doi}"
        try:
            r = requests.get(url, headers=HEADERS, timeout=15)
            if r.status_code == 200:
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
                    print(f"SciHub found PDF url: {pdf_url}")
                    if try_download(pdf_url, dest_path):
                        return True
        except Exception:
            pass
    return False

def main():
    with open('scratch/ordered_references.json') as f:
        papers = json.load(f)

    # Let's inspect each paper and give specific candidate URLs
    candidates = {
        1: [
            "https://www.opastpublishers.com/open-access-articles/proactive-customer-support-rearchitecting-a-customer-supportrelationship-management-software-system-leveraging-predictive-a.pdf",
            "https://doi.org/10.33140/eoa.02.01.04"
        ],
        2: [
            "https://www.multidisciplinaryfrontiers.com/uploads/archives/20250819182747_FMR-2025-2-061.1.pdf"
        ],
        3: [
            "https://ijsra.net/sites/default/files/IJSRA-2024-1436.pdf"
        ],
        4: [
            "https://fepbl.com/index.php/ijmer/article/download/964/1179"
        ],
        7: [
            "https://iopscience.iop.org/article/10.1088/1742-6596/1869/1/012085/pdf"
        ],
        8: [
            "https://zaguan.unizar.es/record/162096/files/texto_completo.pdf",
            "http://zaguan.unizar.es/record/162096"
        ],
        9: [
            "https://wjarr.com/sites/default/files/WJARR-2021-0658_0.pdf"
        ],
        10: [
            "https://arxiv.org/pdf/2003.07679.pdf"
        ],
        11: [
            "https://ascopubs.org/doi/pdf/10.1200/JCO.2024.42.16_suppl.e13636"
        ],
        12: [
            "https://www.ijcaonline.org/archives/volume187/number9/joshi-2025-ijca-925719.pdf",
            "https://doi.org/10.5120/ijca2025925719"
        ],
        13: [
            "https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2025.1606431/pdf",
            "https://public-pages-files-2025.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2025.1606431/pdf"
        ],
        14: [
            "https://link.springer.com/content/pdf/10.1007/s00521-023-09339-6.pdf"
        ],
        15: [
            "https://wjarr.com/sites/default/files/WJARR-2024-2159.pdf"
        ],
        16: [
            "https://ieeexplore.ieee.org/stamp/stamp.jsp?tp=&arnumber=9749255",
            "https://ieeexplore.ieee.org/ielx7/6287639/9668973/09749255.pdf"
        ],
        17: [
            "https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0307180&type=printable",
            "https://doi.org/10.1371/journal.pone.0307180"
        ],
        18: [
            "https://ieeexplore.ieee.org/stamp/stamp.jsp?tp=&arnumber=10419357",
            "https://ieeexplore.ieee.org/ielx7/6287639/6514899/10419357.pdf"
        ],
        19: [
            "https://turcomat.org/index.php/turkbilmat/article/download/14792/10824"
        ],
        20: [
            "https://www.sciencedirect.com/science/article/pii/S0007681320300033/pdf"
        ],
        21: [
            "https://managementworld.online/index.php/mw/article/download/275/269"
        ],
        22: [
            "https://doi.org/10.1109/sieds69358.2026.11540316"
        ],
        23: [
            "https://www.thinkmind.org/articles/dbkda_2012_4_20_30148.pdf"
        ],
        24: [
            "https://www.ijfmr.com/papers/2024/3/19697.pdf",
            "http://dx.doi.org/10.36948/ijfmr.2024.v06i03.19697"
        ],
        25: [
            "https://osuva.uwasa.fi/bitstream/10024/14460/2/Osuva_Salminen_Mustak_Corporan_Jung_Jansen_2022.pdf"
        ],
        26: [
            "https://doi.org/10.1080/10496491.2021.1987973"
        ],
        27: [
            "https://doi.org/10.1007/978-981-33-4183-8_2"
        ],
        28: [
            "https://journalofbigdata.springeropen.com/counter/pdf/10.1186/s40537-025-01111-y.pdf",
            "https://doi.org/10.1186/s40537-025-01111-y"
        ],
        29: [
            "https://www.allsocialsciencejournal.com/uploads/archives/20250425151215_SER-2025-2-041.1.pdf"
        ],
        30: [
            "https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0318519&type=printable"
        ]
    }

    os.makedirs('articles/pdf', exist_ok=True)
    
    status_summary = {}

    for p in papers:
        num = p['number']
        key = p['key']
        doi = p.get('doi', '')
        title = p.get('title', '')
        
        # Clean file name format: XX - Key - Clean Title (up to 60 chars).pdf
        clean_title = re.sub(r'[\/:*?"<>|]', '', title).strip()
        if len(clean_title) > 60:
            clean_title = clean_title[:60].strip()
        
        filename = f"{num:02d} - {clean_title}.pdf"
        dest_path = os.path.join('articles/pdf', filename)
        
        print(f"\nProcessing [{num:02d}] {key} -> {filename}")
        
        if is_pdf(dest_path):
            print(f"  Already exists and is valid PDF: {dest_path}")
            status_summary[num] = {"status": "SUCCESS", "file": filename, "source": "Cached"}
            continue
            
        success = False
        # Try specific candidates
        if num in candidates:
            for url in candidates[num]:
                if try_download(url, dest_path):
                    success = True
                    status_summary[num] = {"status": "SUCCESS", "file": filename, "source": url}
                    break
        
        # Fallback to SciHub for DOI if needed
        if not success and doi:
            print(f"  Trying Sci-Hub for {doi}...")
            if try_scihub(doi, dest_path):
                success = True
                status_summary[num] = {"status": "SUCCESS", "file": filename, "source": "Sci-Hub"}
                
        if not success:
            print(f"  FAILED to download [{num:02d}]")
            status_summary[num] = {"status": "FAILED", "file": filename, "doi": doi, "title": title}

    with open('scratch/download_results.json', 'w') as f:
        json.dump(status_summary, f, indent=2)

if __name__ == "__main__":
    main()
