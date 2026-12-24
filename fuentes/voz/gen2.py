import os,sys,json,base64,subprocess,re,numpy as np
sys.path.insert(0,'/tmp/es');src=open('/home/claude/work/voz.py').read();v,sp,name,mode=sys.argv[1],float(sys.argv[2]),sys.argv[3],sys.argv[4]
body=src[src.index("U='cero"):src.index("out={}")];exec(body)
if 'noel' in name:P.update(empezamos='¡Jo, jo, jo! ¡Empezamos!',bingo='¡Jo, jo, jo! ¡Bingo! ¡Tenemos bingo!',hola='¡Jo, jo, jo! ¡Hola, familia! ¡Que empiece el bingo!',navidad='¡Feliz Navidad a todos! ¡Jo, jo, jo!')
from cast import *
only=os.environ.get('SOLO');out=json.load(open(f'/tmp/voz-{name}.json')) if only else {}
if only:import cast;cast.FORCE=True;P={k:P[k] for k in only.split(',')}
TOT=BAD=0;lst=[];secs=0
if mode=='kokoro':
    from kokoro_onnx import Kokoro
    k=Kokoro('/tmp/kokoro-v1.0.onnx','/tmp/voices-v1.0.bin')
    def syn(t):
        ph=k.tokenizer.phonemize(t,'es');best=None
        for s in(sp,sp*.95,sp*1.05,sp*.9):
            a,sr=k.create(ph,voice=v,speed=s,is_phonemes=True);y,n,b=castellano(ph,a.astype('f8'),sr)
            if best is None or b<best[3]:best=(y,sr,n,b)
            if b==0:break
        return best
else:
    from pt import P as Pip,phon
    import pyworld as pw
    m=Pip(v);sid=int(sys.argv[5])
    def syn(t):
        a=m(phon(t),sid,1/sp,.8,.95).astype('f8');sr=m.sr;f,tt=pw.harvest(a,sr,f0_floor=60,f0_ceil=400);f=pw.stonemask(a,f,tt,sr);S=pw.cheaptrick(a,f,tt,sr);A=pw.d4c(a,f,tt,sr);md=np.median(f[f>0]);g=np.where(f>0,(f/md)**1.55*md*float(sys.argv[6]),0);q=S.shape[1];x=np.minimum(np.arange(q)/.90,q-1);i=x.astype(int);S2=S[:,i]*(1-(x-i))+S[:,np.minimum(i+1,q-1)]*(x-i);return pw.synthesize(np.ascontiguousarray(g),np.ascontiguousarray(S2),A,sr),sr,0,0
for key,t in P.items():
    a,sr,n,b=syn(t.replace('...',''));TOT+=n;BAD+=b
    if b:lst.append(key)
    e=np.abs(a);ix=np.where(e>.010*e.max()/.5)[0];a=a[max(0,ix[0]-500):ix[-1]+1500].copy();a[:240]*=np.linspace(0,1,240);a[-700:]*=np.linspace(1,0,700);r=np.sqrt(np.mean(a[np.abs(a)>.03*np.abs(a).max()]**2));a=np.tanh(a*.18/r);secs+=len(a)/sr
    p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-af','highpass=f=60,bass=g=2.5:f=140,treble=g=1.5:f=3500,alimiter=limit=0.95','-map_metadata','-1','-c:a','libmp3lame','-b:a','56k','-f','mp3','-'],input=a.astype('f4').tobytes(),capture_output=True);out[key]=base64.b64encode(p.stdout).decode()
json.dump(out,open(f'/tmp/voz-{name}.json','w'));print(name,len(out),'clips',round(secs),'s','zetas',TOT,'sin localizar',BAD,lst,flush=True)
