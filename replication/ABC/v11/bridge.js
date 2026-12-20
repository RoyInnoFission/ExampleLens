'use strict';
const cache={},noop=()=>{},console={warn:noop,error:noop,log:noop},window=globalThis,self=globalThis;
function loadModule(file){
 if(file==="isnumber")return n=>typeof n==="number" && Number.isFinite(n);
 if(file.startsWith("@babel/runtime/helpers/")){
    const ops={interopRequireDefault:t=>t&&t.__esModule?t:{default:t},typeof:t=>typeof t,
        interopRequireWildcard:t=>t&&t.__esModule?t:{...t,default:t}};
    const f=ops[file.split("/").pop()];if(!f)throw Error('helper');f.default=f;return f
 }
 if(!Object.hasOwnProperty.call(sources,file)){
   file=[file+'.js',file+'/index.js',file+'.cjs'].find(x=>Object.hasOwnProperty.call(sources,x));
   if(!file)throw Error('missing')
 }
 if(cache[file])return cache[file].exports;
 const mod={exports:{}};cache[file]=mod;
 const req=s=>{
    if(!s.startsWith('.'))return loadModule(s);
    let a=file.split('/');a.pop();
    for(const x of s.split('/'))if(x==='..')a.pop();else if(x!=='.')a.push(x);
    return loadModule(a.join('/'))
 };
 try{new Function('module','exports','require',sources[file]).call(mod.exports,mod,mod.exports,req)}
 catch(e){delete cache[file];throw e}
 return mod.exports
}
function native(y,m,d){let a=new Date(0);a.setUTCFullYear(y,m-1,d);return a}
const stamp=z=>z.getUTCFullYear()*10000+(z.getUTCMonth()+1)*100+z.getUTCDate();
const text=(y,m,d)=>String(y).padStart(4,'0')+'-'+String(m).padStart(2,'0')+'-'+String(d).padStart(2,'0');
function evaluator(pkg,entry,op,major){
 const isDay=pkg==='dayjs';
 if(pkg==='moment'||isDay){
    const lib=loadModule(entry);
    if(isDay) for (const p of ['isLeapYear','isoWeek','isoWeeksInYear','weekOfYear','quarterOfYear','dayOfYear']){
      if(sources['plugin/'+p+'.js'])lib.extend(loadModule('plugin/'+p+'.js'))
    }
    const fields={year:'year',month:'month',day:'date',weekday:'day',isoDay:'isoWeekday',dayOfYear:'dayOfYear',isoWeek:'isoWeek',isoYear:'isoWeekYear',isoWeeks:'isoWeeksInYear',weeksOfIsoYear:'isoWeeksInISOWeekYear',daysInMonth:'daysInMonth',leap:'isLeapYear',quarter:'quarter'};
    const key=fields[op],units={addMonths:'month',addYears:'year',addQuarters:'quarter',addDays:'day',addWeeks:'week'};
    if(!key && !units[op] && !['setYear','setMonth','setDate','parseISO','startMonth','endMonth','startQuarter','endQuarter','startYear','endYear','startIso','endIso'].includes(op))return;
    return ([y,m,d,k])=>{
      const t=op==='parseISO'?text(y,m,d):native(y,m,d), z=isDay?lib(t):lib.utc(t);
      if(key)return Number(z[key]())+(key==='month'?1:0);
      if((op.includes('Quarter')||op==='addQuarters')&&typeof z.quarter!=='function')return null;
      if(op.endsWith('Iso')&&typeof z.isoWeek!=='function')return null;
      let val=z;
      if(units[op])val=isDay?z.add(k,units[op]):z.add(units[op]+'s',k);
      else if(op==='setYear')val=z.year(y+k);
      else if(op==='setMonth')val=z.month((k+12)%12);
      else if(op==='setDate')val=z.date(k);
      else if(op!=='parseISO'){
        const start=op.startsWith('start'),s=op.slice(start?5:3);
        val=z[start?'startOf':'endOf'](s==='Iso'?'isoWeek':s.toLowerCase())
      }
      return stamp(val.toDate())
    }
 }
 if(pkg==='date-fns'){
    const keys={year:'getYear',month:'getMonth',day:'getDate',weekday:'getDay',isoDay:'getISODay',dayOfYear:'getDayOfYear',isoWeek:'getISOWeek',isoYear:'getISOWeekYear',weeksOfIsoYear:'getISOWeeksInYear',daysInMonth:'getDaysInMonth',daysInYear:'getDaysInYear',leap:'isLeapYear',quarter:'getQuarter'};
    let key=keys[op]||op.replace(/^(start|end)/,'$1Of').replace(/IsoYear/,'ISOWeekYear').replace(/Iso/,'ISOWeek');
    if(op==='isoWeeks')return;
    if(major===1)key=key.replace('ISOWeekYear','ISOYear').replace('ISO','Iso').replace(/[A-Z]/g,s=>'_'+s.toLowerCase());
    const mod=loadModule(major>=4?key+'.cjs':key),f=typeof mod==='function'?mod:(mod.default||mod[key]);
    if(typeof f!=='function')return;
    return ([y,m,d,k])=>{
      let a=native(y,m,d),v;
      if(op==='parseISO')v=f(text(y,m,d));
      else if(op.startsWith('set')||op.startsWith('add'))v=f(a,op==='setYear'?y+k:op==='setMonth'?(k+12)%12:k);
      else v=f(a);
      return keys[op]?Number(v)+(op==='month'?1:0):stamp(v)
    }
 }
 if(pkg==='luxon'){
    if(typeof Intl==='undefined')globalThis.Intl={DateTimeFormat:class{resolvedOptions(){return {locale:'en-US',numberingSystem:'latn',calendar:'gregory',timeZone:'UTC'}}}};
    const {DateTime}=loadModule(entry);
    const fields={year:'year',month:'month',day:'day',isoDay:'weekday',dayOfYear:'ordinal',isoWeek:'weekNumber',isoYear:'weekYear',weeksOfIsoYear:'weeksInWeekYear',daysInMonth:'daysInMonth',daysInYear:'daysInYear',leap:'isInLeapYear',quarter:'quarter'};
    if(['isoWeeks','weekday','startIsoYear','endIsoYear'].includes(op))return;
    return ([y,m,d,k])=>{
      let v=op==='parseISO'?DateTime.fromISO(text(y,m,d),{zone:'utc'}):DateTime.utc(y,m,d);
      if(fields[op])return Number(v[fields[op]]);
      if(op.startsWith('set'))v=v.set(op==='setYear'?{year:y+k}:op==='setMonth'?{month:(k+12)%12+1}:{day:k});
      if(op.startsWith('add'))v=v.plus({[op.slice(3).toLowerCase()]:k});
      if(op.startsWith('start')||op.startsWith('end')){
         let start=op.startsWith('start'),unit=op.slice(start?5:3).toLowerCase();
         v=v[start?'startOf':'endOf'](unit==='iso'?'week':unit)
      }
      return v.isValid?v.year*10000+v.month*100+v.day:null
    }
 }
 let lib=loadModule(entry),key=op,extra=[];
 if(pkg==='simple-statistics')key=({stdev:'standardDeviation',sampleStdev:'sampleStandardDeviation',mad:'medianAbsoluteDeviation',rms:'rootMeanSquare'})[op]||op;
 if(pkg==='jstat'){
   lib=lib.jStat||lib;
   if(op==='sampleVariance'||op==='sampleStdev'){key=op==='sampleVariance'?'variance':'stdev';extra=[true]}
 }
 if(pkg==='d3-array'){
    if(['variance','stdev'].includes(op))return;
    key=({sampleVariance:'variance',sampleStdev:'deviation'})[op]||op
 }
 if(pkg==='stats-lite')key=({stdev:'stdev',sampleStdev:'sampleStdev'})[op]||op;
 if(typeof lib[key]!=='function')return;
 return x=>lib[key](x.slice(),...extra)
}
function invoke(pkg,entry,major,ops,inputs){
 if(new Date(0).getTimezoneOffset()!==0)throw Error('UTC required');
 let out={};
 for(const op of ops){
    let f;try{f=evaluator(pkg,entry,op,major)}catch(e){continue}
    if(!f)continue;
    const a=inputs.map(x=>{try{let y=f(x);return Number.isFinite(y)?y:null}catch(e){return null}});
    if(a.some(x=>x!==null))out[op]=a
 }
 return JSON.stringify(out)
}
