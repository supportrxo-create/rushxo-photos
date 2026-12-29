"""Read-only: page text after the header, any template."""
import re,html,sys
a0,n=int(sys.argv[1]),int(sys.argv[2])
for f in sys.argv[3:]:
    s=open(f,encoding='utf-8',errors='replace').read()
    T=re.search(r'<title>(.*?)</title>',s,re.S);D=re.search(r'name="description"[^>]*content="([^"]*)',s)
    tags=re.findall(r'<(main|header|footer|article|section|aside)\b',s)
    i=s.find('<h1');j=s.rfind('<footer');j=j if j>i else len(s)
    t=re.sub(r'<(script|style|svg)[\s\S]*?</\1>','',s[max(i,0):j])
    t=re.sub(r'<(h[1-4]|c2)[^>]*>',r' ##\1 ',t);t=re.sub(r'<li[^>]*>',' * ',t)
    t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',t)))
    print('=====',f[-60:],len(s),'words',len(t.split()),'h1',s.count('<h1'),' '.join(tags)[:120]);print('T:',T and T[1],'| D:',D and D[1]);print(t[a0:a0+n])
