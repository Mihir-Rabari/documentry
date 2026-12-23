import json,sys
t=open(__import__('os').environ.get('AIDOC_REF',__import__('os').path.join(__import__('os').path.dirname(__file__),'..','..','_ref'))+'/check.json').read()
d,_=json.JSONDecoder().raw_decode(t[t.index('\n{'):].strip())
for sec in ('layout','contrast','craft'):
    for f in d[sec]['findings']:
        if f['severity']=='info' and '-i' not in sys.argv: continue
        print(sec,f['severity'],f['code'],f.get('time',''),f.get('selector',''),'|',f['message'][:150],'|',f.get('text',''))
