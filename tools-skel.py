import re,sys
t=open(sys.argv[1],encoding='utf-8',errors='replace').read()
i=t.find('<main'); j=t.find('</main>')
s=t[i if i>=0 else t.find('<body'):j if j>0 else len(t)]
s=re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>','',s,flags=re.S)
s=re.sub(r'<!--.*?-->','',s,flags=re.S)
s=re.sub(r'>([^<]{18})[^<]{6,}<',r'>\1..<',s)
s=re.sub(r'(<(li|tr|details)[^>]*>.*?</\2>)(\s*<\2[^>]*>.*?</\2>)+',r'\1[+more]',s,flags=re.S)
print(len(t), s[:int(sys.argv[2]) if len(sys.argv)>2 else 3000])
