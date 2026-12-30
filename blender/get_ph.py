# Poly Haven (CC0) yükləyicisi, cari qovluğa yazır. İstifadə: get_ph.py mod|tex|hdr <ad,ad,...> [1k|2k]
import json,os,sys,urllib.request,concurrent.futures as cf
H={'User-Agent':'sim-asset-fetch/1.0'}
def get(u,p=None):
    for k in range(4):
        try:
            d=urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=40).read()
            if p: os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(d)
            return d
        except Exception as e: err=e
    print('FAIL',u,err); return None
def tex(n,r='1k',maps=('Diffuse','nor_gl','arm','Rough')):
    f=json.loads(get('https://api.polyhaven.com/files/'+n) or '{}'); o=[]
    for m in maps:
        if m in f and r in f[m]:
            if m=='Rough' and 'arm' in f: continue
            e=f[m][r].get('jpg') or f[m][r].get('png'); o.append((e['url'],f'{"t2k" if r=="2k" else "tex"}/{n}/{m}.jpg'))
    return o
def mod(n,r='1k'):
    f=json.loads(get('https://api.polyhaven.com/files/'+n) or '{}')
    if 'gltf' not in f: print('no gltf',n); return []
    g=f['gltf'].get(r,list(f['gltf'].values())[0])['gltf']; return [(g['url'],f'mod/{n}/{n}.gltf')]+[(v['url'],f'mod/{n}/{k}') for k,v in g['include'].items()]
def hdr(n,r):
    f=json.loads(get('https://api.polyhaven.com/files/'+n) or '{}'); return [(f['hdri'][r]['hdr']['url'],f'hdr/{n}_{r}.hdr')]
kind=sys.argv[1]; items=sys.argv[2].split(','); r=sys.argv[3] if len(sys.argv)>3 else '1k'
fn={'tex':tex,'mod':mod,'hdr':hdr}[kind]
with cf.ThreadPoolExecutor(8) as ex:
    L=[x for l in ex.map(lambda n:fn(n,r),items) for x in l]
    list(ex.map(lambda a:get(*a) if not os.path.exists(a[1]) else 0,L))
print(kind,len(L),'files')
