import requests
import re
import urllib.parse
import time

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36'
}

remaining = [
    (4, '10.51594/ijmer.v6i3.964', 'Babatunde 2024'),
    (6, '10.1002/mar.21670', 'Chandra 2022'),
    (7, '10.1088/1742-6596/1869/1/012085', 'Ernawati 2021'),
    (8, '10.1080/1051712x.2025.2481374', 'Fehrenbach 2025'),
    (9, '10.30574/wjarr.2021.12.3.0658', 'Hamed 2021'),
    (11, '10.1200/jco.2024.42.16_suppl.e13636', 'Joseph-Thomas 2024'),
    (14, '10.1007/s00521-023-09339-6', 'Kasem 2023'),
    (19, '10.61841/turcomat.v11i3.14792', 'Pandiya 2020'),
    (21, '10.53935/jomw.v2024i2.275', 'Potwora 2024'),
    (22, '10.1109/sieds69358.2026.11540316', 'Priebe 2026'),
    (26, '10.1080/10496491.2021.1987973', 'Stadlmann 2021 (Comparing)'),
    (27, '10.1007/978-981-33-4183-8_2', 'Stadlmann 2021 (Human)'),
    (31, '10.2139/ssrn.6498298', 'Woolley 2026')
]

for num, doi, label in remaining:
    url = f"https://sci-hub.ru/{doi}"
    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        if r.status_code == 200:
            m = re.search(r'citation_pdf_url[\'\"]\s+content=[\'\"]([^\'\"]+)[\'\"]', r.text)
            if not m:
                m = re.search(r'<object[^>]+data=[\'\"]([^\'\"]+\.pdf[^\'\"]*)[\'\"]', r.text)
            if not m:
                m = re.search(r'<embed[^>]+src=[\'\"]([^\'\"]+\.pdf[^\'\"]*)[\'\"]', r.text)
            if not m:
                m = re.search(r'<iframe[^>]+src=[\'\"]([^\'\"]+\.pdf[^\'\"]*)[\'\"]', r.text)
            if m:
                pdf_rel = m.group(1)
                full_pdf = urllib.parse.urljoin('https://sci-hub.ru', pdf_rel)
                print(f"[{num:02d}] {label}: FOUND -> {full_pdf}")
            else:
                print(f"[{num:02d}] {label}: Page found, but no PDF tag detected")
        else:
            print(f"[{num:02d}] {label}: Status {r.status_code}")
    except Exception as e:
        print(f"[{num:02d}] {label}: Error {e}")
    time.sleep(1)
