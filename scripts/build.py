import json, re, sys, openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
sys.path.insert(0, '/home/claude')
from mapping import M

files = json.load(open('/home/claude/files.json'))
base = json.load(open('/home/claude/baselines.json'))
v2 = json.load(open('/home/claude/v2controls.json'))
fold = {'1YS-RM-UftjGloGmHYMzr-NNAf0RFl1R3': 'v1.0', '1dYlARCkckSTHm6tVy5a9wURJJP5aZkPP': 'v1.1', '1mU4zpYC24YB5RbS9Nef-LhfgvdXo2yop': 'v2.0'}
held = {}
for f in files:
    s = re.sub(r'-security-baseline-v[\d.]+\.xlsx', '', f['title'])
    held.setdefault(s, set()).add(fold[f['parentId']])

F = 'Arial'
HFILL = PatternFill('solid', fgColor='1F3864')
HFONT = Font(name=F, bold=True, color='FFFFFF', size=10)
BODY = Font(name=F, size=9)
WRAP = Alignment(wrap_text=True, vertical='top')
thin = Side(style='thin', color='BFBFBF')
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
STATUS_FILL = {'Current': 'E2EFDA', 'Current - renamed': 'DDEBF7', 'Replaced': 'FFF2CC', 'Retired': 'F8CBAD',
               'Retired - baseline kept for reference': 'F8CBAD', 'No current service baseline': 'FCE4D6'}

wb = openpyxl.Workbook()

def table(ws, headers, rows, widths, start=1):
    for c, h in enumerate(headers, 1):
        cell = ws.cell(row=start, column=c, value=h)
        cell.font, cell.fill, cell.alignment, cell.border = HFONT, HFILL, Alignment(wrap_text=True, vertical='center'), BORDER
    for r, row in enumerate(rows, start + 1):
        for c, v in enumerate(row, 1):
            cell = ws.cell(row=r, column=c, value=v)
            cell.font, cell.alignment, cell.border = BODY, WRAP, BORDER
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = ws.cell(row=start + 1, column=3 if len(headers) > 4 else 2)
    ws.auto_filter.ref = f'A{start}:{get_column_letter(len(headers))}{start + len(rows)}'
    ws.row_dimensions[start].height = 32

# ---------- 2. Service crosswalk ----------
cw_rows = []
order = sorted(M, key=lambda k: M[k][0].lower())
for k in order:
    name, slug, status, note = M[k]
    b = base.get(k)
    cw_rows.append([
        f'{k}-security-baseline (ASB)', ', '.join(sorted(held.get(k, []))), name, status,
        'MCSB v1.0' if b else 'None published',
        b['date'] if b else '', None,
        ('Yes' if b and b['outdated'] else ('No' if b else '')),
        note, b['url'] if b else ''])

# ---------- 5. Service baselines ----------
bl_rows = []
for k in order:
    b = base.get(k)
    if not b: continue
    name = M[k][0]
    for x in b['rows']:
        cid, ctitle = (x['control'].split(':', 1) + [''])[:2]
        bl_rows.append([name, x['domain'], cid.strip(), ctitle.strip(), x['feature'], x['description'], x['supported'], x['default'],
                        x['responsibility'], x['notes'], x['guidance'], x['policies'], x['reference']])

prof_rows = []
for k in order:
    b = base.get(k)
    if not b: continue
    p = dict(b['profile'])
    prof_rows.append([M[k][0], p.get('Product Category', ''), p.get('Customer can access HOST / OS', ''),
                      p.get("Service can be deployed into customer's virtual network", ''), p.get('Stores customer content at rest', '')])

# ---------- MCSB v1 controls from Microsoft offline workbook ----------
v1wb = openpyxl.load_workbook('/home/claude/src/SecurityBenchmarks/Microsoft Cloud Security Benchmark/Microsoft_cloud_security_benchmark_v1.xlsx', read_only=True)
v1_rows = []
for ws in v1wb.worksheets[1:]:
    rows = list(ws.iter_rows(values_only=True))
    hdr = [str(h).strip().rstrip(':') if h else '' for h in rows[0]]
    def g(r, name):
        for i, h in enumerate(hdr):
            if h.lower().startswith(name.lower()) and i < len(r): return r[i]
        return ''
    for r in rows[1:]:
        if not r or not r[0] or not re.match(r'[A-Z]{2}-\d+', str(r[0]).strip()): continue
        guid = g(r, 'Azure Guidance') or g(r, 'General Guidance')
        v1_rows.append([str(r[0]).strip(), ws.title, (g(r, 'Recommendation') or '').strip(), g(r, 'Security Principle'), guid,
                        g(r, 'CIS Controls v8'), g(r, 'NIST SP800-53'), g(r, 'PCI-DSS'), None, None])

# ---------- MCSB v2 ----------
def mp(x, *keys):
    for k in keys:
        if k in x['maps']: return x['maps'][k]
    return ''
v2_rows = [[x['id'], x['domain'], x['title'], x['crit'], x['principle'], x['risk'], x['mitre'], x['subs'], x['impl'],
            mp(x, 'NIST SP 800-53 Rev.5', 'NIST SP 800-53 Rev. 5'), mp(x, 'PCI-DSS v4'), mp(x, 'CIS Controls v8.1'),
            mp(x, 'NIST CSF v2.0'), mp(x, 'ISO 27001:2022'), mp(x, 'SOC 2'), x['url']] for x in v2]

# ---------- 1. Read Me ----------
ws = wb.active; ws.title = 'Read Me'
ws.column_dimensions['A'].width = 30; ws.column_dimensions['B'].width = 120
n_cur = sum(1 for k in M if M[k][1]);
lines = [
 ('title', 'Azure Security Baselines - Consolidated and Updated (December 2026)'),
 ('', 'Prepared for Olukayode Osilaja. Built on 11 December 2026 from Microsoft Learn and the Microsoft SecurityBenchmarks repository.'),
 ('head', 'Premise verification'),
 ('Your premise', 'The three Google Drive folders hold 107 Azure service security baseline spreadsheets: 41 at version 1.0, 37 at version 1.1, and 29 at version 2.0, covering 69 distinct Azure services. All were last modified by Microsoft on 17 May 2022.'),
 ('Finding', 'CONFIRMED. Those files are built on the Azure Security Benchmark (ASB) v1 and v2 and map to CIS Controls v7.1. Microsoft has replaced them twice since then.'),
 ('Lineage', 'ASB v1 (your v1.0 and v1.1 files)  ->  ASB v2 (your v2.0 files)  ->  ASB v3  ->  Microsoft cloud security benchmark (MCSB) v1, the October 2022 rebrand of ASB  ->  MCSB v2 (public preview announced 12 November 2025).'),
 ('Current controls', 'MCSB v2 (preview) is now the version Microsoft presents first on Microsoft Learn and states that it supersedes MCSB v1. It has 12 domains and 81 controls, adds an Artificial Intelligence Security domain (AI-1 to AI-7), drops the Governance and Strategy domain, and maps each control to NIST SP 800-53 Rev. 5, PCI-DSS v4, CIS Controls v8.1, NIST CSF 2.0, ISO 27001:2022 and SOC 2. It is still labelled preview.'),
 ('Current service baselines', 'Microsoft has not published MCSB v2 service baselines. The per-service baselines on Microsoft Learn remain on MCSB v1.0. Many now carry a Microsoft banner stating they are based on a previous benchmark version and may contain outdated guidance; that flag is captured per service on the Service Crosswalk tab.'),
 ('Coverage result', f'{n_cur} of your 69 services have a Microsoft baseline on Learn and are consolidated in this workbook (one of these, Data Lake Analytics, is for a service retired on 29 February 2024). 5 have no current baseline (Microsoft Entra ID, Defender for Identity, Service Fabric, Cloud Services (classic), Azure Database for MariaDB). Two database services were replaced by Flexible Server, and several services were renamed.'),
 ('head', 'How to use this workbook'),
 ('Service Crosswalk', 'One row per service from your old folders: which old versions you held, the current name, status, benchmark basis, Learn update date, number of current feature rows (live formula), and the Learn link.'),
 ('Service Baselines (MCSB v1)', 'Every current baseline in one filterable table (one row per security feature). Each row also shows the NIST SP 800-53 Rev. 5, ISO 27001:2022, PCI-DSS v4, CIS v8.1, NIST CSF 2.0 and SOC 2 requirements for its control. Filter by Service and Responsibility = Customer to get a ready-made audit checklist for that service.'),
 ('Security Profiles', 'High-impact service behaviors per service (host/OS access, VNet deployment, customer content at rest).'),
 ('MCSB v2 Controls (Preview)', 'The 81 current benchmark controls with principle, risk, MITRE ATT&CK, implementation steps, criticality and six framework mappings. Use this as the control catalog going forward.'),
 ('MCSB v1 Controls', 'The control set the service baselines are written against, with CIS v8, NIST 800-53 r4 and PCI-DSS 3.2.1 mappings, plus a live lookup showing whether each control ID still exists in MCSB v2 and its v2 title.'),
 ('head', 'Recommended next step'),
 ('Action', 'Retire the three old Drive folders (ASB v1.0, v1.1, v2.0) as reference-only and use this workbook as the single source. Re-check Microsoft Learn when MCSB v2 leaves preview or when v2 service baselines are published.'),
 ('head', 'Sources'),
 ('MCSB v2 overview', 'https://learn.microsoft.com/en-us/security/benchmark/azure/overview'),
 ('MCSB v2 CIS mapping', 'https://learn.microsoft.com/en-us/security/benchmark/azure/mcsb-v2-cis-controls-mapping'),
 ('Security baselines overview', 'https://learn.microsoft.com/en-us/security/benchmark/azure/security-baselines-overview'),
 ('MCSB v1 offline workbook', 'https://github.com/MicrosoftDocs/SecurityBenchmarks/tree/master/Microsoft%20Cloud%20Security%20Benchmark'),
 ('MCSB v2 announcement', 'https://techcommunity.microsoft.com/blog/microsoftdefendercloudblog/-/4468523'),
 ('Retirements', 'Cloud Services (classic) 31 Aug 2024; MySQL Single Server 16 Sep 2024; PostgreSQL Single Server 28 Mar 2025; MariaDB 19 Sep 2025; Data Lake Analytics 29 Feb 2024 (Microsoft Azure Updates and Learn retirement notices).'),
]
r = 1
for k, v in lines:
    if k == 'title':
        ws.cell(row=r, column=1, value=v).font = Font(name=F, bold=True, size=14, color='1F3864'); r += 1; continue
    if k == 'head':
        r += 1; c = ws.cell(row=r, column=1, value=v); c.font = HFONT; c.fill = HFILL
        ws.cell(row=r, column=2).fill = HFILL; r += 1; continue
    a = ws.cell(row=r, column=1, value=k); a.font = Font(name=F, bold=True, size=10); a.alignment = WRAP
    b = ws.cell(row=r, column=2, value=v); b.font = Font(name=F, size=10); b.alignment = WRAP
    if v.startswith('http'): b.hyperlink = v; b.font = Font(name=F, size=10, color='0563C1', underline='single')
    r += 1

# ---------- write tabs ----------
ws = wb.create_sheet('Service Crosswalk')
table(ws, ['Original File (ASB)', 'Versions You Held', 'Current Service Name', 'Status', 'Current Benchmark Basis',
           'Learn Last Updated', 'Current Feature Rows', 'Microsoft "Outdated" Banner', 'Notes', 'Microsoft Learn Baseline'],
      cw_rows, [38, 14, 40, 22, 16, 13, 12, 14, 60, 55])
for i in range(2, len(cw_rows) + 2):
    ws[f'G{i}'] = f'=COUNTIF(\'Service Baselines (MCSB v1)\'!$A:$A,C{i})'
    ws[f'G{i}'].font = BODY; ws[f'G{i}'].number_format = '0'
    st = ws[f'D{i}'].value
    ws[f'D{i}'].fill = PatternFill('solid', fgColor=STATUS_FILL.get(st, 'FFFFFF'))
    u = ws[f'J{i}'].value
    if u: ws[f'J{i}'].hyperlink = u; ws[f'J{i}'].font = Font(name=F, size=9, color='0563C1', underline='single')
n = len(cw_rows) + 1
ws[f'A{n+2}'] = 'Totals'; ws[f'A{n+2}'].font = Font(name=F, bold=True, size=9)
ws[f'B{n+2}'] = 'Services'; ws[f'C{n+2}'] = f'=COUNTA(C2:C{n})'
ws[f'B{n+3}'] = 'With a Microsoft baseline on Learn'; ws[f'C{n+3}'] = f'=COUNTIF(E2:E{n},"MCSB v1.0")'
ws[f'B{n+4}'] = 'Feature rows consolidated'; ws[f'C{n+4}'] = f'=SUM(G2:G{n})'
ws[f'B{n+5}'] = 'Flagged outdated by Microsoft'; ws[f'C{n+5}'] = f'=COUNTIF(H2:H{n},"Yes")'
for rr in range(n + 2, n + 6):
    for cc in 'BC': ws[f'{cc}{rr}'].font = Font(name=F, size=9, bold=(cc == 'C'))

ws = wb.create_sheet('Service Baselines (MCSB v1)')
table(ws, ['Service', 'Control Domain', 'MCSB Control ID', 'MCSB Control Title', 'Security Feature', 'Feature Description',
           'Supported', 'Enabled by Default', 'Configuration Responsibility', 'Feature Notes', 'Configuration Guidance',
           'Azure Policy Built-in Definitions (Defender for Cloud monitoring)', 'Reference'],
      bl_rows, [30, 18, 10, 32, 28, 40, 10, 10, 14, 45, 60, 45, 45])
# framework columns pulled live from the MCSB v2 tab by control ID
V2 = "'MCSB v2 Controls (Preview)'"
fwcols = [('NIST SP 800-53 Rev.5', 'J'), ('ISO 27001:2022', 'N'), ('PCI-DSS v4', 'K'), ('CIS Controls v8.1', 'L'), ('NIST CSF 2.0', 'M'), ('SOC 2', 'O')]
for j, (h, src) in enumerate(fwcols):
    col = get_column_letter(14 + j)
    c = ws[f'{col}1']; c.value = h; c.font, c.fill, c.alignment, c.border = HFONT, PatternFill('solid', fgColor='7B2D45'), Alignment(wrap_text=True, vertical='center'), BORDER
    ws.column_dimensions[col].width = 18
    for i in range(2, len(bl_rows) + 2):
        cell = ws[f'{col}{i}']
        cell.value = f'=IFERROR(INDEX({V2}!${src}:${src},MATCH($C{i},{V2}!$A:$A,0)),"Not in MCSB v2")'
        cell.font, cell.alignment, cell.border = BODY, WRAP, BORDER
ws.auto_filter.ref = f'A1:S{len(bl_rows) + 1}'
ws['U1'] = 'Note: columns N to S look up each row\'s MCSB control ID on the MCSB v2 Controls tab. "Not in MCSB v2" marks the v1-only controls (IM-9, GS-1 to GS-11); their older mappings are on the MCSB v1 Controls tab.'
ws['U1'].font = Font(name=F, size=9, italic=True); ws['U1'].alignment = WRAP; ws.column_dimensions['U'].width = 50

ws = wb.create_sheet('Security Profiles')
table(ws, ['Service', 'Product Category', 'Customer Can Access Host / OS', "Deployable Into Customer's VNet", 'Stores Customer Content at Rest'],
      prof_rows, [42, 24, 18, 18, 18])

ws = wb.create_sheet('MCSB v2 Controls (Preview)')
table(ws, ['Control ID', 'Domain', 'Control Title', 'Criticality', 'Security Principle', 'Risk to Mitigate', 'MITRE ATT&CK',
           'Implementation Sub-controls', 'Implementation Guidance (detail)', 'NIST SP 800-53 Rev.5', 'PCI-DSS v4',
           'CIS Controls v8.1', 'NIST CSF 2.0', 'ISO 27001:2022', 'SOC 2', 'Microsoft Learn'],
      v2_rows, [9, 20, 36, 11, 50, 50, 40, 40, 70, 18, 16, 14, 16, 16, 12, 40])
for i in range(2, len(v2_rows) + 2):
    c = ws[f'P{i}']; c.hyperlink = c.value; c.font = Font(name=F, size=9, color='0563C1', underline='single')
    # keep long text rows readable
    ws.row_dimensions[i].height = 150

ws = wb.create_sheet('MCSB v1 Controls')
table(ws, ['Control ID', 'Domain', 'Recommendation', 'Security Principle', 'Azure Guidance', 'CIS Controls v8', 'NIST SP800-53 r4',
           'PCI-DSS v3.2.1', 'Still in MCSB v2?', 'MCSB v2 Title'],
      v1_rows, [9, 22, 36, 50, 60, 30, 30, 12, 11, 40])
for i in range(2, len(v1_rows) + 2):
    ws[f'I{i}'] = f'=IF(ISNUMBER(MATCH(A{i},\'MCSB v2 Controls (Preview)\'!$A:$A,0)),"Yes","No - removed")'
    ws[f'J{i}'] = f'=IFERROR(INDEX(\'MCSB v2 Controls (Preview)\'!$C:$C,MATCH(A{i},\'MCSB v2 Controls (Preview)\'!$A:$A,0)),"")'
    for cc in 'IJ': ws[f'{cc}{i}'].font = BODY; ws[f'{cc}{i}'].alignment = WRAP; ws[f'{cc}{i}'].border = BORDER

wb.move_sheet('MCSB v2 Controls (Preview)', offset=-2)
wb.move_sheet('MCSB v1 Controls', offset=-2)
for s in wb.worksheets: s.sheet_view.zoomScale = 90
out = '/home/claude/Azure Security Baselines - Consolidated MCSB Dec 2026.xlsx'
wb.save(out)
print(out, len(cw_rows), len(bl_rows), len(prof_rows), len(v1_rows), len(v2_rows), wb.sheetnames)
