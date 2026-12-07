#!/usr/bin/env python3
"""Build an immutable Pages candidate from the exact RESOURCE FINAL project. stdlib only."""
from pathlib import Path
import sys,hashlib,json,re,shutil,html,base64
R=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
BASE='d9717c3bc30ff1a8b89217832c2390b2e1212dc9ad3fe2517a190bb67fdc0268'
def require(ok,msg):
 if not ok:raise ValueError(msg)
def once(s,a,b):
 require(s.count(a)==1,'source anchor mismatch '+a[:100]);return s.replace(a,b,1)
def txt(p):return p.read_text(encoding='utf-8')
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b.encode('utf-8') if isinstance(b,str) else b)
def patch_render(s):
 old="function resize(){let r=C.getBoundingClientRect(),d=Math.min(1.5,devicePixelRatio||1);C.width=Math.min(1600,Math.round(r.width*d));C.height=Math.min(1100,Math.round(r.height*d));dirty=true}const ro=new ResizeObserver(resize);ro.observe(C);resize();"
 new="""const mobile=window.AtlantisMobile,mc=window.AtlantisMobileCore;function resize(){const r=C.getBoundingClientRect(),v=mc.size(r.width,r.height,devicePixelRatio||1,mobile.quality.budget);if(!v)return;if(C.width!==v[0]||C.height!==v[1]){C.width=v[0];C.height=v[1];dirty=true;}mobile.report(...v)}mobile.resize=resize;const ro=new ResizeObserver(resize);ro.observe(C);resize();"""
 s=once(s,old,new)
 s=once(s,"let f=Number(walkKeys.has('w'))-Number(walkKeys.has('s')),r=Number(walkKeys.has('d'))-Number(walkKeys.has('a'));if(f||r){if(!walkStep(-Math.sin(yaw)*f+Math.cos(yaw)*r,-Math.cos(yaw)*f-Math.sin(yaw)*r,dt))", "let f=Number(walkKeys.has('w'))-Number(walkKeys.has('s')),r=Number(walkKeys.has('d'))-Number(walkKeys.has('a'));if(mobile.menu()){walkKeys.clear();f=r=0;}const joystick=!mobile.menu()&&!f&&!r;if(joystick){f=mobile.input.y;r=mobile.input.x;}if(f||r){if(!walkStep(-Math.sin(yaw)*f+Math.cos(yaw)*r,-Math.cos(yaw)*f-Math.sin(yaw)*r,dt*(joystick?Math.min(1,Math.hypot(f,r)):1)))")
 s=once(s,"let pointer=null;C.onpointerdown=e=>{setTour(false);C.setPointerCapture(e.pointerId);pointer=[e.clientX,e.clientY]};C.onpointermove=e=>{if(!pointer)return;", "let pointer=null;C.onpointerdown=e=>{if(mobile.menu()||pointer||e.button!==0)return;const r=C.getBoundingClientRect();if(e.pointerType==='touch'&&walkOn&&e.clientX<r.left+r.width*.5)return;setTour(false);C.setPointerCapture(e.pointerId);pointer=[e.clientX,e.clientY,e.pointerId]};C.onpointermove=e=>{if(!pointer||pointer[2]!==e.pointerId||mobile.menu())return;")
 s=once(s,"pointer=[e.clientX,e.clientY];dirty=true};C.onpointerup=C.onpointercancel=()=>pointer=null;", "pointer=[e.clientX,e.clientY,e.pointerId];dirty=true};C.onpointerup=C.onpointercancel=C.onlostpointercapture=e=>{if(pointer?.[2]===e.pointerId)pointer=null};addEventListener('blur',()=>{pointer=null;walkKeys.clear()});document.addEventListener('visibilitychange',()=>{pointer=null;walkKeys.clear();wlast=null});")
 s=once(s,"if(dirty){draw();if(dayAuto)dayNext=performance.now()+150;}raf=requestAnimationFrame(loop)","const activeDraw=dirty;if(activeDraw){draw();if(dayAuto)dayNext=performance.now()+150;}if(mobile.quality.sample(now,activeDraw&&!document.hidden&&!mobile.menu()))resize();raf=requestAnimationFrame(loop)")
 s=once(s,"document.body.dataset.ready='true';loadRogue();", "document.body.dataset.ready='true';mobile.worldReady();loadRogue();")
 s=once(s,"document.getElementById('rogueToggle').disabled=false;if(walkOn)updateRogue(false);dirty=true;", "document.getElementById('rogueToggle').disabled=false;if(walkOn)updateRogue(false);dirty=true;window.AtlantisMobile.ready();")
 s=once(s,"document.getElementById('rogueToggle').textContent='Rogue 载入失败 · 代理';", "document.getElementById('rogueToggle').textContent='Rogue 载入失败 · 代理';window.AtlantisMobile.ready(true);")
 s=once(s,"ro.disconnect();gl.bindVertexArray(null);", "ro.disconnect();mobile.resize=null;mobile.reset();gl.bindVertexArray(null);")
 # LIFE I: preserve shader/asset bytes; advance ambient effects at a bounded 15 Hz.
 s=once(s,"if(now<dayNext)return;if(dayLast!==null)setDay(dayHour+24*(now-dayLast)/(daySeconds*1000));dayLast=now;","if(now<dayNext)return;if(dayLast!==null)setDay(dayHour+24*(now-dayLast)/(daySeconds*1000));dayLast=now;dayNext=now+150;")
 s=once(s,"let raf;function loop(now){if(dead)return;walkTick(now);dayTick(now);","let raf,natureNext=0,natureTicks=0;function loop(now){if(dead)return;if(document.hidden){lastTick=fallsTick=lifeTick=wlast=dayLast=null;natureNext=0;raf=requestAnimationFrame(loop);return;}walkTick(now);dayTick(now);")
 s=once(s,"if(playing&&mode===1){if(lastTick!==null)tm=refined?tm+Math.min(1.,(now-lastTick)/1000):(tm+Math.min(.10,(now-lastTick)/1000))%12;dirty=true;}lastTick=now;if(fallsPlaying&&fallsDetail){if(fallsTick!==null)fallsTime+=Math.min(1.,(now-fallsTick)/1000);dirty=true;}fallsTick=now;if(lifePlaying&&life){if(lifeTick!==null)setLifeTime(lifeTime+Math.min(1.,(now-lifeTick)/1000));}lifeTick=now;","if(now>=natureNext){natureNext=now+1000/15;let animated=false;if(playing&&mode===1){if(lastTick!==null)tm=refined?tm+Math.min(.15,(now-lastTick)/1000):(tm+Math.min(.15,(now-lastTick)/1000))%12;dirty=true;animated=true;}lastTick=now;if(fallsPlaying&&fallsDetail){if(fallsTick!==null)fallsTime+=Math.min(.15,(now-fallsTick)/1000);dirty=true;animated=true;}fallsTick=now;if(lifePlaying&&life){if(lifeTick!==null)setLifeTime(lifeTime+Math.min(.15,(now-lifeTick)/1000));animated=true;}lifeTick=now;if(animated)natureTicks++;}")
 s=once(s,"if(activeDraw){draw();if(dayAuto)dayNext=performance.now()+150;}","if(activeDraw)draw();")
 s=once(s,"setFalls(true);setLife(true);ensureScene(C.width,C.height);","setFalls(true);setLife(true);setPlaying(true);setFallsPlaying(true);setLifePlaying(true);ensureScene(C.width,C.height);")
 s=once(s,"dayHour,dayAuto,dayOverride,daySeconds,life,lifeTime,lifePlaying,","dayHour,dayAuto,dayOverride,daySeconds,natureTicks,life,lifeTime,lifePlaying,")
 # CLARITY I: expose actual renderer and render-target dimensions, no telemetry.
 s=once(s,"window.qa={rogue:","window.qa={display:()=>({canvas:[C.width,C.height],drawingBuffer:[gl.drawingBufferWidth,gl.drawingBufferHeight],sceneTarget:[sceneW,sceneH],samples:gl.getParameter(gl.SAMPLES),antialias:gl.getContextAttributes().antialias,renderer:ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),mode:mobile.quality.mode}),rogue:")
 # CLARITY II: desktop-only texture filtering; optional multisampled refraction experiment.
 s=once(s,"const sceneColor=track(", "const worldTextureCount=tex.length,afExt=gl.getExtension('EXT_texture_filter_anisotropic'),afMax=afExt?gl.getParameter(afExt.MAX_TEXTURE_MAX_ANISOTROPY_EXT):1;let afApplied=1,clarityOverride=null,msCapture=null,msFailed=false,msResolves=0,msReleased=0;const sceneColor=track(")
 s=once(s,"let sceneW=0,sceneH=0,sceneKey='';function ensureScene", """let sceneW=0,sceneH=0,sceneKey='';
function releaseCapture(){if(!msCapture)return;gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.bindRenderbuffer(gl.RENDERBUFFER,null);const old=msCapture;gl.deleteFramebuffer(old.fbo);gl.deleteRenderbuffer(old.color);gl.deleteRenderbuffer(old.depth);if(gl.isFramebuffer(old.fbo)||gl.isRenderbuffer(old.color)||gl.isRenderbuffer(old.depth))throw Error('capture resource leak');msReleased+=3;msCapture=null;sceneKey='';}
function clarityMode(){return mobile.quality.mode==='desktop'?(clarityOverride||'B'):'A';}
function updateFiltering(){const target=afExt&&clarityMode()!=='A'?Math.min(8,afMax):1;if(target===afApplied)return;gl.activeTexture(gl.TEXTURE0);for(const t of tex.slice(0,worldTextureCount)){gl.bindTexture(gl.TEXTURE_2D,t.id);gl.texParameterf(gl.TEXTURE_2D,afExt.TEXTURE_MAX_ANISOTROPY_EXT,target);}afApplied=target;sceneKey='';}
function captureTarget(W,H){if(clarityMode()!=='C'||msFailed||W*H>2073600){releaseCapture();return sceneFbo;}if(msCapture&&msCapture.w===W&&msCapture.h===H)return msCapture.fbo;releaseCapture();const colorSamples=Array.from(gl.getInternalformatParameter(gl.RENDERBUFFER,gl.RGBA8,gl.SAMPLES)),depthSamples=Array.from(gl.getInternalformatParameter(gl.RENDERBUFFER,gl.DEPTH_COMPONENT24,gl.SAMPLES));const samples=colorSamples.filter(n=>n>1&&n<=4&&depthSamples.includes(n)).sort((a,b)=>b-a)[0];if(!samples){msFailed=true;return sceneFbo;}const fbo=gl.createFramebuffer(),color=gl.createRenderbuffer(),depth=gl.createRenderbuffer();msCapture={fbo,color,depth,w:W,h:H,samples};gl.bindFramebuffer(gl.FRAMEBUFFER,fbo);for(const [rb,fmt,attachment] of [[color,gl.RGBA8,gl.COLOR_ATTACHMENT0],[depth,gl.DEPTH_COMPONENT24,gl.DEPTH_ATTACHMENT]]){gl.bindRenderbuffer(gl.RENDERBUFFER,rb);gl.renderbufferStorageMultisample(gl.RENDERBUFFER,samples,fmt,W,H);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,attachment,gl.RENDERBUFFER,rb);}gl.drawBuffers([gl.COLOR_ATTACHMENT0]);const complete=gl.checkFramebufferStatus(gl.FRAMEBUFFER)===gl.FRAMEBUFFER_COMPLETE,err=gl.getError();gl.bindRenderbuffer(gl.RENDERBUFFER,null);gl.bindFramebuffer(gl.FRAMEBUFFER,null);if(!complete||err){msFailed=true;releaseCapture();return sceneFbo;}sceneKey='';return fbo;}
function resolveCapture(W,H){gl.bindFramebuffer(gl.READ_FRAMEBUFFER,msCapture.fbo);gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,sceneFbo);gl.blitFramebuffer(0,0,W,H,0,0,W,H,gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT,gl.NEAREST);const error=gl.getError();gl.bindFramebuffer(gl.FRAMEBUFFER,null);if(error){msFailed=true;releaseCapture();return false;}msResolves++;return true;}
function clarityState(){let applied=[];if(afExt){const prev=gl.getParameter(gl.ACTIVE_TEXTURE);gl.activeTexture(gl.TEXTURE0);const bound=gl.getParameter(gl.TEXTURE_BINDING_2D);for(const t of tex.slice(0,worldTextureCount)){gl.bindTexture(gl.TEXTURE_2D,t.id);applied.push(gl.getTexParameter(gl.TEXTURE_2D,afExt.TEXTURE_MAX_ANISOTROPY_EXT));}gl.bindTexture(gl.TEXTURE_2D,bound);gl.activeTexture(prev);}let actualSamples=0;if(msCapture){gl.bindRenderbuffer(gl.RENDERBUFFER,msCapture.color);actualSamples=gl.getRenderbufferParameter(gl.RENDERBUFFER,gl.RENDERBUFFER_SAMPLES);gl.bindRenderbuffer(gl.RENDERBUFFER,null);}return {mode:clarityMode(),afMax,afApplied,applied,worldTextureCount,captureSamples:actualSamples,msFailed,msResolves,msReleased,extraBytes:msCapture?msCapture.w*msCapture.h*8*msCapture.samples:0,postProcessing:false};}
function ensureScene""")
 s=once(s,"function draw(){if(dead)return;gl.useProgram(program);","function draw(){if(dead)return;updateFiltering();if(clarityMode()!=='C')releaseCapture();gl.useProgram(program);")
 s=once(s,"target===sceneFbo||mode===0","target!==null||mode===0") if s.count("target===sceneFbo||mode===0")==1 else s.replace("target===sceneFbo||mode===0","target!==null||mode===0")
 s=once(s,"if(mode===1){ensureScene(W,H);let key=", "if(mode===1){ensureScene(W,H);const capture=captureTarget(W,H);let key=")
 s=once(s,"if(key!==sceneKey){pass(false,sceneFbo,true);sceneKey=key;}}pass(false,null,false);","if(key!==sceneKey){pass(false,capture,true);if(capture!==sceneFbo&&!resolveCapture(W,H))pass(false,sceneFbo,true);sceneKey=key;}}else releaseCapture();pass(false,null,false);")
 s=once(s,"function dispose(){if(dead)return;rogue?.dispose();","function dispose(){if(dead)return;releaseCapture();rogue?.dispose();")
 s=once(s,"window.qa={display:","window.qa={clarity:{state:clarityState,set:v=>{if(!['A','B','C'].includes(v))throw Error('clarity mode');clarityOverride=v;sceneKey='';dirty=true;draw();return clarityState();}},display:")
 return s

def controls(s):
 # Exact original simple DOM groups: button/span standalone or label wrapping select/range. Preserve every id.
 body=s.split('<div class="controls"><button id="walkToggle">',1)[1].split('</div><script',1)[0];body='<button id="walkToggle">'+body
 sound=s.split('<div class="controls soundControls" aria-label="环境音">',1)[1].split('</div><script',1)[0]
 tokens=re.findall(r'<(?:button|span|label)\b[^>]*>.*?</(?:button|label|span)>',body+sound,re.S)
 # sound volume label contains an inner span, so parse label through its closing tag rather than the span.
 tokens=re.findall(r'<button\b[^>]*>.*?</button>|<label\b[^>]*>.*?</label>|<span\b[^>]*>.*?</span>',body+sound,re.S)
 by={re.search(r'\bid="([^" ]+)"',x)[1]:x for x in tokens};require(len(by)==len(tokens),'control ids')
 groups=[('探索与镜头','walkToggle rogueToggle skinToggle walkStatus tour coast rockReverse falls horizon journey hero gate back zoom reset'),('自然与时间','original dawn noon dusk blueHour moonNight clock clockLabel dayToggle daySpeed dayPhase dayLabel life lifePlay lifeTime fallsDetail fallsPlay rock refined mode play time'),('声音','soundToggle soundMute soundScene soundVolume soundStatus'),('画面与显示','gray status')]
 out=[];used=set()
 for title,keys in groups:
  ks=keys.split();used.update(ks);items=''.join(by[k] for k in ks)
  if title=='画面与显示':items='<label>画质 <select id="qualityMode"><option value="auto">自动（流畅优先）</option><option value="smooth">流畅</option><option value="balanced">均衡</option><option value="high">高清（手机）</option><option value="desktop">电脑高清（最高207万像素）</option></select></label><span id="qualityInfo"></span><button id="full">全屏 / 横屏</button>'+items
  out.append('<details><summary>'+title+'</summary><div class="controls">'+items+'</div></details>')
 require(used==set(by),f'missing controls {set(by)-used}')
 out.append('<details><summary>离线与关于</summary><div class="controls"><button id="offlinePrepare">准备离线资源</button><span id="cacheStatus">缓存服务初始化中…</span><a id="licensesLink" href="licenses/credits.html">素材及许可证</a></div></details>')
 return ''.join(out)

def main(src,out):
 require(H((src/'manifest.json').read_bytes())==BASE,'baseline manifest hash mismatch');manifest=json.loads(txt(src/'manifest.json'));require(len(manifest['files'])==53,'file count');original={x['path']:(src/x['path']).read_bytes() for x in manifest['files']}
 for f in manifest['files']:require(len(original[f['path']])==f['bytes'] and H(original[f['path']])==f['sha256'],'resource mismatch '+f['path'])
 require(not out.exists() or not any(out.iterdir()),'output must be empty');out.mkdir(parents=True,exist_ok=True)
 files={};logical={}
 def emit(p,b):
  if isinstance(b,str):b=b.encode('utf-8')
  h=H(b);path='assets/'+h+'/'+Path(p).name;put(out/path,b);files[path]=h;logical[p]=path;return path
 # Retain all immutable assets, but exclude local launchers from the public site. Keep original license data.
 ignored={'index.html','README.md','start.py','start.sh','启动海岛.cmd','world/render.js','world/assets.js'}
 for p,b in original.items():
  if p not in ignored:emit(p,b)
 # Source map uses logical paths only; immutable resource URLs are content-addressed.
 a=original['world/assets.js'].decode();a=once(a,"fetch(new URL(p,root),{credentials:'same-origin'})","fetch(new URL(window.AtlantisPaths[p],root),{credentials:'same-origin'})");emit('world/assets.js',a)
 emit('world/render.js',patch_render(original['world/render.js'].decode()))
 for p in ['mobile-core.js','mobile.js','mobile.css']:emit(p,txt(R/'src'/p))
 # Match only asset references; do not change world bytes or their logical IDs.
 map_js='window.AtlantisPaths=Object.freeze('+json.dumps({p:v for p,v in sorted(logical.items()) if p.startswith(('world/','characters/','textures/','audio/'))},separators=(',',':'))+');\n'
 emit('asset-map.js',map_js)
 # All PWA assets are content addressed too; scope resolves from manifest's nested URL.
 for p in ['icon.svg','icon-192.png','icon-512.png']:emit('icons/'+p,(R/'src'/p).read_bytes())
 emit('licenses/Quaternius-CC0.txt',(R/'src/Quaternius-CC0.txt').read_bytes())
 credits=txt(R/'src/credits.html').replace('__LICENSE_JSON__','../../'+logical['licenses/licenses.json']).replace('__QUAT_LICENSE__','../../'+logical['licenses/Quaternius-CC0.txt'])
 emit('licenses/credits.html',credits)
 pwa={'id':'../../','name':'ATLANTIS · 掌中世界','short_name':'Atlantis','start_url':'../../','scope':'../../','display':'standalone','orientation':'landscape','background_color':'#102e38','theme_color':'#102e38','icons':[{'src':'../../'+logical['icons/icon-192.png'],'sizes':'192x192','type':'image/png','purpose':'any'},{'src':'../../'+logical['icons/icon-512.png'],'sizes':'512x512','type':'image/png','purpose':'any'}]}
 emit('manifest.webmanifest',json.dumps(pwa,ensure_ascii=False,separators=(',',':')))
 release=H(json.dumps(files,sort_keys=True,separators=(',',':')).encode()+Path(__file__).read_bytes()+ (R/'src/bootstrap-template.js').read_bytes()+(R/'src/sw-template.js').read_bytes())[:24]
 scripts=[logical[k] for k in ['mobile-core.js','mobile.js','asset-map.js','engine/babylon.js','engine/babylon.loaders.js','characters/rogue-bridge.js','world/assets.js','world/render.js','audio/soundscape.js']]
 boot=txt(R/'src/bootstrap-template.js').replace('__RELEASE__',json.dumps(release)).replace('__SCRIPTS__',json.dumps(scripts,separators=(',',':')));emit('bootstrap.js',boot)
 # Stable navigation shell only. The release marker couples offline snapshot to its exact cache manifest.
 html0='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="theme-color" content="#102e38"><meta name="atlantis-release" content="{release}"><title>ATLANTIS · 掌中世界</title><link rel="manifest" href="{manifest}"><link rel="icon" href="{icon}" type="image/svg+xml"><link rel="stylesheet" href="{css}"></head><body><main id="stage"><canvas id="c" aria-label="Atlantis 海岛世界"></canvas><div id="walkPad"><div id="joystick" aria-label="移动摇杆"><div id="stick"></div></div></div><div id="label"></div></main><div id="hud"><div id="brand">ATLANTIS</div><div id="hudTools"><button id="walkQuick" disabled>踏上海岸</button><button id="menuToggle" aria-label="打开设置" aria-expanded="false" aria-controls="settings">☰</button></div><span id="hint">右侧滑动 · 观察海岛</span><span id="rotateHint">横放手机，体验更佳</span></div><div id="loading" role="status"><strong>ATLANTIS</strong><div id="loadingText">正在加载海岛…</div><button id="retry" hidden>重新加载</button></div><div id="scrim" hidden></div><aside id="settings" role="dialog" aria-modal="true" aria-label="海岛设置" hidden><div id="settingsHead"><strong>海岛设置</strong><button id="menuClose" aria-label="关闭设置">关闭</button></div><div id="settingsBody">{controls}</div></aside><script src="{boot}" defer></script></body></html>'''.format(release=release,css=logical['mobile.css'],controls=controls(original['index.html'].decode()).replace('licenses/credits.html',logical['licenses/credits.html']),boot=logical['bootstrap.js'],manifest=logical['manifest.webmanifest'],icon=logical['icons/icon.svg'])
 put(out/'index.html',html0);put(out/'.nojekyll',b'')
 required=sorted(p for p in files if not p.endswith('.wav'))
 sw=txt(R/'src/sw-template.js').replace('__RELEASE__',json.dumps(release)).replace('__FILES__',json.dumps(files,sort_keys=True,separators=(',',':'))).replace('__REQUIRED__',json.dumps(required,separators=(',',':')))
 put(out/'sw.js',sw)
 output={'release':release,'baseline_manifest':BASE,'files':files,'logical':logical,'required':required,'bytes':sum(p.stat().st_size for p in out.rglob('*') if p.is_file()),'required_bytes':sum((out/p).stat().st_size for p in required),'audio_bytes':sum((out/p).stat().st_size for p in files if p.endswith('.wav'))}
 put(out/'release.json',json.dumps(output,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:v for k,v in output.items() if k not in ('files','logical','required')},indent=2))
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
