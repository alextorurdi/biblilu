const {chromium}=require('playwright'),assert=require('node:assert/strict')
async function run(files){
 const browser=await chromium.launch({channel:'msedge',args:['--disable-gpu']})
 try{
 for(const width of [390,768,1440]){
 const page=await browser.newPage({viewport:{width,height:900},hasTouch:width<1000})
 const errors=[]
 page.on('pageerror',err=>errors.push(err.message))
 await page.route('**/*',r=>{
   const path=new URL(r.request().url()).pathname.slice(1)
   if(!(path in files))return r.abort()
   return r.fulfill({body:files[path],contentType:(path.endsWith('.html')?'text/html':path.endsWith('.css')?'text/css':path.endsWith('.js')?'application/javascript':'application/json')+'; charset=utf-8'})
 })
 const go=async path=>{await page.goto('https://test.invalid/'+path);assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'Ancho '+path+' '+width)}
 await go('apendices/onomastico/index.html')
 assert.equal(await page.locator('.genealogy-index-mark').count(),282)
 for(const [name,id] of [['Fut','fut'],['Fares','fares'],['Zimram','zimram'],['Israel','jacob']]){
   await page.fill('#entry-search',name)
   assert.ok(await page.locator('a[href="'+id+'/index.html"]').isVisible(),name)
 }
 for(const [slug,n] of [['adan',3],['jabal',null],['aholibama-mujer-de-esau',3],['varona',3],['javan',null]]){
   await go('apendices/onomastico/'+slug+'/index.html')
   if(n)assert.equal(await page.locator('.genealogy-person-link').count(),n)
   if(slug==='jabal')assert.equal(await page.getByText('Identificación',{exact:true}).count(),0)
 }
 for(const [scene,verse,n] of [['35','35-10',3],['45-4','46-2',2],['25','25-3',3]]){
   await go('genesis/'+scene+'/index.html')
   let links=page.locator('#gn-'+verse+(scene==='25'?' a[data-entry$="im"]': ' .divine a[data-entry="onomastico/jacob"]'))
   assert.equal(await links.count(),n)
   for(let i=0;i<n;i++){
     const a=links.nth(i),id=await a.getAttribute('data-entry'),m=JSON.parse(files['assets/entries.json'])[id]
     if(scene!=='25')assert.ok(await a.evaluate(el=>getComputedStyle(el).color===getComputedStyle(el.closest('.divine')).color))
     await a.click({timeout:4000})
     await page.locator('#entry-dialog[open]').waitFor({timeout:3500})
     assert.equal(await page.locator('#dialog-content .dialog-text').first().textContent(),m.body)
     assert.equal(await page.locator('#dialog-title .place-secondary').textContent(),m.onomastico_modal.subtitulo)
     assert.equal(await page.locator('#dialog-content .genealogy-person-link').count(),m.onomastico_modal.arbol.length)
     await page.click('#entry-dialog .close')
   }
 }
 console.log(width,'OK',errors.slice(0,3))
 await page.close()
 }
 }finally{await browser.close()}
}
module.exports=run

if(require.main===module){
 const fs=require('node:fs'),path=require('node:path')
 const files={}
 for(const p of ['apendices/onomastico/index.html','assets/style.css','assets/app.js','assets/entries.json','assets/p2-prose.css','assets/p6-lote01/review.css','assets/genealogias/enlaces.json','assets/genealogias/familiares.json',...['adan','varona','jabal','javan','aholibama-mujer-de-esau'].map(x=>'apendices/onomastico/'+x+'/index.html'),...['35','45-4','25'].map(x=>'genesis/'+x+'/index.html')]){
   const f=path.join(__dirname,'candidato','docs',p)
   files[p]=fs.readFileSync(fs.existsSync(f)?f:path.join('docs',p),'utf8')
 }
 run(files).catch(e=>{console.error(e);process.exitCode=1})
}
