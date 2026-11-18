import {Struct,Atom,Bond,Vec2,MolSerializer} from 'ketcher-core';
import type {Drawing} from './DrawingTypes';

export const nativeRadical=(r:number)=>r===1?2:r===2?3:0;
const serializer=new MolSerializer();

export function drawingToStruct(d:Drawing){
 if(d.molfile){
  const s=serializer.deserialize(d.molfile);
  [...s.atoms.values()].forEach((a,i)=>{
   if(a.isotope===0)a.isotope=null;
   // RDKit encodes mapped wildcard ports as R with an atom map and explicit
   // valence. Those are display artefacts: the document supplies the port ID
   // and connections independently of the molfile's reaction-map field.
   if(d.atoms[i]?.element==='*'){
    if(!['*','R','R#'].includes(a.label))throw Error('The editor structure and atom records differ');
    a.label='*';a.pseudo='*';a.alias=null;a.rglabel=null;
    a.aam=0;a.explicitValence=-1;
   }
  });
  return s;
 }
 const lengths=d.bonds.map(b=>{const a=d.atoms.find(a=>a.id===b.a),c=d.atoms.find(a=>a.id===b.b);return a&&c?Math.hypot(a.x-c.x,a.y-c.y):0}).filter(n=>n>0).sort((a,b)=>a-b);
 const scale=lengths.length?lengths[Math.floor(lengths.length/2)]:40;
 const cx=d.atoms.length?d.atoms.reduce((n,a)=>n+a.x,0)/d.atoms.length:450,cy=d.atoms.length?d.atoms.reduce((n,a)=>n+a.y,0)/d.atoms.length:250;
 const s=new Struct(),ids=new Map<string,number>();
 for(const a of d.atoms)ids.set(a.id,s.atoms.add(new Atom({label:a.element,pp:new Vec2((a.x-cx)/scale,(cy-a.y)/scale),charge:a.charge||0,radical:nativeRadical(a.radical||0),isotope:a.isotope||null,implicitHCount:a.hydrogen_mode==='manual'?(a.hydrogens||0):null})));
 for(const b of d.bonds)s.bonds.add(new Bond({begin:ids.get(b.a)!,end:ids.get(b.b)!,type:b.order===1.5?4:b.order}));
 return s;
}
