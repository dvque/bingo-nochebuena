import sys,json,base64,subprocess,time,numpy as np
from kokoro_onnx import Kokoro
v,sp=sys.argv[1],float(sys.argv[2]);k=Kokoro('/tmp/kokoro-v1.0.onnx','/tmp/voices-v1.0.bin')
U='cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete dieciocho diecinueve veinte veintiuno veintidós veintitrés veinticuatro veinticinco veintiséis veintisiete veintiocho veintinueve'.split();D=['','','','treinta','cuarenta','cincuenta','sesenta','setenta','ochenta','noventa']
def w(n):
    if n<30:return U[n]
    if n<100:return D[n//10]+(' y '+U[n%10] if n%10 else '')
    if n==100:return 'cien'
    h={1:'ciento',2:'doscientos',3:'trescientos'}[n//100];return h+(' '+w(n%100) if n%100 else '')
def un(n):
    s=w(n);return 'un' if n==1 else s.replace('veintiuno','veintiún') if s.endswith('veintiuno') else s[:-1] if s.endswith(' uno') else s
NICK={6:'¡Los Reyes Magos!',12:'¡Las doce uvas!',15:'¡La niña bonita!',22:'¡Los dos patitos!',24:'¡Nochebuena!',25:'¡Navidad!',28:'¡Los Santos Inocentes!',31:'¡Nochevieja!',33:'¡La edad de Cristo!',90:'¡El abuelo!'}
L=['¡El {n}!','¡Y sale el {n}!','¡{N}!','¡Atención! ¡El {n}!','¡Ojo, que llega el {n}!','¡Aquí está el {n}!','¡Y ahora, el {n}!']
P={}
for n in range(1,91):
    t=L[n*5%7].format(n=w(n),N=w(n)[0].upper()+w(n)[1:])
    if n>9:t+=' ¡'+U[n//10][0].upper()+U[n//10][1:]+', '+U[n%10]+'!'
    P[f'n{n}']=t+(' '+NICK[n] if n in NICK else '')
for n in list(range(1,101))+list(range(105,301,5)):P[f'e{n}']='¡'+(un(n)[0].upper()+un(n)[1:])+(' euro!' if n==1 else ' euros!')
for c in range(5,100,5):P[f'c{c}']=f'¡Con {w(c)}!';P[f'x{c}']=f'¡{w(c).capitalize()} céntimos!'
P.update(empezamos='¡Empezamos!',bote='¡En el bote hay...!',plinea='¡Para la línea...!',pbingo='¡Y para el bingo...!',todo='¡Todo para el bingo!',suerte='¡Suerte a todos!',linea='¡Líneaaa! ¡Han cantado línea!',bingo='¡Bingo! ¡Bingo! ¡Tenemos bingo!',lleva='¡Se lleva...!',cada='¡Para cada uno!',entero='¡Nadie cantó línea, así que se lleva el bote entero!',navidad='¡Feliz Navidad a todos!',falsa='¡Uy! ¡Era falsa! ¡Seguimos jugando!',falso='¡Uy! ¡Era falso! ¡Seguimos jugando!',ahora='¡El bote ahora es de...!',hola='¡Hola, familia! ¡Que empiece el bingo!')
out={};t0=time.time();tot=0
for i,(key,t) in enumerate(P.items()):
    a,sr=k.create(t.replace('...',''),voice=v,speed=sp,lang='es');e=np.abs(a);ix=np.where(e>.012)[0];a=a[max(0,ix[0]-480):ix[-1]+1400];f=np.linspace(0,1,240);a[:240]*=f;a[-600:]*=np.linspace(1,0,600);r=np.sqrt(np.mean(a[np.abs(a)>.02]**2));a=np.tanh(a*(.17/r)*1.05)
    tot+=len(a)/sr;p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-af','highpass=f=70,treble=g=2.5:f=3500,alimiter=limit=0.95','-map_metadata','-1','-c:a','libmp3lame','-b:a','56k','-f','mp3','-'],input=a.astype('f4').tobytes(),capture_output=True);out[key]=base64.b64encode(p.stdout).decode()
    if i==15:print('ritmo',round((time.time()-t0)/tot,2),flush=True)
n=sys.argv[3];json.dump(out,open(f'/tmp/voz-{n}.json','w'));print(n,len(out),'clips',round(tot),'s',round(time.time()-t0),'s',sum(map(len,out.values()))/1e6,'MB',flush=True)
