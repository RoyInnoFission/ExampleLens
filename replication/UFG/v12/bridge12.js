(function(name,version,source,groups){
 const m={exports:{}},root={};
 const load=new Function("module","exports","window","self","global",source+
   "\n;return [module.exports,typeof YAML!=='undefined'?YAML:null,typeof LZString!=='undefined'?LZString:null,typeof Fraction!=='undefined'?Fraction:null];");
 const libs=load.call(root,m,m.exports,root,root,root);
 let lib=libs.find(x=>x&&(typeof x==="function"||Object.keys(x).length))||root.YAML||root.jsyaml||root.LZString;
 if(!lib)throw Error("missing export");
 const out={};
 function apply(op,group,fn,anchor,expected){
   let control;
   try{control=fn(anchor)}catch(e){out[op]={error:'control raised'};return;}
   if(JSON.stringify(control)!==JSON.stringify(expected)){out[op]={error:'control mismatch'};return;}
   const values=groups[group].map(z=>{try{const y=fn(z);return y===undefined?{status:'undefined'}:y;}catch(e){return {status:'threw'};}});
   out[op]={group,values};
 }
 if(name==='earcut'){
   const fn=typeof lib==='function'?lib:lib.default;
   function mesh(z){
     const pts=z.flat();
     if(version.startsWith('1.')){
       const result=fn(z);
       return result.map(a=>pts.findIndex(p=>p[0]===a[0]&&p[1]===a[1]));
     }
     let ix=0;
     return fn(pts.flat(),z.slice(0,-1).map(r=>ix+=r.length),2);
   }
   const ans=mesh([[[0,0],[5,0],[0,5]]]);
   if(ans.slice().sort().join(',')!=='0,1,2')throw Error('mesh control');
   apply('mesh','mesh',mesh,[[[0,0],[5,0],[0,5]]],ans);
 }
 if(name==='diff'||name==='fast-diff'){
   apply('diff','diff',z=>{
     let a='',b='';
     if(name==='diff'){
       for(const h of lib.diffChars(z[0],z[1])){if(!h.added)a+=h.value;if(!h.removed)b+=h.value;}
     }else{
       for(const h of lib(z[0],z[1])){if(h[0]!==1)a+=h[1];if(h[0]!==-1)b+=h[1];}
     }
     return [a,b];
   },['abc','adc'],['abc','adc']);
   if(name==='diff')apply('patch','patch',z=>{
     const patch=lib.createPatch('sample.txt',z[0],z[1]);
     return [z[0],lib.applyPatch(z[0],patch)];
   },['a\n','b\n'],['a\n','b\n']);
 }
 if(name==='js-yaml'||name==='yamljs'){
   const yaml=root.YAML||lib;
   apply('yaml','yaml',s=>{
     const y=name==='yamljs'?yaml.parse(yaml.stringify(s)):yaml.load(yaml.dump(s));
     return typeof y==='string'?y:{status:'type',kind:y===null?'null':typeof y};
   },'example','example');
 }
 if(name==='lz-string'){
   for(const suffix of ['','UTF16','Base64','EncodedURIComponent']){
     const a=suffix?'compressTo'+suffix:'compress',b=suffix?'decompressFrom'+suffix:'decompress';
     apply(a,'compress',x=>lib[b](lib[a](x)),'example','example');
   }
 }
 if(name==='fraction.js'){
   const F=typeof lib==='function'?lib:lib.Fraction||lib.default;
   for(const op of ['add','sub','mul','div','pow','gcd','lcm']){
     const fn=([a,b,c,d])=>{
       const x=new F(a,b),y=op==='pow'?c:new F(c,d);
       const f=x[op](y);
       if(!f||f.n===undefined||f.d===undefined)throw Error('unsupported');
       return [String(f.s===undefined?1:f.s),String(f.n),String(f.d)];
     };
     let a;
     try{a=fn([3,1,2,1]);}catch(e){out[op]={error:'missing'};continue;}
     if(Number(a[0])*Number(a[1])/Number(a[2])!==({add:5,sub:1,mul:6,div:1.5,pow:9,gcd:1,lcm:6})[op]){out[op]={error:'control mismatch'};continue;}
     apply(op,'math-'+op,fn,[3,1,2,1],a);
   }
 }
 return JSON.stringify(out);
})
