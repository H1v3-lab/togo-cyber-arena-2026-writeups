import json,sys,base64
ev=[json.loads(l) for l in open(sys.argv[1])]
c={e['ProcessGuid']:e for e in ev if e['EventID']==1}
t={e['ProcessGuid']:e['UtcTime'] for e in ev if e['EventID']==5}
for g,e in c.items():
    p=e['ParentProcessGuid']
    if p in t and t[p]<e['UtcTime']:
        print(e['Image'],e['ProcessId'])
        print(base64.b64decode(e['CommandLine'].split()[-1]).decode('utf-16le'))
