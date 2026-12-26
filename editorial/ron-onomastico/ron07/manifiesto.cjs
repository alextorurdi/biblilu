const fs=require('node:fs'),crypto=require('node:crypto'),path=require('node:path')
const base='editorial/ron-onomastico/ron06/candidato/'
const rows=[]
for(const f of fs.readdirSync(base,{recursive:true}).sort()){
 const p=f.replaceAll('\\','/'),dest=path.join(base,p)
 if(!fs.statSync(dest).isFile())continue
 const bin=fs.readFileSync(dest)
 rows.push([p,bin.length,crypto.createHash('sha256').update(bin).digest('hex')])
}
if(rows.length!==340)throw Error('Cobertura')
const data={archivos:rows.length,bytes:rows.reduce((n,x)=>n+x[1],0),sha256:crypto.createHash('sha256').update(JSON.stringify(rows)).digest('hex'),filas:rows}
console.log(JSON.stringify(data))
