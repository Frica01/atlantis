'use strict';
// Real browser smoke test for LIFE I. Software WebGL2 is not mobile GPU evidence.
const fs=require('node:fs'),assert=require('node:assert/strict');
const out=process.argv[2]||'life-evidence';fs.mkdirSync(out,{recursive:true});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function poll(f,ms=90000){const end=Date.now()+ms;while(Date.now()<end){try{const v=await f();if(v)return v}catch(e){}await sleep(150)}throw Error('poll timeout')}
(async()=>{
 const tab=await poll(async()=>{const r=await fetch('http://127.0.0.1:9222/json/list');return (await r.json()).find(x=>x.type==='page')},15000);
 const ws=new WebSocket(tab.webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});
 let seq=0,pending=new Map(),errors=[],http=[],report={status:'IN_PROGRESS'};
 ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);if(p){pending.delete(m.id);m.error?p.reject(Error(JSON.stringify(m.error))):p.resolve(m.result)}}else if(m.method==='Runtime.exceptionThrown')errors.push(m.params);else if(m.method==='Network.responseReceived')http.push({url:m.params.response.url,status:m.params.response.status})};
 const c=(method,params={})=>new Promise((resolve,reject)=>{const id=++seq;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}));setTimeout(()=>{if(pending.delete(id))reject(Error('CDP timeout '+method))},90000).unref()});
 const ev=async expression=>{const r=await c('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value};
 const shot=async name=>{const r=await c('Page.captureScreenshot',{format:'png',fromSurface:true});fs.writeFileSync(out+'/'+name+'.png',Buffer.from(r.data,'base64'))};
 try{
  await c('Page.enable');await c('Runtime.enable');await c('Network.enable');await c('Network.setCacheDisabled',{cacheDisabled:true});
  await c('Emulation.setDeviceMetricsOverride',{width:844,height:390,deviceScaleFactor:1,mobile:true,screenOrientation:{type:'landscapePrimary',angle:90}});
  await c('Emulation.setTouchEmulationEnabled',{enabled:true,maxTouchPoints:2});
  await c('Page.navigate',{url:'http://127.0.0.1:8766/'});
  await poll(()=>ev("document.body?.dataset.mobileReady==='true' && !!window.qa"),120000);
  await ev("qa.setDayAuto(false);qa.setDay(12);qa.setPlaying(false);qa.setLifePlaying(false);qa.setFallsPlaying(false);qa.view('coast');qa.setTime(2);qa.setLifeTime(2);qa.setFallsTime(2)");
  await c('Emulation.setDeviceMetricsOverride',{width:1920,height:1080,deviceScaleFactor:1,mobile:false});
  report.views=[];
  async function select(mode){await ev("(()=>{const e=document.getElementById('qualityMode');e.value="+JSON.stringify(mode)+";e.dispatchEvent(new Event('change',{bubbles:true}));})()")}
  await select('desktop');
  await poll(()=>ev("JSON.stringify(qa.display().canvas)==='[1920,1080]'"),10000);
  // The same fixed camera, geometry, lights and time. B changes only texture sampling; C adds capture MSAA.
  for(const view of ['coast','gate']){
    await ev("qa.view("+JSON.stringify(view)+");qa.draw()");
    const frames=[];
    for(const [mode,label] of [['A','A1'],['B','B'],['A','A2'],['C','C'],['A','A3']]){
      await ev("qa.clarity.set("+JSON.stringify(mode)+")");
      const draw=await ev('qa.draw()');
      const frame=await ev("({display:qa.display(),clarity:qa.clarity.state(),pixels:qa.pixels()})");
      assert.deepEqual(frame.display.canvas,[1920,1080]);assert.deepEqual(frame.display.drawingBuffer,[1920,1080]);assert.deepEqual(frame.display.sceneTarget,[1920,1080]);assert.equal(frame.pixels.error,0);assert.equal(draw.error,0);assert(frame.pixels.colors>100);
      assert.equal(frame.clarity.mode,mode);assert.equal(frame.clarity.postProcessing,false);
      if(mode==='A'){assert.equal(frame.clarity.captureSamples,0);assert.equal(frame.clarity.extraBytes,0);assert.equal(frame.clarity.afApplied,1);assert(frame.clarity.applied.every(n=>n===1));}
      if(mode==='B'||mode==='C'){assert.equal(frame.clarity.afApplied,Math.min(8,frame.clarity.afMax));assert(frame.clarity.applied.every(n=>n===frame.clarity.afApplied));}
      if(mode==='B')assert.equal(frame.clarity.captureSamples,0);
      if(mode==='C'&&!frame.clarity.msFailed){assert(frame.clarity.captureSamples>1&&frame.clarity.captureSamples<=4);assert(frame.clarity.msResolves>0);assert(frame.clarity.extraBytes<=66355200);}
      frames.push({mode,label,...frame,draw});await shot(view+'-'+label);
    }
    assert.equal(frames[0].pixels.hash,frames[2].pixels.hash,'filter rollback '+view);
    assert.equal(frames[0].pixels.hash,frames[4].pixels.hash,'capture rollback '+view);
    if(frames[3].clarity.captureSamples)assert(frames[4].clarity.msReleased>=frames[3].clarity.msReleased+3);
    report.views.push({view,frames,filterChanged:frames[0].pixels.hash!==frames[1].pixels.hash,captureChanged:frames[1].pixels.hash!==frames[3].pixels.hash});
  }
  // Revert desktop setting to auto, then verify mobile landscape and existing touch.
  await c('Emulation.setDeviceMetricsOverride',{width:844,height:390,deviceScaleFactor:1,mobile:true,screenOrientation:{type:'landscapePrimary',angle:90}});
  await select('auto');await poll(()=>ev("qa.display().mode==='auto'&&document.getElementById('c').getBoundingClientRect().width===844"),10000);
  await ev('qa.draw()');report.mobile=await ev('qa.display()');report.mobileClarity=await ev('qa.clarity.state()');assert.equal(report.mobileClarity.afApplied,1);assert.equal(report.mobileClarity.captureSamples,0);assert.equal(report.mobileClarity.extraBytes,0);assert(report.mobile.canvas[0]*report.mobile.canvas[1]<=140000);assert.deepEqual(report.mobile.canvas,report.mobile.sceneTarget);await shot('mobile-auto');
  await ev("qa.walk.enter()");const p=await ev("(()=>{const r=document.getElementById('joystick').getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2,r:r.width*.30}})()");
  await c('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:p.x,y:p.y,id:1}]});await c('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:p.x,y:p.y-p.r,id:1}]});
  await poll(()=>ev('qa.walk.state().moved>.035'),15000);await c('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
  report.walk=await ev('({walk:qa.walk.state(),input:{...AtlantisMobile.input},rogue:qa.rogue.state()})');assert.equal(report.walk.input.x,0);assert.equal(report.walk.input.y,0);assert(report.walk.rogue.ready&&report.walk.rogue.active);await shot('06-walk');
  report.dispose=await ev('qa.dispose()');for(const v of Object.values(report.dispose))assert.equal(v.stillValid,0);const n=await ev('qa.state().frames');await sleep(300);assert.equal(await ev('qa.state().frames'),n);
  assert(!errors.length,JSON.stringify(errors));assert(http.every(x=>x.status<400),JSON.stringify(http.filter(x=>x.status>=400)));report.status='PASS_SOFTWARE_WEBGL2';
 }catch(e){report.status='FAIL';report.error=String(e.stack||e);try{await shot('failure');report.page=await ev("({status:document.getElementById('status')?.textContent,loading:document.getElementById('loadingText')?.textContent})")}catch{}process.exitCode=1}
 finally{report.errors=errors;report.http=http;fs.writeFileSync(out+'/report.json',JSON.stringify(report,null,2));console.log(JSON.stringify({status:report.status,error:report.error}));ws.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
