'use strict';
const window=globalThis,self=globalThis,noop=()=>{},console={log:noop,warn:noop,error:noop};
function execute(pkg,code,inputs){
  const m={exports:{}};
  new Function('module','exports',code).call(globalThis,m,m.exports);
  let L=m.exports;
  if(pkg==='xdate'&&typeof L!=='function')L=globalThis.XDate;
  function stamp(y,m,d){return (y*100+m)*100+d}
  function native(y,m,d){const z=new Date(0);z.setUTCFullYear(y,m-1,d);return z}
  function iso(y,m,d){return String(y).padStart(4,'0')+'-'+String(m).padStart(2,'0')+'-'+String(d).padStart(2,'0')}
  function collect([y,m,d,k]){
    let row={};
    function put(n,f){try{let a=f();if(Number.isFinite(a))row[n]=a}catch(e){}}
    function shift(n,fn){
      try{let [a,b,c]=fn();if(![a,b,c].every(Number.isFinite))return;
      row[n]=stamp(a,b,c);row[n+'.year']=a;row[n+'.month']=b;row[n+'.day']=c}catch(e){}
    }
    function dt(z){return [z.getUTCFullYear(),z.getUTCMonth()+1,z.getUTCDate()]}
    function fromj(z){return [z.year(),z.monthValue(),z.dayOfMonth()]}
    if(pkg.includes('js-joda')){
      let z=L.LocalDate.of(y,m,d);
      put('year',()=>z.year());put('month',()=>z.monthValue());put('day',()=>z.dayOfMonth());
      put('isoDay',()=>z.dayOfWeek().value());put('dayOfYear',()=>z.dayOfYear());
      put('isoWeek',()=>z.isoWeekOfWeekyear());put('isoYear',()=>z.isoWeekyear());
      put('leap',()=>+z.isLeapYear());put('daysInMonth',()=>z.lengthOfMonth());
      put('parseISO',()=>stamp(...fromj(L.LocalDate.parse(iso(y,m,d)))));
      for(let s of ['Days','Months','Years'])shift('add'+s,()=>fromj(z['plus'+s](k)));
    }else if(pkg==='date-and-time'){
      for(let s of ['Days','Months','Years'])shift('add'+s,()=>dt(L['add'+s](native(y,m,d),k)));
      put('parseISO',()=>stamp(...dt(L.parse(iso(y,m,d),'YYYY-MM-DD',true))));
    }else if(pkg==='fecha'){
      put('parseISO',()=>stamp(...dt(L.parse(iso(y,m,d),'YYYY-MM-DD'))));
    }else if(pkg==='xdate'){
      let z=new L(native(y,m,d),true);
      put('year',()=>z.getFullYear());put('month',()=>z.getMonth()+1);put('day',()=>z.getDate());
      put('isoWeek',()=>z.getWeek());
      put('parseISO',()=>stamp(...dt(new L(iso(y,m,d),true))));
      for(let s of ['Days','Months','Years'])shift('add'+s,()=>dt(z.clone()['add'+s](k,true)));
    }
    return row
  }
  if(new Date(0).getTimezoneOffset()!==0)throw Error('UTC');
  return JSON.stringify(inputs.map(collect))
}
