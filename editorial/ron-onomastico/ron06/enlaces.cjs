const fs=require('node:fs'),path=require('node:path')
const root='editorial/ron-onomastico/ron06/candidato/docs/'
const paths=new Set(fs.readdirSync('docs',{recursive:true}).map(p=>p.replaceAll('\\','/')).filter(p=>fs.statSync('docs/'+p).isFile()))
const file=p=>fs.existsSync(root+p)?root+p:'docs/'+p
const html=new Map([...paths].filter(p=>p.endsWith('.html')).map(p=>[p,fs.readFileSync(file(p),'utf8')]))
const ids=new Map([...html].map(([p,s])=>[p,new Set([...s.matchAll(/\bid=["']([^"']+)["']/g)].map(m=>m[1]))]))
const errors=[],missing=new Set();let routes=0,anchors=0
for(const [p,s] of html){
 for(let m of s.replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi,t=>t.split('>')[0]+'>').matchAll(/<(?:a|link|script|img|iframe|source)\b[^>]*?\s(?:href|src)="([^"]+)"/g)){
 let u=new URL(m[1].replaceAll('&amp;','&'),'https://ron.invalid/'+p)
 if(u.origin!=='https://ron.invalid')continue
 let t=decodeURIComponent(u.pathname.slice(1));if(!t||t.endsWith('/'))t+='index.html'
 routes++
 if(!paths.has(t))errors.push([p,m[1],'ruta'])
 else if(!fs.existsSync(file(t)))missing.add(t)
 if(u.hash&&ids.has(t)&&!u.hash.includes('=')){
 anchors++
 if(!ids.get(t).has(decodeURIComponent(u.hash.slice(1))))errors.push([p,m[1],'ancla'])
 }
 }}
console.log({paginas:html.size,routes,anchors,fallos:errors.length,archivosSinDescarga:missing.size})
if(errors.length||missing.size)process.exitCode=1
console.log(errors.slice(0,8))
