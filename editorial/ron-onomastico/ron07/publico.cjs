const {chromium}=require('playwright'),assert=require('node:assert/strict')
;(async()=>{
 const b=await chromium.launch()
 try{
 for(const width of [390,768,1440]){
 const page=await b.newPage({viewport:{width,height:900}})
 const base='https://alextorurdi.github.io/biblilu/'
 page.setDefaultTimeout(15000)
 await page.goto(base+'apendices/onomastico/index.html')
 assert.equal(await page.locator('.genealogy-index-mark').count(),282)
 await page.fill('#entry-search','Fut')
 await page.locator('a[href="fut/index.html"]').click()
 await page.locator('.entry-body[data-ron]').waitFor()
 await page.goto(base+'genesis/35/index.html#gn-35-10')
 const a=page.locator('#gn-35-10 .divine a[data-entry="onomastico/jacob"]')
 assert.equal(await a.count(),3)
 await a.first().click()
 await page.locator('#entry-dialog[open] #dialog-title .place-secondary').waitFor()
 const intro=await page.locator('#dialog-content .dialog-text').first().textContent()
 await page.locator('#dialog-content .button').first().click()
 await page.locator('.entry-body[data-ron]').waitFor()
 assert.equal(await page.locator('.entry-body p').first().textContent(),intro)
 await page.locator('.genealogy-person-link').first().click()
 await page.frameLocator('iframe.genealogy-frame').locator('svg .selected').first().waitFor()
 console.log('OK',width,'índice, buscador, escena, modal, ficha, árbol')
 await page.close()
 }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
