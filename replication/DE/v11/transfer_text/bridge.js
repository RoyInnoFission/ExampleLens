(function(pk,files,xs) {
  const cache=Object.create(null);
  function load(id) {
    const path=id.replace(/^\.\//,'').replace(/\.(cjs|js)$/,'');
    if (cache[path]) return cache[path].exports;
    if (!(path in files)) throw Error("Missing module "+path);
    const m=cache[path]={exports:{}};
    new Function("module","exports","require",files[path])(m,m.exports,load);
    return m.exports;
  }
  let split;
  if(pk==="unicode-segmenter"){
    const lib=load("grapheme");
    split=x=>Array.from(lib.graphemeSegments(x),a=>a.segment);
  } else {
    const lib=load("index"), instance=new (lib.default||lib)();
    split=x=>instance.splitGraphemes(x);
  }
  function compute(x) {
    const pieces=split(x);
    if (pieces.length===0||pieces.some(p=>typeof p!=='string'||!p)||pieces.join('')!==x) return null;
    if (pieces.some(p=>/[\ud800-\udfff]/u.test(p)))return null;
    return pieces.map(p=>Array.from(p).length).join(",");
  }
  if(compute("abc")!=="1,1,1"||compute("ab\u0301")!=="1,2")throw Error("API validation failed");
  return JSON.stringify(xs.map(x=>{try{return compute(x)}catch(e){return null}}));
})
