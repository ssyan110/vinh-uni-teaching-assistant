export function editorInputFixPlugin() {
 return {name:'vinh-editor-input-fix',enforce:'pre',transform(code,id){
 if(!id.replaceAll('\\','/').split('?')[0].endsWith('/src/app/components/panel/panel-fields.tsx'))return null;
 const start=code.indexOf('export function NumberField('),end=code.indexOf('export function ColorField(',start);
 if(start<0||end<0)throw Error('OpenSlide number fields changed; patch cannot apply.');
 const replacement=`export function NumberField({ value, onChange, min, max, step = 1, suffix, icon, label, className }: { value:number; onChange:(n:number)=>void; min?:number; max?:number; step?:number; suffix?:string; icon?:LucideIcon; label?:string; className?:string }) {
 const [draft,setDraft]=useState(String(value)); const focused=useRef(false);
 useEffect(()=>{if(!focused.current)setDraft(String(value));},[value]);
 const commit=()=>{ const n=Number(draft); if(!draft.trim() || !Number.isFinite(n) || (min!==undefined && n<min) || (max!==undefined && n>max)){setDraft(String(value));return;} if(n!==value)onChange(n);setDraft(String(n)); };
 return <NumberShell icon={icon} suffix={suffix} label={label} className={className}><NumberInput aria-label={label} value={draft} min={min} max={max} step={step} onFocus={()=>{focused.current=true;}} onChange={e=>setDraft(e.target.value)} onBlur={()=>{focused.current=false;commit();}} onKeyDown={e=>{if(e.key==='Enter'){e.preventDefault();e.stopPropagation();e.currentTarget.blur();}if(e.key==='Escape'){e.preventDefault();e.stopPropagation();setDraft(String(value));}}}/></NumberShell>;
}

`;
 return {code:code.slice(0,start)+replacement+code.slice(end),map:null};
 }};
}
