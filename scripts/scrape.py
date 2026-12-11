import re, html, json, subprocess, sys, os, time
sys.path.insert(0, '/home/claude')
from mapping import M

os.makedirs('/home/claude/pages', exist_ok=True)

def txt(s):
    s = re.sub(r'<br\s*/?>', '\n', s)
    s = re.sub(r'</p>\s*<p>', '\n', s)
    s = re.sub(r'<[^>]+>', '', s)
    return html.unescape(re.sub(r'[ \t\r\f\v]+', ' ', s)).strip()

def fetch(slug):
    url = f'https://learn.microsoft.com/en-us/security/benchmark/azure/baselines/{slug}' + ('' if slug.endswith('-2') else '-security-baseline')
    p = f'/home/claude/pages/{slug}.html'
    if not os.path.exists(p) or os.path.getsize(p) < 1000:
        subprocess.run(['curl', '-sL', '--max-time', '40', '-o', p, url], check=False)
    return url, open(p, encoding='utf-8').read()

def parse(page):
    main = re.search(r'<main.*?</main>', page, re.S).group(0)
    date = re.search(r'name="ms.date" content="([^"]+)"', page)
    date = date.group(1)[:10] if date else ''
    ver = re.search(r'Microsoft cloud security benchmark version ([0-9.]+)', main)
    outdated = 'may contain outdated guidance' in main
    # security profile
    prof = []
    m = re.search(r'<h2 id="security-profile">.*?<table>(.*?)</table>', main, re.S)
    if m:
        for r in re.findall(r'<tr>(.*?)</tr>', m.group(1), re.S):
            c = [txt(x) for x in re.findall(r'<td>(.*?)</td>', r, re.S)]
            if len(c) == 2: prof.append(c)
    rows = []
    domain = control = None
    # tokenize by headings
    parts = re.split(r'(<h[2-5][^>]*>.*?</h[2-5]>)', main, flags=re.S)
    cur = None
    def flush():
        if cur: rows.append(cur)
    for part in parts:
        h = re.match(r'<h([2-5])[^>]*>(.*?)</h\1>', part, re.S)
        if h:
            lvl, t = int(h.group(1)), txt(h.group(2))
            if lvl == 2:
                flush(); cur = None; domain = t
            elif lvl == 3:
                flush(); cur = None; control = t
            elif lvl == 4:
                flush(); cur = None
                sub = t
            elif lvl == 5:
                flush()
                cur = dict(domain=domain, control=control, feature=t, description='', supported='', default='', responsibility='', notes='', guidance='', reference='', policies='')
            continue
        if cur is None:
            # Microsoft Defender for Cloud monitoring / policy tables live under h4 after features
            if control and 'Azure Policy built-in definitions' in part and rows:
                pols = [txt(x) for x in re.findall(r'<tr>\s*<td>(.*?)</td>', part, re.S)]
                if pols:
                    last = [r for r in rows if r['control'] == control]
                    if last:
                        last[-1]['policies'] = (last[-1]['policies'] + '\n' if last[-1]['policies'] else '') + '\n'.join(pols)
            continue
        d = re.search(r'<strong>Description</strong>:\s*(.*?)</p>', part, re.S)
        if d: cur['description'] = txt(re.sub(r'<a [^>]*>Learn more</a>\.?', '', d.group(1)))
        t = re.search(r'<tbody>\s*<tr>(.*?)</tr>', part, re.S)
        if t:
            c = [txt(x) for x in re.findall(r'<td>(.*?)</td>', t.group(1), re.S)]
            if len(c) >= 3: cur['supported'], cur['default'], cur['responsibility'] = c[:3]
        # notes/guidance/reference: capture text after labels until next label
        body = re.sub(r'<table>.*?</table>', '', part, flags=re.S)
        paras = re.findall(r'<p>(.*?)</p>', body, re.S)
        mode = None
        for p in paras:
            pt = txt(p)
            if pt.startswith('Description:'): mode = None; continue
            for lab, key in (('Feature notes:', 'notes'), ('Configuration Guidance:', 'guidance'), ('Reference:', 'reference'), ('Note:', 'guidance')):
                if pt.startswith(lab):
                    mode = key; pt = pt[len(lab):].strip()
                    if lab == 'Note:': pt = 'Note: ' + pt
                    break
            if mode and pt:
                cur[mode] = (cur[mode] + '\n' + pt).strip()
        # references: keep hrefs
        if 'Reference' in body:
            refs = re.findall(r'<strong>Reference</strong>:(.*?)</p>', body, re.S)
            for r in refs:
                links = re.findall(r'<a href="([^"]+)"[^>]*>(.*?)</a>', r, re.S)
                if links:
                    cur['reference'] = '\n'.join(f'{txt(n)}: ' + (h if h.startswith('http') else 'https://learn.microsoft.com' + h) for h, n in links)
    flush()
    rows = [r for r in rows if r['domain'] not in ('Security profile', 'Next steps')]
    return dict(date=date, version=ver.group(1) if ver else '', outdated=outdated, profile=prof, rows=rows)

out = {}
for old, (name, slug, status, note) in M.items():
    if not slug: continue
    url, page = fetch(slug)
    try:
        r = parse(page)
    except Exception as e:
        print('ERR', slug, e); continue
    r['url'] = url
    out[old] = r
    print(f'{slug:50s} {r["date"]} v{r["version"]} rows={len(r["rows"])} prof={len(r["profile"])} outdated={r["outdated"]}')
json.dump(out, open('/home/claude/baselines.json', 'w'))
