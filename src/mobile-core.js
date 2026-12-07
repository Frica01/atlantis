/* ATLANTIS Mobile Genesis: small, deterministic control and resolution helpers. */
(function(root){'use strict';
 const budgets=Object.freeze({smooth:140000,balanced:320000,high:690000,desktop:2073600});
 function size(w,h,d,b){if(!(w>0&&h>0))return null;const desktop=b===budgets.desktop,limitW=desktop?1920:1600,limitH=desktop?1920:1100;const s=Math.min(Math.max(.1,Math.min(desktop?2:1.5,d||1)),limitW/w,limitH/h,Math.sqrt(b/(w*h)));return [Math.max(1,Math.floor(w*s)),Math.max(1,Math.floor(h*s))];}
 function vector(dx,dy,r){const m=Math.hypot(dx,dy),s=Math.min(1,m/Math.max(1,r));if(s<.12)return {x:0,y:0};const a=(s-.12)/.88;return{x:dx/m*a,y:-dy/m*a};}
 function adaptive(){let budget=140000,mode='auto',n=0,slow=0,fast=0,last=null,next=0;
  const clear=()=>{last=null;n=slow=fast=0;};
  return {get budget(){return mode==='auto'?budget:budgets[mode]},get mode(){return mode},set(m){if(m!=='auto'&&!Object.hasOwn(budgets,m))return false;mode=m;budget=140000;clear();next=0;return true;},reset(){clear();},sample(now,active){if(mode!=='auto'||!active||!Number.isFinite(now)){clear();return false;}if(last===null){last=now;return false;}const dt=now-last;last=now;if(dt<=0){clear();return false;}n++;slow+=Number(dt>40);fast+=Number(dt<23);if(n<45)return false;let previous=budget;if(now>=next){if(slow/n>.30)budget=Math.max(70000,Math.floor(budget*.8));else if(fast/n>.90)budget=Math.min(240000,Math.ceil(budget*1.12));if(previous!==budget)next=now+(budget<previous?1800:6500);}n=slow=fast=0;return budget!==previous;}};
 }
 const api=Object.freeze({size,vector,adaptive,budgets});if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.AtlantisMobileCore=api;
})(globalThis);
