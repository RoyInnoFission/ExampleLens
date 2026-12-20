'use strict';
const console={warn:()=>{},log:()=>{},error:()=>{}},window=globalThis;
function measure(pkg,source,points) {
 const mod={exports:{}};
 new Function('module','exports',source).call(globalThis,mod,mod.exports);
 const api=mod.exports.default||mod.exports;
 const res={};
 let maps=pkg==='big.js'?{DOWN:0,HALF_UP:1,HALF_EVEN:2,UP:3}:
 pkg==='bignumber.js'?{UP:0,DOWN:1,CEIL:2,FLOOR:3,HALF_UP:4,HALF_DOWN:5,HALF_EVEN:6,HALF_CEIL:7,HALF_FLOOR:8}:
 pkg==='dinero.js'?{HALF_EVEN:'HALF_EVEN',HALF_UP:'HALF_AWAY_FROM_ZERO',HALF_DOWN:'HALF_TOWARDS_ZERO'}:{NEAREST:1};
 function text(x,s){let a=String(Math.abs(x)).padStart(s+1,'0');return (x<0?'-':'')+a.slice(0,-s)+'.'+a.slice(-s)}
 for(const mode of Object.keys(maps)){
   try{
     let rm=maps[mode];
     if(pkg==='big.js')api.RM=rm;
     if(pkg==='bignumber.js')api.config({ROUNDING_MODE:rm});
     let a=points.map(([x,s,k])=>{
       let raw=text(x,s),f=Number(raw),z;
       if(mode==='NEAREST' && 2*(Math.abs(x)%10**(s-k))===10**(s-k))return null;
       try{
         if(pkg==='big.js'||pkg==='bignumber.js')z=new api(raw).toFixed(k);
         if(pkg==='number-precision')z=api.round(f,k);
         if(pkg==='accounting'||pkg==='accounting-js')z=api.toFixed(f,k);
         if(pkg==='dinero.js'){
           let y=api({amount:x,precision:s});
           if(y.getPrecision()!==s)return null;
           let out=y.convertPrecision(k,rm);
           return out.getPrecision()===k?out.getAmount():null;
         }
         if(pkg==='currency.js'){
           const fn=typeof api==='function'?api:globalThis.currency;
           z=fn(f,{precision:k}).value;
         }
         if(pkg==='numeral')z=api(f).format(k?'0.'+'0'.repeat(k):'0');
         if(pkg==='round-to')z=(api.roundTo||api)(f,k);
         if(z==null||String(z).trim()==='')return null;
         let units=Number(z)*10**k;
         if(!Number.isFinite(units)||Math.abs(units-Math.round(units))>1e-6)return null;
         return Math.round(units)
       }catch(e){return null}
     });
     if(a.some(y=>y!==null))res[mode]=a
   }catch(e){}
 }
 return JSON.stringify(res)
}
