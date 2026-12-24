"""usage: check.py file.html ... : format checks for a library fragment"""
import sys,re
from html.parser import HTMLParser
IDS="story products chain industry numbers quarter growth people owners price cases watch sources".split()
OK=set("tbl n note tag g key two tiles tile hero crumb meta sub k v d".split())
VOID={'br','hr','meta','link','img','input','wbr','col'}
class P(HTMLParser):
    def __init__(s): super().__init__(); s.st=[];s.err=[];s.ids=[];s.nav=[];s.text=[];s.tiles=0;s.h=None;s.c=0
    def handle_starttag(s,t,a):
        a=dict(a); L=s.getpos()[0]
        if t in('script','style','img','link','iframe'): s.err.append(f'{L}: banned <{t}>')
        if 'style' in a: s.err.append(f'{L}: inline style')
        cl=(a.get('class')or'').split()
        for c in cl:
            if c not in OK: s.err.append(f'{L}: class {c}')
        s.tiles+='tile' in cl
        if t=='section': s.ids.append(a.get('id'))
        if t=='a' and 'nav' in s.st: s.nav.append(a.get('href'))
        if t=='table': s.h=None
        if t=='tr': s.c=0
        if t in('td','th'): s.c+=int(a.get('colspan',1))
        if t not in VOID: s.st.append(t)
    def handle_endtag(s,t):
        L=s.getpos()[0]
        if t in VOID:return
        if not s.st or s.st[-1]!=t: s.err.append(f'{L}: </{t}> closes {s.st[-3:]}'); 
        if t in s.st:
            while s.st.pop()!=t: pass
        if t=='tr':
            if s.h is None: s.h=s.c
            elif s.c!=s.h: s.err.append(f'{L}: row has {s.c} cells, header {s.h}')
    def handle_data(s,d): s.text.append(d)
# the connections standard: tools/CONNECTIONS.md
BLOCKS=[('story','What, why and how'),('products','What one unit earns'),('numbers','Seven checks on the filings'),('chain','Where it sits in the chain'),('chain','What goes in and who supplies it'),('chain','Who buys and why they stay'),('chain','If one link moves'),('chain','Companies it is tied to'),('industry','Peers in India'),('industry','Peers abroad'),('watch','What is still not public')]
def lacking(t):
    out=[]
    for s,h in BLOCKS:
        m=re.search(r'<section id="%s">(.*?)</section>'%s,t,re.S)
        if not m or not re.search(r'<h3>\s*%s\s*</h3>'%re.escape(h),m.group(1)): out.append(s+': '+h)
    return out
def filedate(t):
    import datetime
    m=re.search(r'Business file · (\d{1,2} \w{3})\w* (\d{4})',t)
    try: return str(datetime.datetime.strptime(m.group(1)+' '+m.group(2),'%d %b %Y').date())
    except Exception: return ''
bad=0
for f in (sys.argv[1:] if __name__=='__main__' else []):
    t=open(f,encoding='utf-8').read(); p=P(); p.feed(t); p.close(); x=re.sub(r'\s+',' ',''.join(p.text)); e=p.err
    if p.st: e.append(f'unclosed {p.st}')
    if not t.startswith('<!DOCTYPE html>'): e.append('no doctype')
    if t.count('<article')!=1: e.append('article count')
    if p.ids!=IDS: e.append(f'sections {p.ids}')
    if p.tiles!=6: e.append(f'tiles {p.tiles}')
    if '\u2014' in x or '\u2015' in x: e.append('em dash')
    for m in re.finditer(r',\s+and\b',x,re.I): e.append('comma and: '+x[max(0,m.start()-40):m.end()+15])
    if re.search(r'stock\s*scans|the\s*wrap\b',t,re.I): e.append('vendor name')
    for q in ['These are measurements. Niveshak takes no view on the price.','What supports the business','What argues against','Limits','Said and done']:
        if q.lower() not in x.lower(): e.append('missing text: '+q)
    miss=lacking(t)
    if miss and filedate(t)>='2026-12-25': e+=['tools/CONNECTIONS.md block missing, '+m for m in miss]
    print(f,len(t),'tables',t.count('<table'),'OK' if not e else 'FAIL'); [print('  ',i) for i in e]; bad|=bool(e)
if __name__=='__main__': sys.exit(bad)
