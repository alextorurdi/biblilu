#!/usr/bin/env python3
"""RO-04e: read-only audit of local files and source-image similarity."""
import io,json,hashlib,urllib.request,urllib.parse,re
from pathlib import Path
from PIL import Image,ImageOps,ImageChops,ImageStat,ImageDraw
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/'docs'
OUT=ROOT/'build/ro04e-control'
OUT.mkdir(parents=True,exist_ok=True)
def get(url):
    req=urllib.request.Request(url,headers={'User-Agent':'BIBLILU editorial verification (https://github.com/alextorurdi/biblilu)'})
    with urllib.request.urlopen(req,timeout=25) as r:return r.read()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def img(raw):return ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert('RGB')
def score(a,b):
    # Similarity indicator only: a mismatch is not proof of wrong identification.
    x=a.resize((64,64),Image.Resampling.LANCZOS)
    y=b.resize((64,64),Image.Resampling.LANCZOS)
    mae=sum(ImageStat.Stat(ImageChops.difference(x,y)).mean)/3
    ratio=abs(a.width/a.height-b.width/b.height)/(a.width/a.height)
    return round(mae,3),round(ratio,4)
def preview(a,b,label):
    canvas=Image.new('RGB',(1000,540),'white')
    d=ImageDraw.Draw(canvas);d.text((12,8),label,fill='black')
    for j,(im,title) in enumerate([(a,'Local'),(b,'Fuente')]):
        d.text((j*500+10,30),title,fill='black')
        if im is not None:
            v=im.copy();v.thumbnail((480,480))
            canvas.paste(v,(j*500+(500-v.width)//2,50))
    return canvas
def commons(url):
    title=urllib.parse.unquote(url.split('/wiki/File:',1)[1]).replace('_',' ')
    q=urllib.parse.urlencode({'action':'query','titles':'File:'+title,'prop':'imageinfo','iiprop':'url|extmetadata','format':'json'})
    page=next(iter(json.loads(get('https://commons.wikimedia.org/w/api.php?'+q))['query']['pages'].values()))
    info=page['imageinfo'][0]
    m=info.get('extmetadata',{})
    def val(k):return BeautifulSoup(m.get(k,{}).get('value',''),'html.parser').get_text(' ',strip=True)
    return [info['url']],{k:val(k) for k in ['Artist','Credit','LicenseShortName','UsageTerms','Categories','Copyrighted']}
def candidates(url):
    if '/wiki/File:' in url:return commons(url)
    m=re.search(r'metmuseum\.org/art/collection/search/(\d+)',url)
    if m:
        data=json.loads(get('https://collectionapi.metmuseum.org/public/collection/v1/objects/'+m.group(1)))
        return list(dict.fromkeys(x for x in [data.get('primaryImage'),*data.get('additionalImages',[])] if x))[:8],{k:data.get(k) for k in ['title','accessionNumber','isPublicDomain','creditLine','objectDate']}
    if '10.3390/rel14121472' in url:
        # exact figure number from the cited article, not arbitrary photographs.
        return ['https://www.mdpi.com/2077-1444/14/12/1472/htm','https://pub.mdpi-res.com/religions/religions-14-01472/article_deploy/html/images/religions-14-01472-g039.png','https://pub.mdpi-res.com/religions/religions-14-01472/article_deploy/html/images/religions-14-01472-g039.jpg'],{'figure':39,'doi':'10.3390/rel14121472','license_declared_in_caption':'CC BY 4.0; verify article and exact figure'}
    raise ValueError('unsupported source '+url)
manifest={}
for name in ['ro04b5-manifiesto.json','ro04c-manifiesto.json']:
    for r in json.loads((ROOT/'editorial/ro-objetos'/name).read_text()):
        path=r.get('path') or 'docs/assets/ro04-objetos/'+r['ficha']+'.webp'
        manifest[(ROOT/path).resolve()]=r['sha256']
rows=[];seen=set()
for p in sorted((DOCS/'apendices/objetos').glob('*/index.html')):
    soup=BeautifulSoup(p.read_text(),'html.parser')
    for n,f in enumerate(soup.select('figure'),1):
        im=f.select_one('img');cap=f.select_one('figcaption')
        assert im and cap and im.get('alt','').strip(),p
        path=(p.parent/im['src']).resolve()
        assert path.is_file() and (p.parent/im.parent['href']).resolve().is_file(),p
        r={'ficha':p.parent.name,'figure':n,'local':str(path.relative_to(ROOT)),'sha256':sha(path),'alt':im['alt'],'caption':cap.get_text(' ',strip=True),'links':[{'label':a.get_text(' ',strip=True),'href':a['href']} for a in cap.select('a[href]')]}
        if path in manifest:
            r['manifest_verified']=r['sha256']==manifest[path]
            assert r['manifest_verified'],path
            seen.add(path)
        if 'p5-aprobadas/objetos/' in r['local']:
            a=img(path.read_bytes());r['dimensions']=a.size
            source=next((x['href'] for x in r['links'] if x['label']=='Fuente'),None)
            r['source']=source;best=None;bestim=None;fail=[]
            try:
                urls,metadata=candidates(source)
                r['metadata']=metadata
                # For the arrow, the museum catalogue is a fallback, not proof of identical photograph.
                for url in urls:
                    try:
                        b=img(get(url));mae,ratio=score(a,b)
                        k=mae+ratio*80
                        if best is None or k<best[0]:best=(k,mae,ratio,url,b.size);bestim=b
                    except Exception as e:fail.append(str(e)[:250])
                if best:
                    r.update({'source_image':best[3],'source_dimensions':best[4],'mean_absolute_rgb_difference':best[1],'aspect_ratio_difference':best[2],'comparison':'strong_similarity' if best[1]<=12 and best[2]<=.03 else 'manual_review'})
                else:r['comparison']='source_image_unavailable'
            except Exception as e:
                fail.append(str(e)[:250]);r['comparison']='source_unavailable'
            r['source_errors']=fail
            preview(a,bestim,p.parent.name+' / '+str(n)+' / '+r['comparison']).save(OUT/(p.parent.name+'-'+str(n)+'.jpg'),quality=92)
        else:r['comparison']='manifest_verified' if path in manifest else 'original_project_resource'
        rows.append(r);print('RO-04e',json.dumps(r,ensure_ascii=False),flush=True)
assert len(rows)==38 and len({r['ficha'] for r in rows})==36
assert len(seen)==10 and seen==set(manifest),(len(seen),len(manifest))
from collections import Counter
counts=dict(Counter(r['comparison'] for r in rows))
assert sum(1 for r in rows if 'p5-aprobadas/objetos/' in r['local'])==26
(OUT/'audit.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
(OUT/'summary.json').write_text(json.dumps({'fichas':36,'imagenes':38,'manifest_verified':len(seen),'comparisons':counts,'manual_inspection_required':True},ensure_ascii=False,indent=2))
print('RO-04e SUMMARY',json.dumps(counts),flush=True)
