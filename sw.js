const CACHE='arise-shell-5e60ec1b99c588';
const FILES=["index.html","manifest.json","favicon.svg","icon-192.png","icon-512.png","apple-touch-icon.png","assets/firebase-f4AVBQZ3.js","assets/index-jyVA5rZG.css","assets/index-rBpltdGB.js","assets/index.esm-Dcr9_NPL.js"];
const urlFor=file=>new URL(file,self.registration.scope).href;
const ALLOWED=new Set(FILES.map(urlFor));
self.addEventListener('install',event=>event.waitUntil(caches.open(CACHE).then(cache=>cache.addAll(FILES.map(file=>new Request(urlFor(file),{cache:'reload'}))))));
self.addEventListener('activate',event=>event.waitUntil((async()=>{for(const key of await caches.keys())if(key.startsWith('arise-shell-')&&key!==CACHE)await caches.delete(key);await self.clients.claim();})()));
self.addEventListener('message',event=>{if(event.data?.type==='ACTIVATE_UPDATE')self.skipWaiting();});
self.addEventListener('fetch',event=>{
 if(event.request.method!=='GET')return;
 const url=new URL(event.request.url);
 if(url.origin!==self.location.origin)return;
 const scope=new URL(self.registration.scope).pathname;
 if(event.request.mode==='navigate'&&(url.pathname===scope||url.pathname===scope+'index.html')){
  event.respondWith(caches.open(CACHE).then(async cache=>(await cache.match(urlFor('index.html')))||fetch(event.request)));return;
 }
 // Match the same-origin public shell by its precached URL, even on hosts that vary by Origin.
 if(!ALLOWED.has(url.href))return;
 event.respondWith(caches.open(CACHE).then(async cache=>(await cache.match(url.href))||fetch(event.request)));
});