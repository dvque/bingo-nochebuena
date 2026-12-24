import numpy as np
from scipy.signal import butter,sosfiltfilt
VOW='aeiou'
def bursts(a,sr):
    n=int(.016*sr);h=int(.004*sr);fr=np.lib.stride_tricks.sliding_window_view(np.pad(a,(n//2,n//2)),n)[::h]*np.hanning(n);S=np.abs(np.fft.rfft(fr))**2;f=np.fft.rfftfreq(n,1/sr);hf=S[:,f>3000].sum(1);e=S.sum(1);ok=(hf/(e+1e-9)>.5)&(e>e.max()*2.5e-4)
    B=[];i=0
    while i<len(ok):
        if ok[i]:
            j=i;gap=0;k=i
            while k<len(ok) and gap<4:
                if ok[k]:j=k;gap=0
                else:gap+=1
                k+=1
            if (j-i)*h/sr>.030:B.append((i*h/sr,(j+1)*h/sr,float(10*np.log10(hf[i:j+1].max()/e.max()))))
            i=j+1
        else:i+=1
    return B
def expected(ph,dur):
    t=0;E=[];ch=[c for c in ph if c not in 'ˈˌː']
    for i,c in enumerate(ch):
        w=1.0 if c in VOW else 2.6 if c in '.,!?' else .15 if c==' ' else 1.25 if c in 'sθ' else .75
        if c in 'sθʃ':E.append((c,t+w/2))
        t+=w
    return [(c,x/t*dur) for c,x in E]
def align(ph,a,sr):
    v=np.where(np.abs(a)>.02*np.abs(a).max())[0];t0,t1=v[0]/sr,v[-1]/sr;E=[(c,t0+x) for c,x in expected(ph.rstrip('.!? '),t1-t0)];B=bursts(a,sr);n,m=len(E),len(B);C=np.full((n+1,m+1),9e9);C[0]=0;K={}
    for i in range(n+1):
        for j in range(m+1):
            if i==0:
                C[0,j]=j*.05;K[0,j]='b' if j else None;continue
            o=[(C[i-1,j]+(.35 if E[i-1][0]=='θ' else .16),'e')]
            if j:
                c=.5*(B[j-1][0]+B[j-1][1]);o+=[(C[i,j-1]+.05,'b'),(C[i-1,j-1]+abs(c-E[i-1][1]),'m')]
            C[i,j],K[i,j]=min(o)
    i,j=n,m;R=[]
    while i or j:
        k=K[i,j]
        if k=='m':R.append((E[i-1][0],B[j-1],E[i-1][1]));i-=1;j-=1
        elif k=='e':R.append((E[i-1][0],None,E[i-1][1]));i-=1
        else:j-=1
    return R[::-1]
FORCE=False
rg=np.random.default_rng(1)
def castellano(ph,a,sr):
    """cambia cada θ mal dicha (como s) por una interdental: ruido suave, difuso, unos 13 dB más débil"""
    y=a.copy();bad=0;nn=0
    AL=align(ph,a,sr);used=[b for _,b,_ in AL if b]
    for c,b,e in AL:
        if c!='θ':continue
        nn+=1
        if b is None:
            bad+=1
            if not FORCE:continue
            h=sosfiltfilt(butter(3,3000,'high',fs=sr,output='sos'),a)**2;w=int(.05*sr);h=np.convolve(h,np.ones(w)/w,'same');t=np.arange(len(a))/sr;h[np.abs(t-e)>.16]=0
            for u in used:h[(t>u[0]-.05)&(t<u[1]+.05)]=0
            p=int(np.argmax(h))/sr;b=(p-.04,p+.04,0);used.append(b)
        i,j=max(0,int((b[0]-.006)*sr)),min(len(a),int((b[1]+.006)*sr));L=j-i;seg=a[i:j];lo=sosfiltfilt(butter(3,1100,'low',fs=sr,output='sos'),seg) if L>60 else seg*0;r=np.sqrt(np.mean((seg-lo)**2))
        nz=rg.normal(0,1,L+2400);nz=sosfiltfilt(butter(2,[1400,min(8800,sr*.46)],'band',fs=sr,output='sos'),nz)[1200:1200+L];w=np.sin(np.linspace(0,np.pi,L))**.45;nz=nz/np.sqrt(np.mean(nz**2))*r*.24*w
        q=lo*.9+nz+(seg-lo)*.07;f=min(L//3,int(.010*sr));g=np.ones(L)
        if i>0:g[:f]=np.sin(np.linspace(0,np.pi/2,f))**2
        if j<len(a):g[-f:]=np.cos(np.linspace(0,np.pi/2,f))**2
        y[i:j]=seg*(1-g)+q*g
    return y,nn,bad
