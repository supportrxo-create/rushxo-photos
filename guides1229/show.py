"""Read-only: print the text and heading structure of given pages."""
import re,html,sys
for f in sys.argv[1:]:
    s=open(f,encoding='utf-8',errors='replace').read()
    a=s.find('<main');a=a if a>0 else s.find('</header>');b=s.rfind('</main>');b=b if b>0 else s.rfind('<footer')
    t=re.sub(r'<(script|style|svg)[\s\S]*?</\1>','',s[a:b])
    t=re.sub(r'<h([1-4])[^>]*>',r' ##\1 ',t);t=re.sub(r'<li[^>]*>',' * ',t)
    t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',t)))
    print('=====',f[-62:],len(re.findall(r'\w+',t)),'words');print(t[:int(2300)])
