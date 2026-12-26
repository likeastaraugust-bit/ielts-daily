// Keep other projects on this GitHub Pages origin and all third-party media untouched.
const ROOT = new URL('./', self.location.href).href;
const PREFIX = 'ielts-daily:' + ROOT + ':';
const VERSION = 'v3-daily';
const CACHE = PREFIX + VERSION;
const HOME = ROOT + 'index.html';
const FILES = ['index.html','speaking.html','packs.js','lessons.js','daily.css','manifest.webmanifest','icon-180.png','icon-192.png','icon-512.png'].map(name=>ROOT+name);
self.addEventListener('install',event=>{
  event.waitUntil((async()=>{
    const cache=await caches.open(CACHE);
    await cache.addAll(FILES.map(url=>new Request(url,{cache:'reload'})));
    await self.skipWaiting();
  })());
});
self.addEventListener('activate',event=>{
  event.waitUntil((async()=>{
    for(const key of await caches.keys()){
      if(key.startsWith(PREFIX)&&key!==CACHE)await caches.delete(key);
    }
    await self.clients.claim();
  })());
});
self.addEventListener('fetch', event=>{
  if(event.request.method!=='GET')return;
  const url=new URL(event.request.url);
  url.search='';url.hash='';
  const target=url.href===ROOT ? HOME : url.href;
  if(!FILES.includes(target))return;
  event.respondWith((async()=>{
    const cache=await caches.open(CACHE);
    const saved=await cache.match(target);
    if(saved)return saved;
    const response=await fetch(event.request);
    if(response.ok&&!response.redirected)await cache.put(target,response.clone());
    return response;
  })());
});
self.addEventListener('message', event=>{
  if(event.data!=='check-offline'||!event.ports[0])return;
  event.waitUntil((async()=>{
    const cache=await caches.open(CACHE);
    event.ports[0].postMessage({ready:(await Promise.all(FILES.map(url=>cache.match(url)))).every(Boolean)});
  })());
});
