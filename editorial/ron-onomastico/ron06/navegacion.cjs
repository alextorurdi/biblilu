const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path')
const root='editorial/ron-onomastico/ron06/candidato/docs/'
const file=p=>fs.existsSync(root+p)?root+p:'docs/'+p
const mime={html:'text/html',js:'application/javascript',css:'text/css',json:'application/json',svg:'image/svg+xml',webp:'image/webp',jpg:'image/jpeg',png:'image/png'}
const lost=new Set(),errors=[]
const server=http.createServer((req,res)=>{
 let p=decodeURIComponent(req.url.split('?')[0]).slice(1)
 if(p.includes('..')||p.includes('\\'))return res.writeHead(403).end()
 if(!p||p.endsWith('/'))p+='index.html'
 if(p==='favicon.ico')return res.writeHead(204).end()
 const target=file(p)
 if(!fs.existsSync(target)){lost.add(p);return res.writeHead(404).end()}
 res.writeHead(200,{'Content-Type':mime[p.split('.').pop()]||'application/octet-stream'})
 fs.createReadStream(target).pipe(res)
})
server.listen(0,'127.0.0.1',async()=>{
 const base='http://127.0.0.1:'+server.address().port+'/'
 let b
 try{
 b=await chromium.launch({channel:'msedge',args:['--disable-gpu']})
 const scenes=fs.readdirSync('docs/genesis').filter(k=>fs.existsSync('docs/genesis/'+k+'/index.html')&&fs.readFileSync(file('genesis/'+k+'/index.html'),'utf8').includes('id="gn-'))
 for(const width of [390,768,1440]){
   const page=await b.newPage({viewport:{width,height:900},hasTouch:width<1000})
   page.setDefaultTimeout(7500)
   page.on('pageerror',e=>errors.push([page.url(),e.message]))
   const go=async p=>{await page.goto(base+p);if(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1))errors.push([p,width,'overflow'])}
   const cats=new Set(),seen=new Set();let visits=0
   for(const slug of scenes){
    await go('genesis/'+slug+'/index.html')
    const result=await page.evaluate(async({full,visited})=>{
      const mods=await (await fetch('../../assets/entries.json')).json(),ids=new Set(visited),tested=[],issues=[]
      const dlg=document.getElementById('entry-dialog')
      for(const a of document.querySelectorAll('.verse-inline a[data-entry]')){
        const id=a.dataset.entry
        if(ids.has(id)||(!full&&!['onomastico/isaac','onomastico/jacob','onomastico/letusim','onomastico/zohar-heteo'].includes(id)&&[...ids].some(x=>x.split('/')[0]===id.split('/')[0])))continue
        ids.add(id)
        a.click()
        for(let i=0;i<60&&!dlg.open;i++)await new Promise(r=>setTimeout(r,10))
        if(!dlg.open){issues.push([id,'no abre']);break}
        const m=mods[id],text=dlg.querySelector('.dialog-text')?.textContent
        if(!m||!dlg.querySelector('#dialog-title')||!dlg.querySelector('.button'))issues.push([id,'estructura'])
        if(m?.onomastico_modal&&(text!==m.body||dlg.querySelector('#dialog-title .place-secondary')?.textContent!==m.onomastico_modal.subtitulo||dlg.querySelectorAll('.genealogy-person-link').length!==m.onomastico_modal.arbol.length))issues.push([id,'modal'])
        if(dlg.scrollWidth>dlg.clientWidth+2)issues.push([id,'ancho'])
        tested.push(id)
        dlg.close()
      }
      return {tested,issues}
    },{full:width===390,visited:[...seen]})
    for(const id of result.tested){seen.add(id);cats.add(id.split('/')[0])}
    errors.push(...result.issues)
    visits++
   }
   for(const cat of cats)await go('apendices/'+cat+'/index.html')
   for(const id of ['javan','jabal','varona','aholibama-mujer-de-esau','abraham','jacob','asurim','efron','jobab-rey-de-edom']){
    await go('apendices/onomastico/'+id+'/index.html')
    if(!await page.locator('.entry-body[data-ron]').count())errors.push([id,'sin cuerpo'])
   }
   for(const [slug,rotulo,dest] of [['juda','Zera','zara'],['simeon','Zera','zohar'],['reuel','Zera','zera'],['zera','Zera','zera-padre-de-jobab'],['zohar-heteo','Zohar','zohar'],['efron','Zohar','zohar-heteo'],['ismael','Hadad','hadar'],['bedad','Hadad','hadad-rey-de-edom'],['mezaab','Hadar','hadar-rey-de-edom']]){
     await go('apendices/onomastico/'+slug+'/index.html')
     const targets=await page.locator('.entry-body h2 + p a').evaluateAll((as,n)=>as.filter(a=>a.textContent===n).map(a=>a.pathname),rotulo)
     if(!targets.includes('/apendices/onomastico/'+dest+'/index.html')||targets.some(t=>t.endsWith('/'+slug+'/index.html')))errors.push([slug,rotulo,targets])
   }
   await go('bibliografia/index.html')
   console.log(JSON.stringify({width,onomastico:[...seen].filter(x=>x.startsWith("onomastico/")).length,visits,categorias:[...cats],modales:seen.size,errores:errors.length,muestra:errors.slice(0,5),faltan:[...lost].slice(0,6)}))
   await page.close()
 }
 if(errors.length||lost.size)process.exitCode=1
 }catch(e){console.error(e);process.exitCode=1}finally{if(b)await b.close();server.close();fs.writeFileSync('informe-web.json',JSON.stringify({errors,lost:[...lost]}))}
})
