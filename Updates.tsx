import {translator,type Locale} from "./i18n";
import {useEffect,useState} from "react";
import {invoke,isTauri} from "@tauri-apps/api/core";
export function useChannel(lang:Locale,auto:boolean,toggle:(v:boolean)=>void){
 const tr=translator(lang);
 const [enabled,set]=useState(false),[version,offer]=useState(""),[message,show]=useState("Canale aggiornamenti non configurato"),[busy,wait]=useState(false);
 const check=async(install="")=>{
  wait(true);show(install?"Verifica firma e installazione…":"Verifica in corso…");offer("");
  try{
   const v=await invoke<string>("updates",{status:false,install});
   if(v==="restart")show("Riavvia Lume per completare.");
   else if(v==="off")show("Canale aggiornamenti non configurato");
   else{offer(v);show(v?"Disponibile Lume Player "+v:"Nessuna versione più recente");localStorage.setItem("lastCheck",String(Date.now()))}
  }catch(e){show(String(e))}finally{wait(false)}
 };
 useEffect(()=>{if(isTauri())invoke<string>("updates",{status:true,install:""}).then(v=>{if(v==="on"){set(true);show("Controllo manuale disponibile")}}).catch(e=>show(String(e)))},[]);
 useEffect(()=>{if(!auto||!enabled)return;
 const tick=()=>{if(Date.now()-Number(localStorage.lastCheck||0)>=86400000)void check()};
 tick(); const id=setInterval(tick,3600000);return ()=>clearInterval(id)
 },[auto,enabled]);
 return {version,ui:<><h3>{tr("Aggiornamenti")}</h3><p role="status">{tr(message)}</p>{enabled&&<>
 <button disabled={busy} className="soft" onClick={()=>check()}>{tr("Controlla ora")}</button>
 <label><input type="checkbox" checked={auto} onChange={e=>toggle(e.target.checked)}/>{tr("Controllo giornaliero")}</label>
 {version&&<button className="primary" onClick={()=>check(version)}>{tr("Scarica e installa Lume")} {version}</button>}</>}</>}
}
