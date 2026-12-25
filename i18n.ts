import english from "./en.json";
export type Locale="it"|"en";
export function systemLanguage(tag=navigator.language):Locale {
  return /^it(?:[-_]|$)/i.test(tag)?"it":"en";
}
// Translate interface strings only. Keep document content out of this function.
export function translator(language:Locale){
  return (key:string):string=>{
    if(language==="it") return key==="light"?"Chiaro":key==="dark"?"Scuro":key;
    const dict:Record<string,string>=english;
    const k=key.trim();
    if(Object.hasOwn(dict,k))return key.replace(k,()=>dict[k]);
    if(k.startsWith("Disponibile Lume Player "))return "Lume Player "+k.slice("Disponibile Lume Player ".length)+" available";
    if(k.includes("Documento Lume v1 non valido"))return "Invalid Lume v1 document.";
    return key;
  };
}
