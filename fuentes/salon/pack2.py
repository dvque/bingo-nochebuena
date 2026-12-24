
import numpy as np,json,base64,gzip,cv2,sys
S=sys.argv[1];RESO=int(sys.argv[2]);D='/home/claude/bingo/';MA=json.load(open('/tmp/mats.json'));R=4.0;names=list(MA)
def smooth(a):
    e=np.sqrt(np.clip(np.nan_to_num(a)/R,0,1)).astype('f');m=cv2.medianBlur(e,3);bad=(e>m*1.35+.02);e=np.where(bad,m,e);return cv2.bilateralFilter(e,7,.10,2.2)
for n,nm,res in(('A','ambiente',RESO),('F','fuego',RESO*5//8)):
    e=smooth(np.load(f'{S}_{n}.npy'));e=cv2.resize(e,(res,res),interpolation=cv2.INTER_AREA) if e.shape[0]!=res else e
    cv2.imwrite(D+f'luz-{nm}.webp',(e*255+.5).clip(0,255).astype('u1')[::-1,:,::-1],[cv2.IMWRITE_WEBP_QUALITY,88])
g=np.load(S+'_geo.npz');buf=bytearray();b={};out={}
def put(k,a):
    while len(buf)%4:buf.append(0)
    b[k]=[len(buf),int(a.size)];buf.extend(a.tobytes())
for k in('room','dense'):
    p,nr,u,l,li,m=[g[f'{k}_{x}'] for x in('p','n','u','l','li','m')];o=p.min(0);s=np.ptp(p,axis=0);mi=np.array([names.index(x.split('.0')[0]) for x in m]);od=np.argsort(mi,kind='stable');ix=(od[:,None]*3+np.arange(3)).ravel();mi=mi[od]
    P=((p[ix]-o)/s*65535+.5).astype('u2');N=(nr[ix]*127).round().astype('i1');U=u[ix].astype('f4');cols=[P,N,(U*512).round().astype('i4')]
    if k=='room':X=[(np.clip(l[ix],0,1)*65535+.5).astype('u2')]
    else:
        X=[];pk=np.unique(np.c_[P.astype('i4')//2,(N//24).astype('i4')],axis=0,return_inverse=True)[1].ravel();cn=np.bincount(pk)
        for n in 'AF':
            c=np.minimum(np.nan_to_num(np.load(f'{S}_{n}_dense.npy'))[li][ix],R*1.5);c=np.stack([np.bincount(pk,c[:,i])/cn for i in range(3)],1)[pk]
            X.append((np.sqrt(np.clip(c/R,0,1))*255+.5).astype('u1'))
    key=np.concatenate([x.astype('i4') for x in cols+X],1);_,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
    rk=np.empty(len(fi),'i8');first=np.full(len(fi),1<<60);np.minimum.at(first,inv,np.arange(len(inv)));q=np.argsort(first);rk[q]=np.arange(len(fi));inv=rk[inv];fi=fi[q]
    put(k+'_p',P[fi]);put(k+'_n',N[fi]);put(k+'_u',np.round(U[fi]*2048)/2048);put(k+'_i',inv.astype('u4'))
    if k=='room':put('room_l',X[0][fi])
    else:put('dense_A',X[0][fi]);put('dense_F',X[1][fi])
    G=[];st=0
    for x in dict.fromkeys(mi.tolist()):n=int((mi==x).sum())*3;G.append([x,st,n]);st+=n
    out[k]=dict(o=o.tolist(),s=s.tolist(),g=G);print(k,'vertices',len(fi),'grupos',len(G))
z=np.load('/tmp/fir.npz');put('tw',z['tw']);put('tc',z['tc']);put('fm',z['M'][:,:3,:].astype('f4'))
t=np.load(S+'_A_probe.npy')+.7*np.load(S+'_F_probe.npy');t=t.reshape(-1,4,3).mean(1);t=t*.75+.25*t.mean(1,keepdims=True);TR=6.;print('luz abeto',np.percentile(t,[5,50,95]));put('fc',(np.sqrt(np.clip(t/TR,0,1))*255).astype('u1'))
zz=gzip.compress(bytes(buf),9);out.update(b=b,z=base64.b64encode(zz).decode(),r=R,tr=TR,ga=float(sys.argv[3]),gf=float(sys.argv[4]),mats=[dict(n=n,c=v['c'],tex=v['tex'],gloss=v['gloss'],rough=v['rough'],bump=v['bump'],tint=v['tint'],alpha=v['alpha'],two=v['two']) for n,v in MA.items()])
json.dump(out,open(D+'salon.json','w'));print('MB bruto',len(buf)/1e6,'gz',len(zz)/1e6)
