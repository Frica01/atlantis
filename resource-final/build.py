from pathlib import Path
import re,json,base64,hashlib,sys,struct,wave,io,shutil
R=Path(__file__).resolve().parent; P=R/'project'; E=R/'evidence'; P.mkdir(exist_ok=True);E.mkdir(exist_ok=True)
raw=Path(sys.argv[1]).read_bytes(); H=lambda b:hashlib.sha256(b).hexdigest(); assert H(raw)=='1964ad2db739670df82ec219ba3db3d966bef2a1f4bfc44b2f4ba846366ab043'
s=raw.decode(); ms=list(re.finditer(r'<script\b([^>]*)>(.*?)</script\s*>',s,re.S));assert len(ms)==8
scripts=[m[2] for m in ms]; manifest=[]; src=[]
def put(p,b):
 b=b.encode() if isinstance(b,str) else b; f=P/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b);return b
def data(p,b64,origin):
 b=base64.b64decode(b64,validate=True);assert base64.b64encode(b).decode()==b64;put(p,b);src.append({'path':p,'original':origin,'bytes':len(b),'sha256':H(b),'base64_bytes':len(b64)});return {'$asset':p}
def js(p,t):put(p,t);return f'<script src="{p}"></script>'
def rep(t,a,b):assert t.count(a)==1,(a[:100],t.count(a));return t.replace(a,b,1)
put('engine/babylon.js',scripts[0]);put('engine/babylon.loaders.js',scripts[1]);put('characters/rogue-bridge.js',scripts[2]);
rogues={m[1]:m[2] for m in re.finditer(r'const (\w+)="([^"]+)"',scripts[3])};assert set(rogues)=={'ROGUE_DATA','ROGUE_ATLAS','ROGUE_ATLAS_ORIGINAL'}
for k,p in [('ROGUE_DATA','characters/Rogue.glb'),('ROGUE_ATLAS','textures/rogue-pale.png'),('ROGUE_ATLAS_ORIGINAL','textures/rogue-original.png')]:data(p,rogues[k],k)
world=scripts[4];start=world.index('const D=')+8;D,n=json.JSONDecoder().raw_decode(world[start:]);end=start+n;assert world[end]==';';world=world[:start-8]+world[end+1:];start=world.index('const WD=')+9;WD,n=json.JSONDecoder().raw_decode(world[start:]);end=start+n;assert world[end]==';';world=world[:start-9]+'const WD=walkData;'+world[end+1:]
D0=json.loads(json.dumps(D));WD0=json.loads(json.dumps(WD));
for i,t in enumerate(D['textures']):
 p=f'textures/world-{i:02}.png';t['png']=data(p,t['png'],f'D.textures[{i}].png');assert H((P/p).read_bytes())==t['sha256']
for i,b in enumerate(D['batches']):
 for k in ['vertex','index','wind','animal']:
  if k in b and isinstance(b[k],str) and b[k]:b[k]=data(f'world/batch-{i:02}-{k}.bin',b[k],f'D.batches[{i}].{k}')
for k in ['vertex','index','wind','animal']:
 if k in D['fauna'] and D['fauna'][k]:D['fauna'][k]=data(f'world/fauna-{k}.bin',D['fauna'][k],f'D.fauna.{k}')
D['shore']['png']=data('textures/shore.png',D['shore']['png'],'D.shore.png');assert H((P/'textures/shore.png').read_bytes())==D['shore']['sha256']
for k in ['rockB','fallsB']:D[k]=data('world/'+k+'.bin',D[k],'D.'+k)
for k in ['vertex','index']:WD[k]=data('world/walk-'+k+'.bin',WD[k],'WD.'+k)
put('world/world.json',json.dumps({'world':D,'walk':WD},ensure_ascii=False,separators=(',',':')))
# Verify every decoded binary plus all metadata by exact structural round-trip.
def restore(v):
 if isinstance(v,dict) and set(v)=={'$asset'}:return base64.b64encode((P/v['$asset']).read_bytes()).decode()
 if isinstance(v,dict):return {k:restore(x) for k,x in v.items()}
 if isinstance(v,list):return [restore(x) for x in v]
 return v
assert restore(D)==D0 and restore(WD)==WD0
# Same decode copies as baseline, with exact binary bytes replacing Base64 text.
world=rep(world,"const status=document.getElementById('status');const tracked=","const status=document.getElementById('status');const {world:D,walk:walkData}=await AtlantisAssets.world();const tracked=")
world=rep(world,'function decode(x,T){let s=atob(x),a=new Uint8Array(s.length);','function decode(x,T){if(x instanceof ArrayBuffer)return new T(x.slice(0));let s=atob(x),a=new Uint8Array(s.length);')
world=rep(world,'rogue=await createAtlantisRogue(BABYLON,ROGUE_DATA,ground);','rogue=await createAtlantisRogue(BABYLON,await AtlantisAssets.rogueBase64(),ground);')
world=rep(world,'for(const raw of [ROGUE_ATLAS_ORIGINAL,ROGUE_ATLAS]){','for(const raw of await AtlantisAssets.rogueAtlases()){')
put('world/render.js',world)
audio=json.loads(scripts[5]); audio_info={}
for k,v in audio.items():
 p=f'audio/{k}.wav';data(p,v,'sanctuaryPCM.'+k);b=(P/p).read_bytes()
 with wave.open(io.BytesIO(b)) as w:audio_info[k]={'channels':w.getnchannels(),'rate':w.getframerate(),'sample_width':w.getsampwidth(),'frames':w.getnframes(),'seconds':w.getnframes()/w.getframerate(),'sha256':H(b)}
a=scripts[6];a=rep(a,"const payload=JSON.parse(document.getElementById('sanctuaryPCM').textContent);","// PCM resources are requested only inside makeGraph, on explicit playback or offline render.")
a=rep(a,"ctx.decodeAudioData(bytes(payload[n]))","ctx.decodeAudioData(await AtlantisAssets.audio(n))")
# Keep original audio mix, playback, graph, lifecycle and controls; only source input changed.
put('audio/soundscape.js',a);put('licenses/licenses.json',scripts[7]);
loader='''/* Local binary transport. No CDN, external resources, or startup audio reads. */
(()=>{'use strict';
 const root=new URL('.',document.baseURI), allowed=/^(?:world|textures|characters|audio)\\/[a-zA-Z0-9_.-]+$/;
 async function response(p){if(!allowed.test(p))throw Error('Invalid asset path: '+p);let r=await fetch(new URL(p,root),{credentials:'same-origin'});if(!r.ok)throw Error('Resource '+p+' HTTP '+r.status);return r;}
 async function binary(p){return (await response(p)).arrayBuffer();}
 async function world(){const d=await (await response('world/world.json')).json();const pending=[];function visit(obj){if(!obj||typeof obj!=='object')return;for(const [k,v] of Object.entries(obj)){if(v&&typeof v==='object'&&Object.keys(v).length===1&&typeof v.$asset==='string'){const p=v.$asset;pending.push(async()=>{obj[k]=await binary(p)});}else visit(v);}}visit(d);let next=0;await Promise.all(Array.from({length:Math.min(4,pending.length)},async()=>{while(next<pending.length){const task=pending[next++];await task();}}));return d;}
 async function rogueBase64(){const u=new Uint8Array(await binary('characters/Rogue.glb'));let parts=[];for(let i=0;i<u.length;i+=8192)parts.push(String.fromCharCode(...u.subarray(i,i+8192)));return btoa(parts.join(''));}
 const audioNames=new Set(['ocean','waterfall','forest','birds']);
 window.AtlantisAssets=Object.freeze({world,rogueBase64,rogueAtlases:()=>Promise.all([binary('textures/rogue-original.png'),binary('textures/rogue-pale.png')]),audio:n=>{if(!audioNames.has(n))throw Error('Unknown audio track');return binary('audio/'+n+'.wav')}});
})();
''';put('world/assets.js',loader)
replacements=['<script src="engine/babylon.js"></script>','<script src="engine/babylon.loaders.js"></script>','<script src="characters/rogue-bridge.js"></script>','<script src="world/assets.js"></script>','<script src="world/render.js"></script>','','<script src="audio/soundscape.js"></script>','<!-- License text: licenses/licenses.json -->']
html=s
for m,r in reversed(list(zip(ms,replacements))):html=html[:m.start()]+r+html[m.end():]
put('index.html',html)
# Keep licensing and data provenance exact, no resource substitutions.
assert (P/'engine/babylon.js').read_bytes()==scripts[0].encode() and (P/'engine/babylon.loaders.js').read_bytes()==scripts[1].encode() and (P/'characters/rogue-bridge.js').read_bytes()==scripts[2].encode()
for item in src:assert H((P/item['path']).read_bytes())==item['sha256']
for f in sorted(P.rglob('*')):
 if f.is_file() and f.name not in ['manifest.json','README.md','start.py','启动海岛.cmd','start.sh']:manifest.append({'path':f.relative_to(P).as_posix(),'bytes':f.stat().st_size,'sha256':H(f.read_bytes())})
put('manifest.json',json.dumps({'baseline_sha256':H(raw),'files':manifest,'binary_sources':src,'wav':audio_info,'roundtrip':'exact Base64 strings plus structural world/walk JSON equality','modified_runtime':['world/assets.js','world/render.js','audio/soundscape.js','index.html'],'original_engine_and_bridge':'byte-identical'},ensure_ascii=False,indent=2))
by={}
for x in manifest:
 k=x['path'].split('/')[0] if '/' in x['path'] else x['path'];by[k]=by.get(k,0)+x['bytes']
report={'baseline_bytes':len(raw),'baseline_sha256':H(raw),'index_bytes':(P/'index.html').stat().st_size,'runtime_bytes':sum(x['bytes'] for x in manifest),'audio_wav_bytes':sum(x['bytes'] for x in src if x['path'].startswith('audio/')),'initial_visual_bytes_upper_bound':sum(x['bytes'] for x in manifest if not x['path'].endswith('.wav')),'by_directory':by,'binary_assets':len(src),'runtime_files':len(manifest),'binary_roundtrip':'PASS','metadata_roundtrip':'PASS','engine_bridge_exact':'PASS','wav':audio_info,'historical_gates':'unchanged; not a new visual or RAF acceptance'};(E/'split-report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
