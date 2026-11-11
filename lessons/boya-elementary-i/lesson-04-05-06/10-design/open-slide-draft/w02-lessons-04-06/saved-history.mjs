import fs from 'node:fs/promises';
import path from 'node:path';
export function savedHistoryPlugin(workspace) {
  const root=path.join(workspace,'slides'), historyRoot=path.join(workspace,'.saved-history');
  let queue=Promise.resolve();
  const valid=id=>typeof id==='string' && /^[a-z0-9_-]+$/i.test(id);
  async function entry(id) {const realRoot=await fs.realpath(root), file=await fs.realpath(path.join(root,id,'index.tsx'));if(file!==path.join(realRoot,id,'index.tsx'))throw Error('Invalid deck path');return file;}
  async function read(id){try{return JSON.parse(await fs.readFile(path.join(historyRoot,id+'.json'),'utf8'));}catch(e){if(e.code==='ENOENT')return {past:[],future:[]};throw e;}}
  async function write(id,state){await fs.mkdir(historyRoot,{recursive:true});const p=path.join(historyRoot,id+'.json');await fs.writeFile(p+'.tmp',JSON.stringify(state));await fs.rename(p+'.tmp',p);}
  return {name:'vinh-saved-history',enforce:'pre',configureServer(server){
    server.middlewares.use(async(req,res,next)=>{
      const url=new URL(req.url||'/','http://localhost');
      const historyMatch=url.pathname.match(/^\/__saved_history\/([a-z0-9_-]+)\/(undo|redo)$/i);
      let id;
      if(historyMatch) id=historyMatch[1];
      else if(/^\/__slides\//.test(url.pathname)) id=url.pathname.split('/')[2];
      else if(/^\/(__edit|__vinh_delete_element)(\/|$)/.test(url.pathname)){try{id=new URL(req.headers.referer).pathname.match(/^\/s\/([^/]+)/)?.[1];}catch{}}
      if(!valid(id) || !['POST','PUT','PATCH','DELETE'].includes(req.method))return next();
      if(req.headers.origin!==`http://${req.headers.host}` || req.headers['sec-fetch-site']==='cross-site'){res.statusCode=403;return res.end(JSON.stringify({error:'Invalid origin'}));}
      let release;const previous=queue;queue=new Promise(r=>release=r);await previous;
      const end=res.end.bind(res);
      try {
        const file=await entry(id), before=await fs.readFile(file,'utf8');
        if(historyMatch){
          const state=await read(id), undo=historyMatch[2]==='undo', from=undo?state.past:state.future,to=undo?state.future:state.past;
          const change=from.at(-1);if(!change)throw Error('No saved change available to '+historyMatch[2]+'.');
          if(before!==(undo?change.after:change.before))throw Error('The deck changed outside this history. Nothing was overwritten.');
          const target=undo?change.before:change.after;
          await fs.writeFile(file,target,'utf8');from.pop();to.push(change);await write(id,state);
          res.setHeader('Content-Type','application/json');end(JSON.stringify({ok:true}));release();return;
        }
        await fs.mkdir(historyRoot,{recursive:true});
        await fs.writeFile(path.join(historyRoot,id+'-prechange.tsx'),before,'utf8');
        let ended=false;
        res.end=function(...args){if(ended)return res;ended=true;(async()=>{
          try{const after=await fs.readFile(file,'utf8');if(before!==after){const state=await read(id);state.past.push({before,after});state.future=[];await write(id,state);}}
          catch(e){console.error('Saved history failed:',e);}
          finally{end(...args);release();}
        })();return res;};
        res.once('close',()=>{if(!ended)release();});next();
      }catch(e){res.statusCode=409;res.setHeader('Content-Type','application/json');end(JSON.stringify({error:e.message}));release();}
    });
  },transform(code,id){
    if(!id.replaceAll('\\','/').split('?')[0].endsWith('/src/app/components/inspector/inspector-panel.tsx'))return null;
    const marker='            <Button\n              variant="ghost"\n              size="icon-sm"';
    if(!code.includes(marker))throw Error('OpenSlide changed: saved undo integration cannot be installed.');
    const buttons=['undo','redo'].map(action=>`<button type="button" className="text-xs px-1" disabled={pendingCount > 0 || Boolean(inlineEdit)} title="${action} last saved change" onClick={async()=>{const response=await fetch('/__saved_history/'+encodeURIComponent(slideId)+'/${action}',{method:'POST'});const result=await response.json();if(!response.ok){window.alert(result.error);return;}window.location.reload();}}>${action==='undo'?'Undo saved':'Redo saved'}</button>`).join('');
    // Visible when an object is selected; unsaved edits retain OpenSlide's normal Undo.
    return {code:code.replace(marker,buttons+marker),map:null};
  }};
}
