import asyncio,json
from playwright.async_api import async_playwright
T=open('node_modules/three/build/three.min.js').read();CL='window.__t=1;window.__q=[];window.__now=0;window.requestAnimationFrame=f=>{__q.push(f);return 1};window.__step=(n,ms)=>{for(let i=0;i<n;i++){__now+=ms;const q=__q;__q=[];q.forEach(f=>f(__now))}};performance.now=()=>__now;'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=await b.new_page(viewport={'width':320,'height':200});pg.on('pageerror',lambda e:print('ERR',e))
    await pg.route('**/three.min.js',lambda r:r.fulfill(body=T,content_type='text/javascript'));await pg.route('**/fonts.*/**',lambda r:r.abort());await pg.add_init_script(CL+';window.__want=1')
    await pg.goto('file:///home/claude/bingo/index.html');e=await pg.evaluate("JSON.stringify(__exp)");open('/tmp/room.json','w').write(e);d=json.loads(e)
    print(len(d['ms']),'mallas',len(d['mats']),'materiales',sum((len(m['i']) if m['i'] else len(m['p'])//3)//3 for m in d['ms']),'tris');print(d['mats'])
    await b.close()
asyncio.run(main())
