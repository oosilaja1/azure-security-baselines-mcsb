import re,html,json,glob
def txt(s):
    s=re.sub(r'</li>\s*<li>','\n• ',s); s=re.sub(r'<li>','• ',s); s=re.sub(r'</p>\s*<p>','\n',s); s=re.sub(r'<br\s*/?>','\n',s)
    s=re.sub(r'<[^>]+>','',s); s=html.unescape(s)
    return re.sub(r'[ \t]+',' ',re.sub(r'\n\s*\n+','\n',s)).strip()
order=['network-security','identity-management','privileged-access','data-protection','asset-management','logging-threat-detection','incident-response','posture-vulnerability-management','endpoint-security','backup-recovery','devops-security','artificial-intelligence-security']
out=[]
for o in order:
    t=open(f'v2/mcsb-v2-{o}.html').read()
    date=re.search(r'name="ms.date" content="([^"]+)"',t).group(1)[:10]
    main=re.search(r'<main.*?</main>',t,re.S).group(0)
    title=txt(re.search(r'<h1[^>]*>(.*?)</h1>',main,re.S).group(1))
    for blk in re.split(r'(?=<h2 id=)',main)[1:]:
        h=txt(re.search(r'<h2[^>]*>(.*?)</h2>',blk,re.S).group(1))
        mm=re.match(r'([A-Z]{2}-\d+):\s*(.*)',h)
        if not mm: continue
        secs={}
        for s in re.split(r'(?=<h3 id=)',blk)[1:]:
            k=txt(re.search(r'<h3[^>]*>(.*?)</h3>',s,re.S).group(1)); secs[k]=s.split('</h3>',1)[1]
        maps={}
        for li in re.findall(r'<li><strong>(.*?):?</strong>:?\s*(.*?)</li>',secs.get('Control mapping',''),re.S):
            maps[txt(li[0]).rstrip(':')]=txt(li[1])
        subs=[k for k in secs if re.match(r'[A-Z]{2}-\d+\.\d+',k)]
        impl='\n'.join(f'{k}\n{txt(secs[k])}' for k in subs)
        out.append(dict(domain=title,id=mm.group(1),title=mm.group(2),principle=txt(secs.get('Security principle','')),
          risk=txt(secs.get('Risk to mitigate','')),mitre=txt(secs.get('MITRE ATT&CK','')),subs='\n'.join(subs),impl=impl,
          example=txt(secs.get('Implementation example','')),crit=txt(secs.get('Criticality level','')).rstrip('.'),
          maps=maps,date=date,url=f'https://learn.microsoft.com/en-us/security/benchmark/azure/mcsb-v2-{o}#{mm.group(1).lower()}'))
json.dump(out,open('v2controls.json','w'))
print(len(out))
import collections; print(collections.Counter(x['domain'] for x in out))
print(set(k for x in out for k in x['maps']))
print(collections.Counter(x['crit'] for x in out))
x=out[0]; print({k:(v[:200] if isinstance(v,str) else v) for k,v in x.items()})
