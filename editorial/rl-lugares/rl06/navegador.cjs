const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),assert=require('node:assert/strict')
;(async()=>{
 const b=await chromium.launch({headless:true,channel:process.env.RL_CHROME||undefined})
 try{
 const errors=[]
 for(const width of [390,1440]){
 const page=await b.newPage({viewport:{width,height:width===390?844:960},reducedMotion:'reduce'})
 page.setDefaultTimeout(4500)
 await page.route('**/*',async r=>{
 const u=new URL(r.request().url()),p=path.resolve('docs','.'+decodeURIComponent(u.pathname))
 if(u.origin==='http://rl.test'&&p.startsWith(path.resolve('docs')+path.sep)&&fs.existsSync(p))return r.fulfill({path:p})
 return r.abort()
 })
 page.on('pageerror',e=>errors.push(String(e)))
 const go=async p=>page.goto('http://rl.test/'+p,{waitUntil:'load'})
 const shot=async n=>page.screenshot({path:n+width+'.jpg',quality:78})
 const check=async n=>{let w=await page.evaluate(()=>document.documentElement.scrollWidth);if(w>width+1)errors.push([n,w,width])}
 await go('apendices/mapas/index.html')
 await page.evaluate(()=>document.querySelector('#terrain').decode())
 await shot('atlas')
 await page.waitForFunction(()=>document.querySelector('#terrain').naturalWidth>0)
 const counts=await page.evaluate(async()=>{
 const $=s=>document.querySelector(s),db=JSON.parse($('#data').textContent)
 let views=0,labels=0,photos=0,issues=[]
 for(const [i,m] of db.mapas.entries()){
 scene(i)
 for(let j=0;j<m.vistas.length;j++){
 layer(j);await $('#terrain').decode()
 if(document.documentElement.scrollWidth>innerWidth+1)issues.push(m.id)
 views++
 }
 for(const q of m.opciones){$('#choice').value=String(q.n);$('#choice').dispatchEvent(new Event('change'));if($('#chosen').textContent!==q.nombre)issues.push(q.nombre);labels++}
 }
 for(const f of Object.values(db.fotos)){let img=new Image();img.src=f.img;await img.decode();if(img.naturalWidth!==f.copia.pixeles[0])issues.push(f.archivo);photos++}
 return {views,labels,photos,issues}
 })
 console.log(width,JSON.stringify(counts))
 assert.deepEqual(counts,{views:35,labels:174,photos:36,issues:[]})
 await page.click('#prev');await page.waitForFunction(()=>document.querySelector('#index').value==='24')
 await page.click('#plus');assert.notEqual(await page.innerText('#meter'),'100%');await page.click('#reset');assert.equal(await page.innerText('#meter'),'100%')
 await page.click('#find');await page.fill('#query','Hidekel');await page.click('[data-place="lugares/hidekel"]');await check('panel');await shot('tigris')
 await page.click('#primary a');await page.waitForURL('**/lugares/hidekel/index.html');await check('Tigris');await shot('ficha')
 await go('apendices/lugares/index.html')
 for(const [term,k] of [['Hidekel','hidekel'],['Penuel','peniel'],['Iunu','on'],['Ramsés','rameses']]){await page.fill('#entry-search',term);assert(await page.locator('a[href="'+k+'/index.html"]').isVisible(),term)}
 await page.fill('#entry-search','');await check('indice');await shot('indice')
 await go('genesis/10/index.html');await page.click('#fnref-70');await page.waitForSelector('#note-dialog[open]');await check('nota');await shot('nota')
 await page.click('#note-dialog a[data-entry="lugares/rehoboot"]');await page.waitForSelector('#entry-dialog[open]');await check('modal')
 for(const slug of Object.keys(JSON.parse(fs.readFileSync('docs/assets/entries.json','utf8'))).filter(k=>k.startsWith('lugares/'))){
 await go('apendices/'+slug+'/index.html');await check(slug); await page.evaluate(async()=>{for(const img of document.querySelectorAll('.place-photo img')){img.loading='eager';await img.decode()}})
 }
 await page.close()
 }
 console.log('incidencias',JSON.stringify(errors));assert.equal(errors.length,0)
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})