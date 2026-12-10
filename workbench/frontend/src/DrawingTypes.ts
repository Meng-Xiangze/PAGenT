export type DrawAtom={id:string,element:string,x:number,y:number,charge?:number,radical?:number,isotope?:number,hydrogens?:number,hydrogen_mode?:'auto'|'manual'};
export type DrawBond={a:string,b:string,order:number};
export type Drawing={version:'pagent-drawing-v1',name:string,mode:'finite'|'periodic'|'unspecified',atoms:DrawAtom[],bonds:DrawBond[],connections:{a:string,b:string,offset:number[]}[],notes:string,molfile?:string,editor_issue?:string};
export const emptyDrawing=():Drawing=>({version:'pagent-drawing-v1',name:'',mode:'unspecified',atoms:[],bonds:[],connections:[],notes:''});
