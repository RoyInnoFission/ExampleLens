// Receives the hash-verified source closure as text. No npm install or project build.
const vm = require("node:vm"), fs=require("node:fs"), path=require("node:path").posix
const {sources,inputs,entry,key}=JSON.parse(fs.readFileSync(0,"utf8"))
const context=vm.createContext({}, {codeGeneration:{strings:false,wasm:false}})
const modules=new Map()
function make(name){
  if(!modules.has(name)){
    if(!Object.hasOwn(sources,name)) throw Error("Missing module "+name)
    modules.set(name,new vm.SourceTextModule(sources[name],{context,identifier:name}))
  }
  return modules.get(name)
}
async function esm(name){
  const mod=make(name)
  if(mod.status==='unlinked')await mod.link((id,src)=>{
    if(!id.startsWith('.'))throw Error("Unexpected dependency "+id)
    return make(path.join(path.dirname(src.identifier),id.endsWith('.js')?id:id+'.js'))
  })
  if(mod.status==='linked')await mod.evaluate({timeout:2500})
  return mod.namespace
}
async function run(){
  if(entry.includes('/')){
    const m=await esm(entry)
    context.fn=key==='rank'?m.quantileIndex:m.default
    if(key==='drop')context.drop=(await esm('source/dropLast.js')).default
    if(typeof context.fn!=='function')throw Error('no exported function')
  }else{
    new vm.Script(sources[entry],{filename:entry}).runInContext(context,{timeout:2500})
    if(typeof context._!=='function')throw Error('no library')
  }
  const calls={
    permute:'(fn(x),x)', overflow:'fn(x,0.25)', weighted:'fn(x,x.map(()=>1))',
    choose:'fn(x,0)',minimum:'fn(x)',quantiles:'fn(x,[.75,0,.1,.95,.2])',
    quartiles:'fn(x,[.25,.5,.75])', rank:'fn(x,.5)',
    threshold:'fn().thresholds([0,1,2,3])(x).length',
    histogram:'fn()(x.values()).reduce((a,b)=>a+b.length,0)',
    assoc:'fn(-2,8,x)',drop:'fn([],drop(0),x)',index:'_.indexOf(x,NaN,1)',
    unique:"_.uniq(x.map(v=>({v})),true,'v').map(z=>z.v)",
    slice:'_(x).filter().slice(1,3).value()'
  }
  const script=new vm.Script('(()=>{const x=JSON.parse(raw).map(v=>v===null?NaN:v);return JSON.stringify(['+
       calls[key]+'],(_,v)=>typeof v==="number"&&!Number.isFinite(v)?String(v):v)})()')
  const out=[]
  for(const x of inputs){
    context.raw=JSON.stringify(x)
    try{out.push(['ok',JSON.parse(script.runInContext(context,{timeout:1000}))[0]])}
    catch(e){out.push([e.code==='ERR_SCRIPT_EXECUTION_TIMEOUT'?'limit':'exception',e.name])}
  }
  process.stdout.write(JSON.stringify(out))
}
run().catch(e=>{console.error(e);process.exit(1)})
