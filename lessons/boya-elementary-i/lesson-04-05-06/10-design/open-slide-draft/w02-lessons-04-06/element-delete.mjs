import { parse } from '@babel/parser';
import fs from 'node:fs/promises';
import path from 'node:path';

export function removeIndependentElement(source, line, column, tag) {
  const ast=parse(source,{sourceType:'module',plugins:['typescript','jsx']});
  const exp=ast.program.body.find(n=>n.type==='ExportDefaultDeclaration')?.declaration;
  if (exp?.type!=='ArrayExpression') throw new Error('Unsupported page list.');
  let hit=null, parents=[];
  function walk(node, chain=[]) {
    if (!node || typeof node!=='object') return;
    if (node.type==='JSXElement' && node.loc?.start.line===line && node.loc?.start.column===column) {hit=node;parents=chain;}
    for(const [k,v] of Object.entries(node)) if(!['loc','start','end','extra','comments','tokens'].includes(k)) { if(Array.isArray(v)) v.forEach(x=>walk(x,[...chain,node])); else if(v && typeof v==='object') walk(v,[...chain,node]); }
  }
  walk(ast.program);
  if(!hit || hit.openingElement.name?.type!=='JSXIdentifier' || hit.openingElement.name.name!==tag) throw new Error('The selection has changed; reload and select it again.');
  if(parents.at(-1)?.type!=='JSXElement') throw new Error('Only individual elements inside a slide can be deleted.');
  const fn=[...parents].reverse().find(n=>n.type==='FunctionDeclaration');
  if(!fn?.id || parents.slice(parents.indexOf(fn)+1).some(n=>['JSXExpressionContainer','ArrowFunctionExpression','FunctionExpression'].includes(n.type))) throw new Error('This element is generated or shared and cannot be safely deleted here.');
  if(exp.elements.filter(n=>n?.type==='Identifier' && n.name===fn.id.name).length!==1) throw new Error('This page is shared; duplicate it independently first.');
  const children = hit.children.filter(n => n.type === 'JSXElement');
  if (children.some(n => !['span','b','strong','em','i','br'].includes(n.openingElement.name?.name))) throw new Error('This is a group. Select the individual text, image or shape inside it.');
  const style = hit.openingElement.attributes.find(n => n.type === 'JSXAttribute' && n.name.name === 'style');
  if (style) {
    const value = style.value?.expression;
    if (value?.type !== 'ObjectExpression') throw new Error('This element uses a shared style and cannot be removed safely.');
    const at = value.end - 1;
    return source.slice(0,at) + (value.properties.length && !source.slice(value.start + 1, at).trimEnd().endsWith(',') ? ',' : '') + "visibility:'hidden',pointerEvents:'none'" + source.slice(at);
  }
  const at = hit.openingElement.name.end;
  return source.slice(0,at) + ' style={{visibility:"hidden",pointerEvents:"none"}}' + source.slice(at);
}
export function elementDeletePlugin(workspace) {
  return {name:'vinh-element-delete',enforce:'pre',configureServer(server) {
    server.middlewares.use('/__vinh_delete_element',async(req,res)=>{
      const send=(status,value)=>{res.statusCode=status;res.setHeader('Content-Type','application/json');res.end(JSON.stringify(value));};
      try {
        if(req.method!=='POST' || !req.headers.origin || req.headers.origin!==`http://${req.headers.host}` || req.headers['sec-fetch-site']==='cross-site' || !req.headers['content-type']?.startsWith('application/json')) return send(403,{error:'Invalid request'});
        let chunks='', size=0; for await(const c of req){size+=c.length;if(size>8192)return send(413,{error:'Request too large'});chunks+=c;}
        const {slideId,line,column,tag,validateOnly}=JSON.parse(chunks);
        if(validateOnly !== true) return send(409,{error:"Reload OpenSlide to use buffered deletion."});
        if(!/^[a-z0-9_-]+$/i.test(slideId) || !Number.isInteger(line) || !Number.isInteger(column) || !/^[a-z][a-z0-9-]*$/.test(tag)) return send(400,{error:'Invalid selection'});
        const root=await fs.realpath(path.join(workspace,'slides')); const entry=await fs.realpath(path.join(root,slideId,'index.tsx'));
        if(entry!==path.join(root,slideId,'index.tsx')) return send(400,{error:'Invalid deck path'});
        const source=await fs.readFile(entry,'utf8'); const updated=removeIndependentElement(source,line,column,tag);
        send(200,{ok:true});
      } catch(e){send(422,{error:e.message||'Could not delete element'});}
    });
  },transform(code,id){
    if(!id.replaceAll('\\','/').split('?')[0].endsWith('/src/app/components/inspector/inspector-panel.tsx'))return null;
    const marker='              <TabsList\n                className="relative isolate shrink-0 rounded-lg group-data-[orientation=horizontal]/tabs:h-8"';
    if(!code.includes(marker)) throw new Error('OpenSlide inspector changed; element deletion integration disabled.');
    const stateMarker='  const tab = multiple';
    if(!code.includes(stateMarker))throw new Error('Inspector changed.');
    const handler=`  const removeSelectedElement = async () => {
      if (!selected || multiple) return;
      if (inlineEdit) { stopInlineEdit(); }
      const response = await fetch('/__vinh_delete_element', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({slideId,line:selected.line,column:selected.column,tag:selected.anchor.tagName.toLowerCase(),validateOnly:true})});
      const result=await response.json(); if(!response.ok){window.alert(result.error);return;}
      bufferOps(selected.line,selected.column,selected.anchor,[{kind:'set-style',key:'visibility',value:'hidden'},{kind:'set-style',key:'pointerEvents',value:'none'}]); setSelected(null);
    };
    useEffect(()=>{const onDelete=(event:KeyboardEvent)=>{if(!['Delete','Backspace'].includes(event.key)||event.metaKey||event.ctrlKey||event.altKey||!selected||multiple||inlineEdit)return;
      if(event.target instanceof Element && event.target.closest('input,textarea,select,[contenteditable="true"],[role="dialog"],[role="menu"]'))return;
      if(!selected.anchor.closest('main'))return; event.preventDefault();event.stopPropagation();void removeSelectedElement();};
      window.addEventListener('keydown',onDelete);return()=>window.removeEventListener('keydown',onDelete);},[selected,multiple,inlineEdit,slideId,bufferOps]);
`;
    const button=`              <button type="button" aria-label="Delete selected element" title="Delete selected element (Delete / Backspace)" className="text-xs text-red-600 px-2" disabled={multiple} onClick={()=>{void removeSelectedElement();}}>Delete</button>\n`;
    return {code:code.replace(stateMarker,handler+stateMarker).replace(marker,button+marker),map:null};
  }};
}
