import {useId,useState,useRef,useLayoutEffect} from "react";
import {createPortal} from "react-dom";
import {Check,ChevronsUpDown} from "lucide-react";

type Props={flags?:boolean;label:string; options:[string,string][]; value?:string|number; name?:string; change?:(v:string)=>void};

export default function Dropdown({flags,label,options,value,name,change}:Props){
 const id=useId(), trigger=useRef<HTMLButtonElement>(null), popup=useRef<HTMLDivElement>(null);
 const [local,setLocal]=useState(options[0]?.[0]);
 const chosen=Math.max(0,options.findIndex(([v])=>v===String(value??local)));
 const [active,highlight]=useState(-1);
 const open=active>=0;
 const close=()=>highlight(-1);
 function commit(i:number){
   setLocal(options[i][0]);close();trigger.current?.focus({preventScroll:true});change?.(options[i][0]);
 }
 useLayoutEffect(()=>{
   if(!open)return;
   const box=popup.current!, button=trigger.current!;
   function place(){
     const r=button.getBoundingClientRect(), below=innerHeight-r.bottom-14;
     const up=below<Math.min(260,box.scrollHeight)&&r.top>below;
     box.style.minWidth=Math.max(148,r.width)+'px';
     box.style.maxHeight=Math.min(260,up?r.top-14:below)+'px';
     box.style.left=Math.max(8,Math.min(innerWidth-box.offsetWidth-8,r.right-box.offsetWidth))+'px';
     box.style.top=(up?r.top-box.offsetHeight-5:r.bottom+5)+'px';
   }
   place();
   function outside(e:Event){
     if(!box.contains(e.target as Node)&&!button.contains(e.target as Node))close();
   }
   document.addEventListener('pointerdown',outside,true);
   document.addEventListener('scroll',outside,true);
   window.addEventListener('resize',close);
   return ()=>{
     document.removeEventListener('pointerdown',outside,true);
     document.removeEventListener('scroll',outside,true);
     window.removeEventListener('resize',close);
   };
 },[open]);
 useLayoutEffect(()=>{
   const box=popup.current, el=box?.children[active] as HTMLElement;
   if(box&&el){
     if(el.offsetTop<box.scrollTop)box.scrollTop=el.offsetTop;
     if(el.offsetTop+el.offsetHeight>box.scrollTop+box.clientHeight)box.scrollTop=el.offsetTop+el.offsetHeight-box.clientHeight;
   }
 },[active]);
 const icon=(v:string)=>flags?<svg className="flag" aria-hidden="true" viewBox="0 0 30 18">
   <rect width="30" height="18" fill="white"/>
   {v==="it"?<><path fill="#008C45" d="M0 0h10v18H0z"/><path fill="#CD212A" d="M20 0h10v18H20z"/></>:<>
    <rect width="30" height="18" fill="#012169"/>
    <path stroke="white" strokeWidth="4" d="M0 0L30 18M0 18L30 0"/>
    <path stroke="#c8102e" strokeWidth="1.5" d="M0 0L30 18M0 18L30 0"/>
    <path stroke="white" strokeWidth="6" d="M15 0V18M0 9H30"/>
    <path stroke="#c8102e" strokeWidth="3.5" d="M15 0V18M0 9H30"/>
   </>}
 </svg>:null;
 return <>
 {name&&<input type="hidden" name={name} value={options[chosen][0]}/>}
 <button className="combo" type="button" role="combobox" aria-label={label} ref={trigger}
 aria-expanded={open} aria-controls={open?id:undefined} aria-activedescendant={open?id+'-'+active:undefined}
 onBlur={close} onClick={e=>{e.currentTarget.focus({preventScroll:true});highlight(open?-1:chosen)}}
 onKeyDown={e=>{
   const k=e.key;
   if(k==='Tab'){close();return}
   if(e.ctrlKey||e.metaKey||e.altKey)return;
   if(k==='Escape'&&open)close();
   else if(k==='Enter'||k===' ')open?commit(active):highlight(chosen);
   else if(k==='ArrowDown'||k==='ArrowUp')highlight(open?Math.max(0,Math.min(options.length-1,active+(k==='ArrowDown'?1:-1))):chosen);
   else if(k==='Home'||k==='End')highlight(k==='Home'?0:options.length-1);
   else if(k.length===1){
     const i=options.findIndex(([,t])=>t.toLowerCase().startsWith(k.toLowerCase()));
     if(i>=0)highlight(i);
   }else return;
   e.preventDefault();e.stopPropagation();
 }}><span>{icon(options[chosen][0])}{options[chosen][1]}</span><ChevronsUpDown/></button>
 {open&&createPortal(<div id={id} role="listbox" aria-label={label} className="comboList" ref={popup} onMouseDown={e=>e.preventDefault()}>
 {options.map(([v,t],i)=><div key={v} role="option" id={id+'-'+i} aria-selected={chosen===i} data-active={active===i}
 onClick={e=>{e.preventDefault();commit(i)}}><span>{icon(v)}{t}</span>{chosen===i&&<Check/>}</div>)}
 </div>,trigger.current!.closest('dialog,main')!)}
 </>
}
