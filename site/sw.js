// Bewaart de app zelf, zodat hij ook zonder bereik opent. Weergegevens bewaart de pagina zelf.
const N='hakuba-1',BASIS=['./','icon.svg','manifest.json'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(N).then(c=>c.addAll(BASIS)))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==N).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
const bewaar=async(k,r)=>{if(r.ok||r.type==='opaque')await(await caches.open(N)).put(k,r.clone());return r};
self.addEventListener('fetch',e=>{const q=e.request,u=new URL(q.url);if(q.method!=='GET')return;
 // De pagina: eerst het net, na 4 seconden zonder antwoord de bewaarde versie.
 if(q.mode==='navigate'){const net=fetch('./',{cache:'no-cache'}).then(r=>bewaar('./',r));e.waitUntil(net.catch(()=>{}));
  e.respondWith((async()=>{const oud=await caches.match('./');if(!oud)return net;return Promise.race([net.then(r=>r.ok?r:oud).catch(()=>oud),new Promise(k=>setTimeout(()=>k(oud),4000))])})());return}
 if(/fonts\.(googleapis|gstatic)\.com$/.test(u.hostname)||(u.origin===location.origin&&/\/(icon\.svg|manifest\.json)$/.test(u.pathname)))e.respondWith(caches.match(q).then(r=>r||fetch(q).then(x=>bewaar(q,x))));
});
