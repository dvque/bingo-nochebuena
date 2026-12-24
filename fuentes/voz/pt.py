import onnxruntime as ort,numpy as np,glob,json,unicodedata
from kokoro_onnx.tokenizer import Tokenizer
import phonemizer
TK=Tokenizer()
def phon(t):
    out=''
    import re
    for w in re.split(r'([¡!¿?.,;:]+)',t):
        if not w.strip():continue
        if re.fullmatch(r'[¡!¿?.,;:]+',w):out=out.rstrip()+''.join(c for c in w if c not in '¡¿')+' '
        else:out+=phonemizer.phonemize(w.strip(),language='es',backend='espeak',preserve_punctuation=False,with_stress=True).strip()+' '
    return out.strip()
class P:
    def __init__(s,n):
        d=f'/tmp/es/vits-piper-es_ES-{n}/';m=glob.glob(d+'*.onnx')[0];s.s=ort.InferenceSession(m,providers=['CPUExecutionProvider']);c=json.load(open(m+'.json'));s.map=c['phoneme_id_map'];s.sr=c['audio']['sample_rate'];s.n=c.get('num_speakers',1);s.inf=c['inference']
    def __call__(s,ph,sid=0,length=1.,noise=None,nw=None):
        ids=[*s.map['^']]
        for ch in unicodedata.normalize('NFD',ph):
            if ch in s.map:ids+=[*s.map['_'],*s.map[ch]] if ids[-1]!=0 else s.map[ch]
            else:print('falta',repr(ch))
        ids2=[]
        for ch in ['^',*[c for c in unicodedata.normalize('NFD',ph) if c in s.map],'$']:ids2+=s.map[ch]+s.map['_']
        f={'input':np.array([ids2],'i8'),'input_lengths':np.array([len(ids2)],'i8'),'scales':np.array([s.inf['noise_scale'] if noise is None else noise,length,s.inf['noise_w'] if nw is None else nw],'f4')}
        if s.n>1:f['sid']=np.array([sid],'i8')
        return s.s.run(None,f)[0].squeeze().astype('f4')
