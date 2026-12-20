(function(name,mods,main,pairs){
 const cache=Object.create(null); const root={};
 function load(n){
    n=n.replace(/^\.\//,"").replace(/\.js$/,"");
    if(!Object.hasOwnProperty.call(mods,n))throw Error('no module '+n);
    if(cache[n])return cache[n].exports;
    const m=cache[n]={exports:{}};
    const base=n.includes('/')?n.slice(0,n.lastIndexOf('/')+1):'';
    let f=new Function("module","exports","require","global","self","window",mods[n]+
      "\n;return typeof jsonpatch !== 'undefined'?jsonpatch:null");
    const local=f.call(root,m,m.exports,p=>load(p.startsWith('./')?base+p.slice(2):p),root,root,root);
    return local||m.exports;
 }
 const mod=load(main);
 const api=[mod,root.jsonpatch,root.rfc6902,root.jiff].find(a=>a&&(a.compare||a.createPatch||a.diff));
 if(!api)throw Error('no generator');
 const copy=x=>JSON.parse(JSON.stringify(x));
 function test([a,b]){
    let q,j;
    try{
      if(name==='fast-json-patch')q=api.compare(copy(a),copy(b));
      else if(name==='rfc6902')q=api.createPatch(copy(a),copy(b));
      else q=api.diff(copy(a),copy(b));
      if(!Array.isArray(q))return null;
      j=copy(q);
    }catch(e){return null;}
    try{
      let x=copy(a);
      if(name==='jiff')x=api.patch(copy(q),x);
      else if(name==='rfc6902')api.applyPatch(x,copy(q));
      else if(api.applyPatch)x=api.applyPatch(x,copy(q)).newDocument;
      else api.apply(x,copy(q));
      return [j,[x]];
    }catch(e){return [j,[]];}
 }
 const t=test([{x:1},{x:2}]);
 if(!t||!t[0].length||!t[0][0].op)throw Error("control");
 if(t[1].length&&t[1][0].x!==2)throw Error("control replay");
 return JSON.stringify(pairs.map(test));
})
