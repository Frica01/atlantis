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
  for(const [mode,label] of [['high','A1-high'],['desktop','B-desktop'],['high','A2-high']]){
    await select(mode);
    const expected=await ev("(()=>{const c=document.getElementById('c'),r=c.getBoundingClientRect();return AtlantisMobileCore.size(r.width,r.height,devicePixelRatio,AtlantisMobile.quality.budget)})()");
    await poll(()=>ev("JSON.stringify(qa.display().canvas)==="+JSON.stringify(JSON.stringify(expected))),10000);
    await ev('qa.draw()');
    const frame=await ev("({display:qa.display(),pixels:qa.pixels(),state:qa.state(),viewport:[innerWidth,innerHeight],css:document.getElementById('c').getBoundingClientRect().toJSON()})");
    assert.deepEqual(frame.display.canvas,expected);assert.deepEqual(frame.display.drawingBuffer,expected);assert.deepEqual(frame.display.sceneTarget,expected);assert.equal(frame.display.mode,mode);assert.equal(frame.pixels.error,0);assert(frame.pixels.colors>100);assert(frame.state.version.includes('WebGL 2'));assert.equal(frame.css.width,1920);assert.equal(frame.css.height,1080);
    if(mode==='desktop')assert.deepEqual(expected,[1920,1080]);else assert(expected[0]*expected[1]<=690000);
    report.views.push({label,...frame});await shot(label);
  }
  assert.equal(report.views[0].pixels.hash,report.views[2].pixels.hash);
  assert(report.views[1].display.canvas[0]*report.views[1].display.canvas[1]>=3*report.views[0].display.canvas[0]*report.views[0].display.canvas[1]);
  // Revert desktop setting to auto, then verify mobile landscape and existing touch.
  await c('Emulation.setDeviceMetricsOverride',{width:844,height:390,deviceScaleFactor:1,mobile:true,screenOrientation:{type:'landscapePrimary',angle:90}});
  await select('auto');await poll(()=>ev("qa.display().mode==='auto'&&document.getElementById('c').getBoundingClientRect().width===844"),10000);
  await ev('qa.draw()');report.mobile=await ev('qa.display()');assert(report.mobile.canvas[0]*report.mobile.canvas[1]<=140000);assert.deepEqual(report.mobile.canvas,report.mobile.sceneTarget);await shot('mobile-auto');
  await ev("qa.walk.enter()");const p=await ev("(()=>{const r=document.getElementById('joystick').getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2,r:r.width*.30}})()");
  await c('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:p.x,y:p.y,id:1}]});await c('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:p.x,y:p.y-p.r,id:1}]});
  await poll(()=>ev('qa.walk.state().moved>.035'),15000);await c('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
  report.walk=await ev('({walk:qa.walk.state(),input:{...AtlantisMobile.input},rogue:qa.rogue.state()})');assert.equal(report.walk.input.x,0);assert.equal(report.walk.input.y,0);assert(report.walk.rogue.ready&&report.walk.rogue.active);await shot('06-walk');
  report.dispose=await ev('qa.dispose()');for(const v of Object.values(report.dispose))assert.equal(v.stillValid,0);const n=await ev('qa.state().frames');await sleep(300);assert.equal(await ev('qa.state().frames'),n);
  assert(!errors.length,JSON.stringify(errors));assert(http.every(x=>x.status<400),JSON.stringify(http.filter(x=>x.status>=400)));report.status='PASS_SOFTWARE_WEBGL2';
 }catch(e){report.status='FAIL';report.error=String(e.stack||e);try{await shot('failure');report.page=await ev("({status:document.getElementById('status')?.textContent,loading:document.getElementById('loadingText')?.textContent})")}catch{}process.exitCode=1}
 finally{report.errors=errors;report.http=http;fs.writeFileSync(out+'/report.json',JSON.stringify(report,null,2));console.log(JSON.stringify({status:report.status,error:report.error}));ws.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
