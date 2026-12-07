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
  await ev("qa.setDayAuto(false);qa.setDay(12);qa.setPlaying(false);qa.setLifePlaying(false);qa.setFallsPlaying(false);qa.walk.enter()");
  report.frames=await ev("(()=>{const frames=[];for(let i=0;i<16;i++){if(!qa.walk.step(-1,0,.025/.85))throw Error('route blocked '+i);qa.draw();const s=qa.rogue.state();frames.push({walk:qa.walk.state(),pose:s.pose});}return frames})()");
  for(const f of report.frames){assert(f.walk.finite&&f.pose.finite);assert(f.pose.soles.every(s=>s.minGap===null||s.minGap>=.0039))}
  report.views=[];
  for(const [label,angle] of [['rear',Math.PI/2],['side',0],['front',-Math.PI/2]]){
    const frames=[];
    for(const [rev,show] of [['A1',true],['B',false],['A2',true]]){
      const p=await ev("qa.walk.diagnostic(true,"+show+","+angle+");");
      assert(p.records.some(r=>r.name==='Rogue_Cape'));assert.equal(p.cape,show);
      const frame=await ev("({pixels:qa.pixels(),walk:qa.walk.state(),pose:qa.rogue.state().pose,camera:qa.walk.camera()})");
      assert.equal(frame.pixels.error,0);assert(frame.pixels.colors>100);assert(frame.pose.finite);
      frames.push({rev,probe:p,...frame});await shot(label+'-'+rev);
    }
    assert.equal(frames[0].pixels.hash,frames[2].pixels.hash,'A rollback '+label);
    for(const f of frames){assert.equal(f.walk.x,frames[0].walk.x);assert.equal(f.walk.y,frames[0].walk.y);assert.equal(f.walk.z,frames[0].walk.z);assert.equal(f.pose.frame,frames[0].pose.frame)}
    report.views.push({label,frames,changed:frames[0].pixels.hash!==frames[1].pixels.hash});
  }
  assert(report.views[0].changed,'cape does not affect rear render');
  await ev("qa.walk.diagnostic(false,true,Math.PI/2)");
  const p=await ev("(()=>{const r=document.getElementById('joystick').getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2,r:r.width*.30}})()");
  await c('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:p.x,y:p.y,id:1}]});await c('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:p.x,y:p.y-p.r,id:1}]});
  await poll(()=>ev('qa.walk.state().moved>.435'),15000);await c('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
  report.touch=await ev('({walk:qa.walk.state(),input:{...AtlantisMobile.input},rogue:qa.rogue.state()})');assert.equal(report.touch.input.x,0);assert.equal(report.touch.input.y,0);await shot('restored-touch');
  report.dispose=await ev('qa.dispose()');for(const v of Object.values(report.dispose))assert.equal(v.stillValid,0);const n=await ev('qa.state().frames');await sleep(300);assert.equal(await ev('qa.state().frames'),n);
  assert(!errors.length,JSON.stringify(errors));assert(http.every(x=>x.status<400),JSON.stringify(http.filter(x=>x.status>=400)));report.status='PASS_SOFTWARE_WEBGL2';
 }catch(e){report.status='FAIL';report.error=String(e.stack||e);try{await shot('failure');report.page=await ev("({status:document.getElementById('status')?.textContent,loading:document.getElementById('loadingText')?.textContent})")}catch{}process.exitCode=1}
 finally{report.errors=errors;report.http=http;fs.writeFileSync(out+'/report.json',JSON.stringify(report,null,2));console.log(JSON.stringify({status:report.status,error:report.error}));ws.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
