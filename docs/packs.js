/* Immutable study dates live in their own cache, independent of app shell upgrades.
   Only public material is downloaded. Answers never enter the sync protocol. */
(function () {
  'use strict'
  const base = new URL('./packs/', location.href).href
  const cacheName = 'study-calendar-v1:' + base
  const bank = new Map(), saved = new Set()
  const DAY = 86400000
  const today = () => new Intl.DateTimeFormat('sv-SE',{timeZone:'Asia/Shanghai'}).format(new Date())
  const shift = (day,n) => new Date(Date.parse(day)+n*DAY).toISOString().slice(0,10)
  const url = day => base+day+'.json'
  let cache, working, loaded=false, lastCheck=0, error='', asOf='', lastDay=''
  const listeners = new Set()
  function report(){
    for(const subscriber of listeners){
      try{subscriber()}catch(e){console.error('Study view',e)}
    }
  }
  function valid(p,d){
    return p?.schema===1 && p.date===d && p.articles?.length===3 &&
      p.questions?.length===40 && p.listening?.length===4 && p.speaking?.p1?.length>=8 &&
      p.writing?.rows?.length>0 && p.units?.length===5 && Array.isArray(p.context)
  }
  function upcoming(){
    const t=today()
    return Array.from({length:15},(_,i)=>shift(t,i))
  }
  function status(){
    const days=upcoming(), gap=days.findIndex(d=>!saved.has(d))
    return {days, loaded, busy:!!working, asOf, error, storage:!!cache,
      count:days.filter(d=>saved.has(d)).length,
      through:gap===0?'':days[gap<0?days.length-1:gap-1]}
  }
  async function get(path){
    const controller=new AbortController()
    const t=setTimeout(()=>controller.abort(),15000)
    try{
      const r=await fetch(path,{cache:'no-store',signal:controller.signal,credentials:'omit'})
      if(!r.ok)throw Error('HTTP '+r.status)
      return await r.arrayBuffer()
    }finally{clearTimeout(t)}
  }
  async function readStored(){
    try{
      cache=await caches.open(cacheName)
      const stored=await cache.keys()
      const first=shift(today(),-30)
      for(const key of stored){
        const d=key.url.slice(base.length,-5)
        if(!key.url.startsWith(base)||!/^\d{4}-\d{2}-\d{2}$/.test(d))continue
        if(d<first){await cache.delete(key);continue}
        try{
          const pack=await (await cache.match(key)).json()
          if(valid(pack,d)){bank.set(d,pack);saved.add(d)}
        }catch{}
      }
    }catch{cache=null}
    loaded=true
    report()
  }
  async function obtain(item){
    const d=item.date
    if(saved.has(d))return
    const raw=await get(url(d)+'?id='+item.sha256.slice(0,16))
    const digest=await crypto.subtle.digest('SHA-256',raw)
    if(Array.from(new Uint8Array(digest),x=>x.toString(16).padStart(2,'0')).join('')!==item.sha256)throw Error('Wrong edition')
    const pack=JSON.parse(new TextDecoder().decode(raw))
    if(!valid(pack,d))throw Error('Incomplete pack')
    bank.set(d,pack)
    if(cache){
      const response=new Response(raw,{headers:{'Content-Type':'application/json'}})
      await cache.put(url(d),response)
      saved.add(d)
    }
  }
  async function refresh(){
    if(!loaded)await readStored()
    lastDay=today()
    if(!navigator.onLine){error='当前离线，正在使用本机内容。';return}
    const raw=await get(base+'manifest.json?t='+Date.now())
    const manifest=JSON.parse(new TextDecoder().decode(raw))
    if(manifest.schema!==1||!Array.isArray(manifest.days))throw Error('Invalid calendar')
    const cutoff=shift(today(),-14)
    const needed=manifest.days.filter(x=>/^\d{4}-\d\d-\d\d$/.test(x.date)&&/^[a-f0-9]{64}$/.test(x.sha256)
       &&x.date>=cutoff&&x.date<=shift(today(),16)&&!saved.has(x.date))
    needed.sort((a,b)=>Number(a.date<today())-Number(b.date<today()) || a.date.localeCompare(b.date))
    asOf=manifest.asOf
    let failed=0
    async function run(){
      while(needed.length){
        const item=needed.shift()
        try{await obtain(item)}catch{failed++}
        if(item.date===today()||saved.size%4===0)report()
      }
    }
    await Promise.all([run(),run(),run()])
    if(!cache)error='当前浏览器无法保存学习包。请用非隐私模式重新打开。'
    else if(failed)error='部分学习包下载失败，已保留可用内容。'
    else if(status().count<15)error='云端尚未补齐未来 14 天，稍后会再次检查。'
    if(cache){
      for(const d of saved)if(d<shift(today(),-30)){
        await cache.delete(url(d));saved.delete(d);bank.delete(d)
      }
    }
  }
  function sync(force=false){
    if(working)return working
    if(!force&&lastDay===today()&&Date.now()-lastCheck<(error?60000:600000))return Promise.resolve()
    error=''
    working=Promise.resolve().then(refresh).catch(()=>{
      error='暂时无法更新，已保留现有学习包。'
    }).finally(()=>{working=null;lastCheck=Date.now();report()})
    report()
    return working
  }
  window.StudyPacks={get:d=>bank.get(d),saved:d=>saved.has(d),status,sync,shift,today,
    subscribe(fn){listeners.add(fn);fn()}}
  window.addEventListener('online',()=>sync(true))
  window.addEventListener('pageshow',()=>sync())
  document.addEventListener('visibilitychange',()=>{if(!document.hidden)sync()})
  setInterval(()=>{if(!document.hidden)sync()},60000)
  sync()
})()
