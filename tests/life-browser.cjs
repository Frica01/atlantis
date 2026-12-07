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
  report.start=await ev('qa.state()');const s=report.start;
  assert(s.version.includes('WebGL 2'));assert(s.playing&&s.lifePlaying&&s.fallsPlaying&&s.dayAuto&&s.life&&s.fallsDetail);
  await shot('01-default');
  await poll(()=>ev(`(()=>{const x=qa.state();return x.tm>${s.tm}+.15&&x.fallsTime>${s.fallsTime}+.15&&x.lifeTime>${s.lifeTime}+.15&&x.dayHour>${s.dayHour}+.001})()`),60000);
  report.advanced=await ev('qa.state()');assert(report.advanced.natureTicks>s.natureTicks);await shot('02-alive');
  // Freeze lighting and ambient clocks for fixed-camera comparisons, then advance actual shader phases.
  await ev("qa.setDayAuto(false);qa.setDay(12);qa.setPlaying(false);qa.setLifePlaying(false);qa.setFallsPlaying(false);qa.view('falls');qa.setTime(2);qa.setLifeTime(2);qa.setFallsTime(2);qa.draw()");
  report.A=await ev('qa.pixels()');await shot('03-A-fixed');
  await ev('qa.setTime(4);qa.setLifeTime(4);qa.setFallsTime(4);qa.draw()');report.B=await ev('qa.pixels()');await shot('04-B-fixed');
  await ev('qa.setTime(2);qa.setLifeTime(2);qa.setFallsTime(2);qa.draw()');report.A2=await ev('qa.pixels()');await shot('05-A-restored');
  assert.equal(report.A.error,0);assert.equal(report.B.error,0);assert.equal(report.A2.error,0);assert(report.A.colors>100);assert.notEqual(report.A.hash,report.B.hash);assert.equal(report.A.hash,report.A2.hash);
  report.paused=await ev('qa.state()');await sleep(800);report.pausedAfter=await ev('qa.state()');for(const k of ['tm','lifeTime','fallsTime','dayHour','natureTicks'])assert.equal(report.paused[k],report.pausedAfter[k],k);
  await ev("qa.walk.enter()");const p=await ev("(()=>{const r=document.getElementById('joystick').getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2,r:r.width*.30}})()");
  await c('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:p.x,y:p.y,id:1}]});await c('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:p.x,y:p.y-p.r,id:1}]});
  await poll(()=>ev('qa.walk.state().moved>.035'),15000);await c('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
  report.walk=await ev('({walk:qa.walk.state(),input:{...AtlantisMobile.input},rogue:qa.rogue.state()})');assert.equal(report.walk.input.x,0);assert.equal(report.walk.input.y,0);assert(report.walk.rogue.ready&&report.walk.rogue.active);await shot('06-walk');
  report.dispose=await ev('qa.dispose()');for(const v of Object.values(report.dispose))assert.equal(v.stillValid,0);const n=await ev('qa.state().frames');await sleep(300);assert.equal(await ev('qa.state().frames'),n);
  assert(!errors.length,JSON.stringify(errors));assert(http.every(x=>x.status<400),JSON.stringify(http.filter(x=>x.status>=400)));report.status='PASS_SOFTWARE_WEBGL2';
 }catch(e){report.status='FAIL';report.error=String(e.stack||e);try{await shot('failure');report.page=await ev("({status:document.getElementById('status')?.textContent,loading:document.getElementById('loadingText')?.textContent})")}catch{}process.exitCode=1}
 finally{report.errors=errors;report.http=http;fs.writeFileSync(out+'/report.json',JSON.stringify(report,null,2));console.log(JSON.stringify({status:report.status,error:report.error}));ws.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
