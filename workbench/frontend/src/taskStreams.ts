// Each task owns its own fetch lifecycle. Selection is just a view on this cache.
// The API returns the full persisted model-event history, so a reconnect catches
// up without depending on which task was displayed while events were written.
export function createTaskStreams<T extends {id:string; live?:boolean}>(
 load:(id:string)=>Promise<T>, publish:(snapshot:T)=>void,
 onError:(id:string,error:unknown)=>void, interval=1000
){
 type Stream={timer?:ReturnType<typeof setTimeout>; request?:Promise<void>; again?:boolean};
 const streams=new Map<string,Stream>();
 let selected:string|null=null;
 let live=new Set<string>();
 const observedLive=new Set<string>();
 let suspended=false;
 const wanted=(id:string)=>id===selected||live.has(id)||observedLive.has(id);
 function tick(id:string,stream:Stream):Promise<void>{
  if(stream.request)return stream.request;
  if(stream.timer){clearTimeout(stream.timer);stream.timer=undefined}
  // A superseded stream cannot commit a delayed response after being detached.
  stream.request=Promise.resolve().then(()=>load(id)).then(snapshot=>{
   if(streams.get(id)!==stream)return;
   if(snapshot.id!==id)throw new Error('Unexpected task snapshot identity');
   if(snapshot.live)observedLive.add(id);else observedLive.delete(id);
   publish(snapshot);
  }).catch(error=>{if(streams.get(id)===stream)onError(id,error)}).finally(()=>{
   stream.request=undefined;
   if(streams.get(id)!==stream||suspended)return;
   if(!wanted(id)){streams.delete(id);return}
   if(stream.again){stream.again=false;void tick(id,stream)}
   else stream.timer=setTimeout(()=>void tick(id,stream),interval);
  });
  return stream.request;
 }
 function get(id:string){let stream=streams.get(id);if(!stream){stream={};streams.set(id,stream)}return stream}
 function reconcile(){
  for(const [id,stream] of streams)if(!wanted(id)){if(stream.timer)clearTimeout(stream.timer);streams.delete(id)}
  if(suspended)return;
  const ids=new Set([...live,...observedLive]);if(selected)ids.add(selected);
  for(const id of ids)if(!streams.has(id))void tick(id,get(id));
 }
 return {
  select(id:string|null){selected=id;reconcile()},
  setLive(ids:Iterable<string>){live=new Set(ids);reconcile()},
  refresh(id:string){
   if(suspended||!wanted(id))return Promise.resolve();
   const stream=get(id);
   if(!stream.request)return tick(id,stream);
   stream.again=true;return stream.request.then(()=>stream.request);
  },
  start(){suspended=false;reconcile()},
  stop(){suspended=true;for(const stream of streams.values())if(stream.timer)clearTimeout(stream.timer);streams.clear()}
 };
}
