import re,glob,sys
host={}
idx=open('index.html').read()
for m in re.finditer(r'id="(\w+)" data-composition-id[^>]*data-start="([\d.]+)"',idx): host[m.group(1)]=float(m.group(2))
out=[]
for f in sorted(glob.glob('compositions/*.html')):
    sid=f.split('/')[-1][:-5]
    for m in re.finditer(r'<div id="([\w-]+)" class="clip shot[^"]*" data-start="([\d.]+)" data-duration="([\d.]+)"',open(f).read()):
        a=host[sid]+float(m.group(2));d=float(m.group(3))
        out.append((a,m.group(1),a+min(d*0.6,d-0.05)))
out.sort()
for a,n,t in out: print('%.2f %s %.2f'%(a,n,t))
