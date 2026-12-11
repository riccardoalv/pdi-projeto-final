import numpy as np,sys,glob,os
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap as L
from scipy.ndimage import maximum_filter
from PIL import Image
S=sys.argv[1]; D='apresentacao/img/'
cm=L.from_list('x',['#0B1020','#16336b','#2f7de1','#8fd0ff','#ffffff']); cp=L.from_list('p',['#0B1020','#0B1020','#ff9a3c','#fff1dc'])
for f in glob.glob(S+'/fs_*_espectro.csv'):
    n=os.path.basename(f)[3:-13]; A=np.loadtxt(f,delimiter=','); P=np.loadtxt(f.replace('espectro','picos'),delimiter=',')
    a=np.clip((A-np.percentile(A,1))/(np.percentile(A,99.8)-np.percentile(A,1)),0,1)
    v=np.roll(a,0); Image.fromarray((cm(v)[...,:3]*255).astype('uint8')).resize((768,768),0).save(D+f'esp_{n}.png')
    q=P.copy(); u=np.arange(256)-128; q[abs(u)<=3,:]=0; q[:,abs(u)<=3]=0
    # mantem picos axiais nos harmonicos
    for k in range(-128,128,32):
        for (y,x) in ((k+128,128),(128,k+128)):
            if k: q[y,x]=P[y,x]
    q=np.clip(q/1.0,0,1); q=maximum_filter(np.pad(q,8,mode="wrap"),5); Image.fromarray((cp(q)[...,:3]*255).astype('uint8')).resize((768,768),0).save(D+f'pic_{n}.png')
    print(n,'max',P.max().round(2),'n>0.5',(P>.5).sum())
fs=sorted(glob.glob(D+'pic_*.png')); m=Image.new('RGB',(len(fs)*200,400))
for i,f in enumerate(fs): m.paste(Image.open(f).resize((198,198)),(i*200,0)); m.paste(Image.open(f.replace('pic_','esp_')).resize((198,198)),(i*200,200)); 
m.save(S+'/esp.png'); print([os.path.basename(f) for f in fs])
