"""Prepara os recortes 512x512 a partir dos parquets/zip baixados em ./big (ver README)."""
import pyarrow.parquet as pq,io,os,sys,zipfile,collections,concurrent.futures as cf
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
O='dados/'
def salva(b,cls,i):
    im=Image.open(io.BytesIO(b)); w,h=im.size
    if min(w,h)<512: return
    d=O+cls; os.makedirs(d,exist_ok=True); f=f'{d}/{i}.png'
    if os.path.exists(f): return
    x,y=(w-512)//16*8,(h-512)//16*8; im.convert('RGB').crop((x,y,x+512,y+512)).save(f)
SAFE=lambda s:s.lower().replace(' ','-').replace('/','-')
def sb(n):
    for b in pq.ParquetFile('big/'+n).iter_batches(32,columns=['image','image_id','source']):
        for r in b.to_pylist():
            if r['source']!='glide': salva(r['image']['bytes'],'sbp_'+SAFE(r['source']),r['image_id'])
def of(n):
    cnt=collections.Counter(); p=pq.ParquetFile('big/'+n)
    meta=p.read(columns=['label','model','type']).to_pandas()
    for g in range(p.num_row_groups):
        t=p.read_row_group(g,columns=['image','label','model','type','row_id']).to_pylist()
        for k,r in enumerate(t):
            if r['type']=='video': continue
            b=r['image']['bytes']
            if b[:2]!=b'\xff\xd8': continue      # so JPEG nativo
            try:
                if min(Image.open(io.BytesIO(b)).size)<512: continue
                c=('ofr_' if r['label']=='real' else 'off_')+SAFE(r['model'])
                if cnt[c]>=300: continue
                cnt[c]+=1; salva(b,c,f'{n[5:10]}_{g}_{k}')
            except Exception as e: print(e)
    return dict(cnt)
def dv(_):
    z=zipfile.ZipFile('big/DIV2K_train_HR.zip')
    for n in z.namelist():
        if n.endswith('.png'): salva(z.read(n),'real_div2k_treino',os.path.basename(n)[:-4])
if __name__=='__main__':
    ok=sorted(os.listdir('big'))
    with cf.ProcessPoolExecutor(14) as A:
        fs=[(n,A.submit(of if '00013' in n else dv if 'zip' in n else sb,n)) for n in ok]
        for n,f in fs:
            try: print(n,f.result(),flush=True)
            except Exception as e: print('ERRO',n,e)
