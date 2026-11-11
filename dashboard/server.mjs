#!/usr/bin/env node
// Local-only storage and conservative file discovery for the teaching dashboard.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';

const DASH = path.dirname(fileURLToPath(import.meta.url));
const ROOT = fs.realpathSync(path.resolve(DASH,'..'));
const DATA = path.resolve(process.env.MATERIAL_DASHBOARD_DATA_DIR || path.join(DASH,'data'));
const port = Number(process.env.MATERIAL_DASHBOARD_PORT || 4179);
if(!Number.isInteger(port)||port<1024||port>65535)throw Error('Invalid dashboard port');
if(DATA===ROOT||!DATA.startsWith(ROOT+path.sep))throw Error('Data directory must be inside the project');
fs.mkdirSync(DATA,{recursive:true,mode:0o700});
if(fs.realpathSync(DATA)!==DATA)throw Error('Data directory cannot contain symlinks');
const DATA_FILE=path.join(DATA,'progress.json'),PREV=path.join(DATA,'progress.previous.json');
for(const f of [DATA_FILE,PREV])if(fs.existsSync(f)&&fs.lstatSync(f).isSymbolicLink())throw Error('Data file cannot be a symlink');
const digest=s=>crypto.createHash('sha256').update(s).digest('hex');
const allowedStatus=new Set(['done','draft','found','todo','unknown','na']);
function validState(d){
 const text=(v,max=5000)=>typeof v==='string'&&v.length<=max;
 const id=v=>text(v,120)&&/^[\w-]+$/.test(v);
 if(!d||d.version!==1||!Array.isArray(d.books)||d.books.length>500)return false;
 if(d.schedules!==undefined){if(!Array.isArray(d.schedules)||d.schedules.length>500)return false;const keys=new Set();for(const p of d.schedules){if(!p||![p.term,p.grade,p.book,p.note,p.source].every(x=>typeof x==='string')||!p.term.trim()||p.term.length>80||p.term==='all'||!p.grade.trim()||p.grade.length>30||p.grade==='all'||!p.book.trim()||p.book.length>120||p.note.length>5000||p.source.length>2000||!Array.isArray(p.weeks)||p.weeks.length>100)return false;const key=JSON.stringify([p.term,p.grade,p.book]);if(keys.has(key))return false;keys.add(key);for(const w of p.weeks)if(!Array.isArray(w)||w.length!==3||typeof w[0]!=='string'||w[0].length>100||typeof w[1]!=='string'||!w[1].trim()||w[1].length>2000||!Array.isArray(w[2])||w[2].length>100||w[2].some(n=>!Number.isInteger(n)||n<1||n>999)||new Set(w[2]).size!==w[2].length)return false;}}

 const bids=new Set(), combinations=new Set();
 for(const b of d.books){
  if(!b||!id(b.id)||bids.has(b.id)||!text(b.term,80)||!b.term.trim()||b.term==='all'||!text(b.grade,30)||!b.grade.trim()||b.grade==='all'||!text(b.name,120)||!b.name.trim()||b.name==='all'||!Array.isArray(b.lessons)||b.lessons.length>1000||(b.archived!==undefined&&typeof b.archived!=='boolean')||(b.textbookId!==undefined&&b.textbookId!==''&&!/^[a-z0-9-]{1,80}$/.test(b.textbookId)))return false;
  bids.add(b.id);const combination=JSON.stringify([b.term,b.grade,b.name]);if(combinations.has(combination))return false;combinations.add(combination);const lids=new Set();
  for(const l of b.lessons){
   if(!l||!id(l.id)||lids.has(l.id)||!text(l.title,100)||!l.title.trim()||!l.status||!['slides','online','assessment'].every(k=>allowedStatus.has(l.status[k]))||(l.overall!==undefined&&!['done','draft','todo','unknown','na'].includes(l.overall))||['schedule','next','note','evidence'].some(k=>l[k]!==undefined&&!text(l[k]))||(l.updatedAt!==undefined&&l.updatedAt!==null&&!text(l.updatedAt,100))||(l.archived!==undefined&&typeof l.archived!=='boolean'))return false;
   if(l.lessonNumber!==undefined&&l.lessonNumber!==null&&(!Number.isInteger(l.lessonNumber)||l.lessonNumber<1||l.lessonNumber>999))return false;
   if(l.manualStatus!==undefined&&(!l.manualStatus||typeof l.manualStatus!=='object'||Array.isArray(l.manualStatus)||Object.entries(l.manualStatus).some(([k,v])=>!['slides','online','assessment'].includes(k)||!allowedStatus.has(v))))return false;
   if(l.extras!==undefined&&(!Array.isArray(l.extras)||l.extras.length>30||l.extras.some(x=>!x||!text(x.name,100)||!x.name.trim()||!allowedStatus.has(x.status))))return false;
   lids.add(l.id);
  }
 }
 return true;
}
function readState(){
 if(!fs.existsSync(DATA_FILE))return {revision:null,data:null};
 const raw=fs.readFileSync(DATA_FILE,'utf8');const data=JSON.parse(raw);
 if(!validState(data))throw Error('本地记录格式无效，未覆盖原文件。');
 return {revision:digest(raw),data};
}
function atomicWrite(dest,raw){const tmp=path.join(DATA,`.progress-${crypto.randomUUID()}.tmp`);fs.writeFileSync(tmp,raw,{mode:0o600,flag:'wx'});fs.renameSync(tmp,dest)}
const mime={'.html':'text/html; charset=utf-8','.js':'application/javascript; charset=utf-8','.mjs':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.json':'application/json; charset=utf-8','.md':'text/plain; charset=utf-8','.txt':'text/plain; charset=utf-8','.tsx':'text/plain; charset=utf-8','.pdf':'application/pdf','.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.svg':'image/svg+xml','.csv':'text/csv; charset=utf-8','.docx':'application/vnd.openxmlformats-officedocument.wordprocessingml.document','.pptx':'application/vnd.openxmlformats-officedocument.presentationml.presentation'};
function withinRoot(p){try{const real=fs.realpathSync(p);return real.startsWith(ROOT+path.sep)&&real===p&&fs.statSync(real).isFile()}catch{return false}}
const LESSONS=path.resolve(process.env.MATERIAL_DASHBOARD_LESSONS_DIR||path.join(ROOT,'lessons'));
if(!LESSONS.startsWith(ROOT+path.sep)||!fs.existsSync(LESSONS)||fs.realpathSync(LESSONS)!==LESSONS)throw Error('Lesson directory must be a real project directory');
function textbookIds(){return fs.readdirSync(LESSONS,{withFileTypes:true}).filter(x=>x.isDirectory()&&/^[a-z0-9-]+$/.test(x.name)).map(x=>x.name).sort()}
function enumerate(dir,maxDepth=5){
 const out=[];function walk(d,depth){if(depth>maxDepth||!fs.existsSync(d))return;const ents=fs.readdirSync(d,{withFileTypes:true});for(const e of ents){if(e.isSymbolicLink()||e.name.startsWith('.')||e.name.startsWith('~$'))continue;const p=path.join(d,e.name);if(e.isDirectory()){if(/^(qa.*|node_modules|dist|assets|slides|source|audio|image-assets-draft|exports|prototypes|screenshots)$/i.test(e.name))continue;walk(p,depth+1)}else if(e.isFile()&&/\.(pptx|pdf|docx|md|json|html|tsx|csv)$/i.test(e.name))out.push(p)}}walk(dir,0);return out;
}
function scan(){
 const result={checkedAt:new Date().toISOString(),books:{},scope:'仅扫描项目 lessons/<教材>/lesson-NN 的常见制作目录及已登记的共用 OpenSlide；文件存在不代表批准、完成或发布。'};
 for(const id of textbookIds()){
  const base=path.join(LESSONS,id);const lessonEntries=fs.readdirSync(base,{withFileTypes:true}).filter(e=>e.isDirectory()&&/^lesson-\d\d(?:-\d\d)*$/.test(e.name));const mapped={};
  for(const entry of lessonEntries){
   const nums=entry.name.match(/\d\d/g).map(Number);const rootDir=path.join(base,entry.name,'10-design');
   for(const abs of enumerate(rootDir,6)){
    const rel=path.relative(ROOT,abs).split(path.sep).join('/');const lower=rel.toLowerCase();
    let kind=null;
    if(/\/assessment\//.test(lower)){if(/\/(source|qa[^/]*|audio-original)\//.test(lower))continue;if(/\.(md|json|csv|docx|pdf|html)$/.test(lower))kind='assessment'}
    else if(/\/online\//.test(lower)||/在线预习/.test(rel)){if(/\.(pptx|pdf|html|docx)$/.test(lower))kind='online'}
    else if(/\/support-(draft|materials)\//.test(lower)){if(/\.(docx|pdf|md)$/.test(lower))kind='support'}
    else if(/\/face-to-face[^/]*\//.test(lower)||/\/open-slide-draft\//.test(lower)){if(/\.(pptx|html|tsx)$/.test(lower))kind='slides'}
    if(!kind)continue;
    const stat=fs.statSync(abs),entryData={path:'../'+rel,name:path.basename(abs),modified:stat.mtime.toISOString()};
    for(const num of nums){const key=String(num).padStart(2,'0');mapped[key] ||= {slides:[],online:[],assessment:[],support:[]};mapped[key][kind].push(entryData)}
   }
  }
  // Known current offering: W08 shared content draft is stored outside lessons/.
  if(!process.env.MATERIAL_DASHBOARD_LESSONS_DIR&&id==='boya-elementary-i'){
   const draft=path.join(ROOT,'course','offerings','2026-fall','博雅汉语听说初级起步篇一','10-design','content-draft','w08-l16-l17','实体课内容草稿.md');
   if(withinRoot(draft)){const item={path:'../'+path.relative(ROOT,draft).split(path.sep).join('/'),name:'W08 第16—17课实体课内容草稿',modified:fs.statSync(draft).mtime.toISOString()};for(const n of ['16','17']){mapped[n]||={slides:[],online:[],assessment:[],support:[]};mapped[n].support.push(item)}}
  }
  // Shared OpenSlide workspaces are indexed by deck identity, not parent folder.
  const shared=path.join(LESSONS,'boya-elementary-i','lesson-04-05-06','10-design','open-slide-draft','w02-lessons-04-06','slides');
  if(fs.existsSync(shared))for(const ent of fs.readdirSync(shared,{withFileTypes:true})){
   if(!ent.isDirectory()||!ent.name.startsWith(id+'-lesson-'))continue;
   const suffix=ent.name.slice((id+'-lesson-').length);const match=suffix.match(/^(\d{2}(?:-\d{2})*)(?:-w\d+)?$/);if(!match)continue;
   const abs=path.join(shared,ent.name,'index.tsx');if(!withinRoot(abs))continue;
   for(const num of match[1].split('-')){mapped[num]||={slides:[],online:[],assessment:[],support:[]};mapped[num].slides.push({path:'../'+path.relative(ROOT,abs).split(path.sep).join('/'),name:'共用 OpenSlide 课件源码',modified:fs.statSync(abs).mtime.toISOString()})}
  }
  for(const record of Object.values(mapped))for(const k of Object.keys(record)){const seen=new Set();record[k]=record[k].filter(f=>!seen.has(f.path)&&seen.add(f.path)).sort((a,b)=>b.modified.localeCompare(a.modified)).slice(0,8)}
  result.books[id]=mapped;
 }
 return result;
}
function send(res,status,obj){res.writeHead(status,{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'});res.end(JSON.stringify(obj))}
function localRequest(req){const host=req.headers.host||'';if(!new RegExp(`^(127\\.0\\.0\\.1|localhost):${port}$`).test(host))return false;const origin=req.headers.origin;if(origin&&origin!==`http://127.0.0.1:${port}`&&origin!==`http://localhost:${port}`)return false;if(req.headers['sec-fetch-site']&&!['same-origin','none'].includes(req.headers['sec-fetch-site']))return false;return true}
const server=http.createServer((req,res)=>{
 if(!localRequest(req)){send(res,403,{error:'仅允许本机 dashboard 访问。'});return}
 let url;try{url=new URL(req.url,`http://127.0.0.1:${port}`)}catch{send(res,400,{error:'地址无效'});return}
 if(url.pathname==='/api/health'&&req.method==='GET'){res.writeHead(200,{'Content-Type':'text/plain; charset=utf-8','Cache-Control':'no-store'});res.end('vinh-material-dashboard-v1');return}
 if(url.pathname==='/api/state'&&req.method==='GET'){try{send(res,200,readState())}catch(e){send(res,500,{error:e.message})}return}
 if(url.pathname==='/api/scan'&&req.method==='GET'){try{send(res,200,{...scan(),catalog:textbookIds()})}catch(e){send(res,500,{error:'扫描失败：'+e.message})}return}
 if(url.pathname==='/api/state'&&req.method==='PUT'){
  if(!/^application\/json(?:;|$)/i.test(req.headers['content-type']||'')){send(res,415,{error:'请求格式不正确'});return}
  let raw='',tooLarge=false;req.on('data',chunk=>{if(tooLarge)return;raw+=chunk;if(raw.length>10_000_000)tooLarge=true});req.on('end',()=>{try{if(tooLarge){send(res,413,{error:'数据过大'});return}const incoming=JSON.parse(raw);if(!incoming||!validState(incoming.data)){send(res,400,{error:'记录格式不正确'});return}const current=readState();if(incoming.expected!==current.revision){send(res,409,{error:'另一页面已保存，当前记录未写入。请复制表单内容并刷新。'});return}const next=JSON.stringify(incoming.data,null,2)+'\n';if(current.data!==null)atomicWrite(PREV,fs.readFileSync(DATA_FILE,'utf8'));atomicWrite(DATA_FILE,next);send(res,200,{revision:digest(next)})}catch(e){send(res,500,{error:'保存失败：'+e.message})}});return
 }
 if(!['GET','HEAD'].includes(req.method)){send(res,405,{error:'不支持此操作'});return}
 let name;try{name=decodeURIComponent(url.pathname)}catch{send(res,400,{error:'地址无效'});return}
 if(name==='/'){res.writeHead(302,{Location:'/dashboard/index.html','Cache-Control':'no-store'});res.end();return}
 const allowed=name.startsWith('/dashboard/')||name.startsWith('/lessons/')||name.startsWith('/course/')||name.startsWith('/.agent/runs/');
 if(!allowed||name.includes('\0')||name.split('/').includes('..')||name.includes('\\')||name.startsWith('/dashboard/data/')){send(res,403,{error:'不能打开此路径'});return}
 const abs=path.resolve(ROOT,'.'+name);const ext=path.extname(abs).toLowerCase();if(!mime[ext]||!withinRoot(abs)){send(res,404,{error:'文件不存在或不支持打开'});return}
 try{const st=fs.statSync(abs);res.writeHead(200,{'Content-Type':mime[ext],'Content-Length':st.size,'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer'});if(req.method==='HEAD')res.end();else fs.createReadStream(abs).pipe(res)}catch(e){send(res,500,{error:'无法读取文件'})}
});
server.listen(port,'127.0.0.1',()=>console.log(`教材进度已启动：http://127.0.0.1:${port}/dashboard/index.html`));
server.on('error',e=>{console.error('无法启动本地 dashboard：',e.message);process.exitCode=1});
