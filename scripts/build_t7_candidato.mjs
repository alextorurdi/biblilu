#!/usr/bin/env node
// Run after build_t5_visores, build_t5_candidato and build_t6_candidato.
// The T6 baseline remains immutable; only generated preview files are edited.
import fs from 'node:fs/promises';
import path from 'node:path';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const base=path.join(root,'editorial/t5-genesis-1-24/candidato');
const patch=JSON.parse(await fs.readFile(path.join(root,'editorial/t7-genesis-1-24/parche-pa07.json'),'utf8'));
const plan=JSON.parse(await fs.readFile(path.join(root,'editorial/t6-genesis-1-24/plan-revision-notas.json'),'utf8'));
const bibDest=path.join(base,'bibliografia/index.html');
const originalBib=path.join(root,patch.bibliografia.base);
let bib=await fs.readFile(originalBib,'utf8');
const editArticle=(id,fn)=>{
 const re=/<article\b[\s\S]*?<\/article>/g;
 let count=0;
 bib=bib.replace(re,x=>{if(!x.includes('id="'+id+'"'))return x;count++;return fn(x)});
 assert.equal(count,1,id);
};
const doi=patch.bibliografia.doi;
editArticle(doi.id,x=>{
 assert(!x.includes(doi.url));
 return x.replace(/data-search="([^"]+)"/,(_,v)=>'data-search="'+v+' '+doi.url+'"').replace('</p>',' <a class="bib-external" href="'+doi.url+'" rel="noopener noreferrer" target="_blank">'+doi.url+'</a></p>');
});
for(const u of patch.bibliografia.altas_usos)editArticle(u.id,x=>{
 if(x.includes('href="'+u.ruta+'"'))return x;
 return x.replace('</article>','<details class="bib-uses"><summary>Uso añadido en T7 · 1 referencia</summary><ul><li><a href="'+u.ruta+'">'+u.titulo+'</a></li></ul></details></article>');
});
for(const u of patch.bibliografia.bajas_usos)editArticle(u.id,x=>{
 const escaped=v=>v.replace(/[.*+?^${}()|[\]\\]/g,'\\const re=new RegExp('<li><a href="[^"]+#fn-'+u.nota+'">[^<]*</a></li>','g');');
 const re=new RegExp('<li><a href="'+(u.ruta?escaped(u.ruta):'[^"]+#fn-'+u.nota)+'">[^<]*</a></li>','g');
 assert.equal([...x.matchAll(re)].length,1);
 return x.replace(re,'').replace(/(Utilizado en BIBLILU · )(\d+)( referencias)/,(_,a,n,b)=>a+(Number(n)-1)+b);
});
const routes=new Map(plan.notas.map(n=>[path.resolve(root,n.ruta),path.join(base,'borradores',String(n.escena).padStart(2,'0'),'index.html')]));
const relative=(dir,dest,frag)=>path.relative(dir,dest).split(path.sep).map(encodeURIComponent).join('/')+(frag?'#'+frag:'');
const rebase=(html,source,dir)=>html.replace(/(href|src)="([^"]+)"/g,(all,attr,url)=>{
 if(url.startsWith('#')||/^[a-z]+:|^\/\//i.test(url))return all;
 const [withoutFragment,frag]=url.split('#');
 const queryIndex=withoutFragment.indexOf('?');
 const part=queryIndex<0?withoutFragment:withoutFragment.slice(0,queryIndex);
 const query=queryIndex<0?'':withoutFragment.slice(queryIndex);
 let dest=path.resolve(source,decodeURIComponent(part));
 dest=routes.get(dest)??(dest===originalBib?bibDest:dest);
 return attr+'="'+relative(dir,dest,'')+query+(frag?'#'+frag:'')+'"';
});
await fs.mkdir(path.dirname(bibDest),{recursive:true});
await fs.writeFile(bibDest,rebase(bib,path.dirname(originalBib),path.dirname(bibDest)));
for(let scene=1;scene<=15;scene++){
 const file=path.join(base,'borradores',String(scene).padStart(2,'0'),'index.html');
 const dir=path.dirname(file);
 let html=await fs.readFile(file,'utf8');
 for(const n of patch.notas.filter(x=>x.escena===scene)){
  assert.equal(plan.notas.find(x=>x.id===n.id).html_definitivo,n.original);
  const marker=new RegExp('<li id="fn-'+n.id+'" value="'+n.id+'">[\\s\\S]*?<\\/li>','g');
  assert.equal([...html.matchAll(marker)].length,1,n.id);
  const body=rebase(n.definitivo,path.dirname(path.join(root,n.ruta)),dir).replace('<li id="fn-'+n.id+'">','<li id="fn-'+n.id+'" value="'+n.id+'">');
  html=html.replace(marker,()=>body);
 }
 // Repoint remaining T6 bibliography citations to the T7 candidate.
 const old=relative(dir,originalBib,'');
 const next=relative(dir,bibDest,'');
 html=html.replaceAll('href="'+old+'#','href="'+next+'#');
 await fs.writeFile(file,html);
}
const entries=JSON.parse(await fs.readFile(path.join(root,'editorial/t4-genesis-1-24/candidato/entries.json'),'utf8'));
for(const f of patch.fichas??[])assert.equal(entries[f.id].body,f.definitivo,f.id);
await fs.writeFile(path.join(base,'entries.json'),JSON.stringify(entries,null,2)+'\n');
console.log(JSON.stringify({fase:'T7',notas:patch.notas.length,fichas:patch.fichas?.length??0,doi:doi.url,bibliografia:bibDest,publicacion:false}));
