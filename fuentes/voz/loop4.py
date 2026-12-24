import numpy as np,json,subprocess
src=open('loop3.py').read().split("def env")[0];exec(src)
R=[r for r in json.load(open('/tmp/cand.json')) if r[4]-r[3]>60]
H=240;N=2048;w=np.hanning(N).astype('f4')
mel=None
F=(len(mo)-N)//H;S=np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(mo,N)[::H][:F]*w,axis=1)).astype('f4')
fr=np.fft.rfftfreq(N,1/SR);ed=np.geomspace(50,14000,41);B=np.stack([S[:,np.maximum(np.searchsorted(fr,a),0):max(np.searchsorted(fr,b),np.searchsorted(fr,a)+1)].mean(1) for a,b in zip(ed[:-1],ed[1:])],1);L=np.log1p(B*4);O=np.maximum(0,np.diff(L,axis=0,prepend=L[:1]));o=O.sum(1)
Z=(L-L.mean(0))/L.std(0);Oz=(O-O.mean(0))/O.std(0);fps=200;out=[]
for sc,c,v,ta,tb in R:
    ia,ib=round(ta*fps),round(tb*fps);W=5*fps
    if ib+W+12>F or ia<W:continue
    A=Oz[ia-W:ia+W];co=[(float((A*Oz[ib+k-W:ib+k+W]).mean()),k) for k in range(-12,13)];cr,k=max(co)
    ib2=ib+k;d=float((Z[ia-60:ia+60]*Z[ib2-60:ib2+60]).mean())
    nx=o[ia-3:ia+6].max();out.append((cr+.35*d+.5*sc,cr,d,sc,ia/fps,ib2/fps))
out.sort(reverse=True)
for r in out[:12]:print([round(x,3) for x in r])
print('correl. ritmica tipica',np.median([r[1] for r in out]))
def build(ta,tb,write=False):
    ia,ib=round(ta*SR),round(tb*SR);bx=None
    for sh in range(-60,20,4):  # instante más flojo antes del golpe
        a=ia+sh*48;e=float((mo[a-240:a+240]**2).mean()+(mo[ib+sh*48-240:ib+sh*48+240]**2).mean());bx=min(bx or (9e9,0),(e,sh))
    ia+=bx[1]*48;ib+=bx[1]*48;res=[]
    for ms in (12,30,60,110):
        fd=int(ms*48);t=np.linspace(0,np.pi/2,fd)[:,None];y=x[:ib].copy();y[ib-fd:]=x[ib-fd:ib]*np.cos(t)+x[ia-fd:ia]*np.sin(t);y=np.concatenate([y,x[ia:ia+SR*8]]);z=y.mean(1);lp=z[ib-6*SR:ib+6*SR]
        P=np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(lp,2048)[::480]*w,axis=1));fl=np.maximum(0,np.diff(np.log1p(P*3),axis=0)).sum(1);pk=np.array([fl[i:i+22].max() for i in range(0,1150,43)]);res.append((fl[588:610].max(),ms,(pk<fl[588:610].max()).mean(),y,ia,ib,fl[588:610].argmax()))
    return min(res,key=lambda r:abs(r[2]-.6))
sel=[]
for r in out[:14]:
    q=build(r[4],r[5]);sel.append((r[0]-.6*max(0,q[2]-.8),r,q));print([round(v,2) for v in r[4:]],'percentil golpe',round(q[2],2),'fundido',q[1])
sel.sort(key=lambda z:-z[0]);_,r,q=sel[0];y,ia,ib=q[3:6];y=y[:ib+SR].copy();y*=.89/np.abs(y).max();y.astype('f4').tofile('/tmp/y.raw')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i','/tmp/y.raw','-map_metadata','-1','-c:a','libmp3lame','-b:a','160k','/home/claude/bingo/musica.mp3'],check=True)
rm=lambda s:float(np.sqrt((s**2).mean()));m=y.mean(1);print('ELEGIDO',ia/SR,ib/SR,'vuelta',(ib-ia)/SR,'percentil',q[2],'nivel 2s',rm(m[ib-2*SR:ib]),rm(x[ia:ia+2*SR].mean(1)))
json.dump([ia/SR,ib/SR],open('/tmp/loop.json','w'))
