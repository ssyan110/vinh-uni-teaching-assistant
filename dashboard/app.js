'use strict';
const KEY='vinh-material-progress-v1';
const types=[['slides','实体课课件'],['online','线上预习'],['assessment','测验 / 作业']];
const labels={done:'已完成',draft:'制作中 / 待审阅',found:'已发现文件',todo:'未开始',unknown:'未核实',na:'不需要'};
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const uid=()=>globalThis.crypto?.randomUUID?.() || `id-${Date.now()}-${Math.random().toString(36).slice(2)}`;
function seed(){
 const y1weeks=['W01 · 09/21–09/27','W01 · 09/21–09/27','W01 · 09/21–09/27','W02 · 09/28–10/04','W02 · 09/28–10/04','W02 · 09/28–10/04','W03 · 10/05–10/11','W03 · 10/05–10/11','W04 · 10/12–10/18','W04 · 10/12–10/18','W05 · 10/19–10/25','W05 · 10/19–10/25','W06 · 10/26–11/01','W06 · 10/26–11/01','W07 · 11/02–11/08','W08 · 11/09–11/15','W08 · 11/09–11/15','W09 · 11/16–11/22','W09 · 11/16–11/22','W10 · 11/23–11/29','W10 · 11/23–11/29','W11 · 11/30–12/06','W11 · 11/30–12/06','W12 · 12/07–12/13','W12 · 12/07–12/13'];
 const y2titles=['丽丽是独生女','王红的一天','我对学中文越来越有兴趣','在中国学汉语','我的音乐老师','大岛参加了学校的合唱团','小张热爱登山','孙子和《孙子兵法》','北方菜和南方菜','中国人喜欢聚餐','原来他们是关心我','散步'];
 const y2weeks=['W01 · 09/07–09/13','W02 · 09/14–09/20','W04 · 09/28–10/04','W09 · 11/02–11/08','W09 · 11/02–11/08','W10 · 11/09–11/15','W10 · 11/09–11/15','W11 · 11/16–11/22','W12 · 11/23–11/29','W13 · 11/30–12/06','W14 · 12/07–12/13','W15 · 12/14–12/20'];
 function lesson(n,schedule,title=''){return {id:uid(),title:`第${n}课${title?' · '+title:''}`,lessonNumber:n,schedule,status:{slides:'unknown',online:'unknown',assessment:'unknown'},next:'',note:'',updatedAt:null}}
 const a=y1weeks.map((w,i)=>lesson(i+1,w));
 for(let i=0;i<6;i++){a[i].status.slides='unknown';a[i].evidence='../course/offerings/2026-fall/博雅汉语听说初级起步篇一/semester-teacher-manual.docx';a[i].note='手册记载 2026/09/23 第1—6课课件曾获确认；当前版本尚待逐课核对。'}
 for(const i of [12,13]){a[i].status.slides='draft';a[i].status.assessment='draft';a[i].evidence='../lessons/boya-elementary-i/lesson-13/10-design/open-slide-draft/w06-l13-l14/lesson-13-14-教师朗读稿.pdf';a[i].note='W06 第13、14课共用课件与教师朗读稿，两课状态需分别核对；听力测验已发布，但教师完整试听及课堂音箱验收尚未记录。';a[i].next='核对当前课件及课堂验收情况';}
 for(const i of [15,16]){a[i].status.slides='draft';a[i].evidence='../course/offerings/2026-fall/博雅汉语听说初级起步篇一/10-design/content-draft/w08-l16-l17/实体课内容草稿.md';a[i].note='已有 W08 实体课内容草稿；草稿注明尚未生成 slides。';a[i].next='审阅内容草稿，确认后制作课件';}
 for(let i=3;i<25;i++){a[i].status.online='found';a[i].note+=(a[i].note?' ':'')+`已有第${i+1}课线上预习文件；版本与审阅状态待核对。`;}
 a[14].status.slides='draft';a[14].status.assessment='draft';a[14].evidence='../lessons/boya-elementary-i/lesson-15/10-design/open-slide-draft/w07-l15/lesson-15-教师朗读稿.pdf';a[14].note+=' 已有 W07 课件草稿和发布的测验；教师完整试听及课堂音箱验收尚未记录。';
 const b=y2weeks.map((w,i)=>lesson(i+1,w,y2titles[i]));
 for(const i of [5,6,7]) b[i].note='11/02 课程方案：W10 第6、7课，W11 第8课；期中考试周待学校公布，届时按实际情况重排。';
 for(let i=8;i<12;i++) b[i].note='后续周次为课程方案草案；期中考试周公布后按实际情况重排。';
 for(let i=6;i<12;i++){b[i].status.slides='found';b[i].evidence=`../lessons/boya-quasi-intermediate-i/lesson-${String(i+1).padStart(2,'0')}/10-design/pptx-draft/face-to-face/lesson-${String(i+1).padStart(2,'0')}-实体课.pptx`;if(i>=7)b[i].status.online='found';b[i].note+=(b[i].note?' ':'')+'项目中有实体课'+(i>=7?'及线上预习':'')+'文件；是否适用于本学期及审阅状态待核对。';b[i].next='核对版本、适用范围和审阅状态';}
 const initial={version:1,books:[{id:uid(),term:'2026 秋季学期',grade:'一年级',name:'博雅汉语听说：初级起步篇 I',textbookId:'boya-elementary-i',lessons:a},{id:uid(),term:'2026 秋季学期',grade:'二年级',name:'博雅汉语听说：准中级加速篇 I',textbookId:'boya-quasi-intermediate-i',lessons:b}]};
 correctSeed(initial);return initial;
}
// Version 1 backups remain readable. Correct only recognizable, untouched seed records.
function correctSeed(d){
 let changed=false;
 for(const b of d.books){
  if(b.term!=='2026 秋季学期')continue;
  for(const l of b.lessons){
   if(l.updatedAt)continue;
   const note=typeof l.note==='string'?l.note:'';
   if(b.grade==='一年级'&&b.name==='博雅汉语听说：初级起步篇 I'){
    if(note.includes('学期教师手册记载：2026/09/23 确认第1—6课课件 approved')){if(l.status.slides==='done')l.status.slides='unknown';l.note=l.note.replace('学期教师手册记载：2026/09/23 确认第1—6课课件 approved；当前版本仍可逐课复核。','手册记载 2026/09/23 第1—6课课件曾获确认；当前版本尚待逐课核对。');changed=true;}
    if(note.includes('已有第')&&note.includes('课线上预习文件；版本与审阅状态待核对')&&l.status.online==='draft'){l.status.online='found';changed=true;}
    if(note.includes('已有 W06 第13–14课课件与教师朗读稿')){l.note=l.note.replace('已有 W06 第13–14课课件与教师朗读稿；','W06 第13、14课共用课件与教师朗读稿，两课状态需分别核对；');changed=true;}
    if(l.overall==='draft'&&(note.includes('W06 第13–14课')||note.includes('W08 实体课内容草稿')||note.includes('已有 W07 课件草稿'))){l.overall='unknown';changed=true;}
   }
   if(b.grade==='二年级'&&b.name==='博雅汉语听说：准中级加速篇 I'){
    if(l.title==='第6课 · 大圣参加了学校的合唱团'){l.title='第6课 · 大岛参加了学校的合唱团';changed=true;}
    if(note.startsWith('项目中有实体课')){if(l.overall==='draft')l.overall='unknown';if(l.status.slides==='draft')l.status.slides='found';if(l.status.online==='draft')l.status.online='found';changed=true;}
   }
  }
 }
 return changed;
}
function validate(d){
 const textValue=(s,max=5000)=>typeof s==='string'&&s.length<=max;
 const idOk=s=>textValue(s,120)&&/^[\w-]+$/.test(s);
 if(!d||d.version!==1||!Array.isArray(d.books)||d.books.length>500)return false;
 if(d.schedules!==undefined){if(!Array.isArray(d.schedules)||d.schedules.length>500)return false;const keys=new Set();for(const p of d.schedules){if(!p||![p.term,p.grade,p.book,p.note,p.source].every(x=>typeof x==='string')||!p.term.trim()||p.term.length>80||p.term==='all'||!p.grade.trim()||p.grade.length>30||p.grade==='all'||!p.book.trim()||p.book.length>120||p.note.length>5000||p.source.length>2000||!Array.isArray(p.weeks)||p.weeks.length>100)return false;const key=JSON.stringify([p.term,p.grade,p.book]);if(keys.has(key))return false;keys.add(key);for(const w of p.weeks)if(!Array.isArray(w)||w.length!==3||typeof w[0]!=='string'||w[0].length>100||typeof w[1]!=='string'||!w[1].trim()||w[1].length>2000||!Array.isArray(w[2])||w[2].length>100||w[2].some(n=>!Number.isInteger(n)||n<1||n>999)||new Set(w[2]).size!==w[2].length)return false;}}

 const bookIds=new Set(),combos=new Set();
 for(const b of d.books){
  if(!b||!idOk(b.id)||bookIds.has(b.id)||!textValue(b.term,80)||!b.term.trim()||b.term==='all'||!textValue(b.grade,30)||!b.grade.trim()||b.grade==='all'||!textValue(b.name,120)||!b.name.trim()||b.name==='all'||!Array.isArray(b.lessons)||b.lessons.length>1000||(b.archived!==undefined&&typeof b.archived!=='boolean')||(b.textbookId!==undefined&&b.textbookId!==''&&!/^[a-z0-9-]{1,80}$/.test(b.textbookId)))return false;
  bookIds.add(b.id);const combo=JSON.stringify([b.term,b.grade,b.name]);if(combos.has(combo))return false;combos.add(combo);const lessonIds=new Set();
  for(const l of b.lessons){
   if(!l||!idOk(l.id)||lessonIds.has(l.id)||!textValue(l.title,100)||!l.title.trim()||!l.status||!types.every(([k])=>Object.hasOwn(labels,l.status[k]))||(l.overall!==undefined&&!['done','draft','todo','unknown','na'].includes(l.overall))||['schedule','next','note','evidence'].some(k=>l[k]!==undefined&&!textValue(l[k]))||(l.updatedAt!==undefined&&l.updatedAt!==null&&!textValue(l.updatedAt,100))||(l.archived!==undefined&&typeof l.archived!=='boolean'))return false;
   if(l.lessonNumber!==undefined&&l.lessonNumber!==null&&(!Number.isInteger(l.lessonNumber)||l.lessonNumber<1||l.lessonNumber>999))return false;if(l.manualStatus!==undefined&&(!l.manualStatus||typeof l.manualStatus!=='object'||Array.isArray(l.manualStatus)||Object.entries(l.manualStatus).some(([k,v])=>!['slides','online','assessment'].includes(k)||!Object.hasOwn(labels,v))))return false;
   lessonIds.add(l.id);if(l.extras!==undefined&&(!Array.isArray(l.extras)||l.extras.length>30||l.extras.some(x=>!x||!textValue(x.name,100)||!x.name.trim()||!Object.hasOwn(labels,x.status))))return false;
  }
 }
 return true;
}
const localService=location.protocol==='http:'&&['127.0.0.1','localhost'].includes(location.hostname);
let data,storageError='',baseline=null,corrected=false,scanData=null,scanPending=false;
function serviceRequest(method,url,body){const xhr=new XMLHttpRequest();xhr.open(method,url,false);if(body!==undefined)xhr.setRequestHeader('Content-Type','application/json');xhr.send(body===undefined?null:JSON.stringify(body));let result;try{result=JSON.parse(xhr.responseText)}catch{throw Error('本地服务返回了无效数据')}if(xhr.status<200||xhr.status>=300)throw Error(result.error||'本地服务暂时不可用');return result}
try{if(localService){const state=serviceRequest('GET','/api/state');baseline=state.revision;data=state.data||seed()}else{baseline=localStorage.getItem(KEY);data=baseline?JSON.parse(baseline):seed()}if(!validate(data))throw Error('格式无效');if(baseline)corrected=correctSeed(data)}catch(e){data=seed();storageError=localService?'无法读取本地数据文件。原文件未被覆盖；请检查 dashboard/data 中的记录与备份。':'无法读取原有浏览器记录。当前显示初始资料，导出已停用，以免把初始资料误当作原记录；请导入有效备份或检查浏览器存储。';}
if(data.schedules===undefined)data.schedules=structuredClone(window.SEMESTER_SCHEDULES||[]);
const $=s=>document.querySelector(s), term=$('#term'),grade=$('#grade'),book=$('#book'),filter=$('#filter'),materialFilter=$('#materialFilter'),auditFilter=$('#auditFilter'),search=$('#search');
let editing=null;
const selectedLessons=new Set();
let pickerAnchor=null;
let focusedLesson='';
let activeView='home';
let overviewBook='';
const visibleLessons=()=>selectedBooks().flatMap(b=>b.lessons.filter(l=>matched(l,b)).map(l=>({b,l}))); 
const selectedKey=(bid,lid)=>`${bid}|${lid}`;
function notice(message){const el=$('#notice');el.textContent=message;el.hidden=!message;document.querySelectorAll('.form-error').forEach(p=>{p.textContent=message;p.hidden=!message})}
function storageConflict(){return localService?serviceRequest('GET','/api/state').revision!==baseline:localStorage.getItem(KEY)!==baseline}
function save(next){
 if(storageError){notice(storageError);return false}
 if(!validate(next)){notice('记录格式不正确，请检查输入。');return false}
 try{if(storageConflict()){notice('另一个页面已更改记录，本页尚未保存。请复制当前输入，刷新后重新填写；也可以先在另一页面导出备份。');return false}}catch(e){notice('无法连接本地保存服务，表单仍保留输入。请重新启动教材进度后再保存；关闭页面会丢失本次输入。');return false}
 try{if(localService){const result=serviceRequest('PUT','/api/state',{expected:baseline,data:next});baseline=result.revision}else{const raw=JSON.stringify(next);localStorage.setItem(KEY,raw);baseline=raw}data=next;corrected=false;notice('');$('#saved').textContent=localService?'已保存到项目本地数据文件':'已保存到本机浏览器';return true}catch(e){notice('保存失败，表单仍保留输入：'+e.message+'。关闭或刷新会丢失本次输入。');return false}
}
function options(el,values,allText,prior){el.innerHTML=(allText?`<option value="all">${allText}</option>`:'')+values.map(v=>`<option value="${esc(v)}">${esc(v)}</option>`).join('');el.value=[...(allText?['all']:[]),...values].includes(prior)?prior:(allText?'all':values[0]||'');}
const unique=a=>[...new Set(a)];
function availableBooks(){return data.books.filter(b=>$('#showArchived').checked||!b.archived)}
function selectors(keep={}){const available=availableBooks();options(term,unique(available.map(b=>b.term)),null,keep.term||term.value);const bs=available.filter(b=>b.term===term.value);options(grade,unique(bs.map(b=>b.grade)),'全部年级',keep.grade||grade.value);const names=unique(bs.filter(b=>grade.value==='all'||b.grade===grade.value).map(b=>b.name));options(book,names,'全部教材',keep.book||book.value);$('#termOptions').innerHTML=unique(data.books.map(b=>b.term)).map(t=>`<option value="${esc(t)}">`).join('');}
function selectedBooks(){return availableBooks().filter(b=>b.term===term.value&&(grade.value==='all'||b.grade===grade.value)&&(book.value==='all'||b.name===book.value));}
function textbookId(b){return b.textbookId!==undefined?b.textbookId:(b.name==='博雅汉语听说：初级起步篇 I'?'boya-elementary-i':b.name==='博雅汉语听说：准中级加速篇 I'?'boya-quasi-intermediate-i':'')}
function lessonNumber(l){return l.lessonNumber||Number(String(l.title||'').match(/^第\s*(\d+)课(?:\s|·|$)/)?.[1]||0)}
function identity(b,l){const n=lessonNumber(l),id=textbookId(b);return id&&n&&b.lessons.filter(x=>lessonNumber(x)===n).length===1?`${id}:lesson-${String(n).padStart(2,'0')}`:null}
function auditFor(b,l){if(b.term!=='2026 秋季学期')return null;const key=identity(b,l);return key?window.SEMESTER_MATERIAL_AUDIT?.lessons?.[key]||null:null}
function scanFor(b,l){const key=identity(b,l);if(!key||!scanData)return null;const [id,lesson]=key.split(':');if(!Object.hasOwn(scanData.books,id))return null;return scanData.books[id][lesson.slice(7)]||{slides:[],online:[],assessment:[],support:[]}}
function manualValue(l,k){if(l.manualStatus!==undefined)return Object.hasOwn(l.manualStatus,k)?l.manualStatus[k]:null;return l.updatedAt?l.status[k]:null}
function materialStatus(b,l,k){const manual=manualValue(l,k);if(manual!==null)return manual;const live=scanFor(b,l);if(live)return live[k]?.length?'found':'unknown';if(localService)return 'unknown';const audit=auditFor(b,l);return audit?.materialStatus?.[k]||l.status[k]}
function statusOrigin(l,k){return manualValue(l,k)!==null?'手动':'自动'}
function matched(l,b){const s=l.overall||'unknown';if(!$('#showArchived').checked&&l.archived)return false;if(filter.value==='open'&&(s==='done'||s==='na'))return false;if(!['all','open'].includes(filter.value)&&s!==filter.value)return false;const audit=auditFor(b,l);if(auditFilter.value!=='all'&&audit?.state!==auditFilter.value)return false;const statuses=[...types.map(([k])=>materialStatus(b,l,k)),...(l.extras||[]).map(x=>x.status)];if(materialFilter.value!=='all'&&!statuses.includes(materialFilter.value))return false;const q=search.value.trim().toLowerCase();return !q||[l.title,l.note,l.next,l.schedule,...(l.extras||[]).map(x=>x.name),...(audit?.lines||[]),...Object.values(scanFor(b,l)||{}).flat().map(x=>x.name)].some(v=>String(v||'').toLowerCase().includes(q));}
function safeLink(raw){if(typeof raw!=='string'||!raw.trim())return '';const value=raw.trim();if(/^https?:\/\//i.test(value)){try{const url=new URL(value);return ['http:','https:'].includes(url.protocol)?value:''}catch{return ''}}return /^(\.\.\/|\.\/)[^\u0000-\u001f\\]*$/.test(value)&&!value.includes(':')?value:'';}
function legacyConfirmation(b,l){
 const record=window.LEGACY_COMPLETION_RECORD,key=identity(b,l);
 if(!record||b.term!=='2026 秋季学期'||b.grade!=='二年级'||!key||!record.lessonKeys.includes(key))return '';
 const href=safeLink(record.evidence);
 return `<details class="legacy-record"><summary>旧版教材确认 · ${esc(record.confirmedAt)}</summary><p>${esc(record.scope)}。${esc(record.limitation)}</p>${href?`<a href="${esc(href)}">查看原确认记录</a>`:''}</details>`;
}
function liveDetails(b,l){
 const files=scanFor(b,l);if(!scanData)return '<div class="auto-detail">自动检查尚未完成。</div>';
 if(!textbookId(b))return '<div class="auto-detail">尚未关联教材目录。选择该教材后，点“编辑教材”设置。</div>';
 if(!identity(b,l))return '<div class="auto-detail">无法确定唯一课号；请在“编辑详情”中填写教材课号并检查是否重复。</div>';
 if(!Object.hasOwn(scanData.books,textbookId(b)))return '<div class="auto-detail">关联的教材目录尚不存在；请检查目录名称。</div>';
 const groups=[['slides','实体课课件'],['online','线上预习'],['assessment','测验 / 作业'],['support','教师 / 学生辅助材料']];const count=groups.reduce((n,[key])=>n+(files[key]?.length||0),0);
 const content=groups.map(([key,title])=>{const list=files[key]||[];return `<li>${title}：${list.length?list.map(x=>`<a href="${esc(x.path)}">${esc(x.name)}</a>`).join(' · '):'未在常见目录找到文件'}</li>`}).join('');
 return `<details class="auto-detail"><summary><strong>自动检查</strong> · 找到 ${count} 个文件 / 源码（部分列表最多显示 8 项）</summary><ul>${content}</ul><span class="scan-meta">扫描的是本机目录；文件存在不等于完成、批准、发布或适用于当前学期。</span></details>`;
}
function render(){
 scanPending=false;
 const bs=selectedBooks(),visible=visibleLessons(),previousSelection=selectedLessons.size;
 const keys=new Set(visible.map(({b,l})=>selectedKey(b.id,l.id)));
 for(const key of selectedLessons)if(!keys.has(key))selectedLessons.delete(key);
 pickerAnchor=null;
 if(previousSelection>selectedLessons.size){$('#selectionChange').textContent=`已取消 ${previousSelection-selectedLessons.size} 个不在筛选范围内的选择。`;$('#selectionChange').hidden=false}
 if(!keys.has(focusedLesson))focusedLesson=visible[0]?selectedKey(visible[0].b.id,visible[0].l.id):'';
 $('#scope').textContent=`${term.value||'未选择学期'} · ${visible.length} 课`;
 $('#lessonNav').innerHTML=bs.map(b=>{const ls=visible.filter(x=>x.b.id===b.id).map(x=>x.l);if(!ls.length)return '';return `<section class="nav-book"><h2>${esc(b.grade)}</h2><p>${esc(b.name)}</p><div class="nav-grid">${ls.map(l=>`<button data-go="${esc(selectedKey(b.id,l.id))}" aria-label="${esc(b.grade+' '+b.name+' '+l.title)}" title="${esc(l.title)}">${esc(lessonNumber(l)||l.title)}</button>`).join('')}</div></section>`}).join('')||'<p class="empty-nav">没有符合条件的课次。</p>';
 $('#lessonJump').innerHTML=bs.map(b=>{const ls=visible.filter(x=>x.b.id===b.id);return ls.length?`<optgroup label="${esc(b.grade+' · '+b.name)}">${ls.map(({l})=>`<option value="${esc(selectedKey(b.id,l.id))}">${esc(l.title)}</option>`).join('')}</optgroup>`:''}).join('');
 const completed=visible.filter(({l})=>l.overall==='done').length,unneeded=visible.filter(({l})=>l.overall==='na').length;
 $('#summary').innerHTML=`当前范围共 <strong>${visible.length}</strong> 课 · 已确认完成 <strong>${completed}</strong> 课 · 尚未确认完成 <strong>${visible.length-completed-unneeded}</strong> 课${unneeded?` · 不需要 ${unneeded} 课`:''}`;
 const overviewGroups=bs.filter(b=>visible.some(x=>x.b.id===b.id));
 if(!overviewGroups.some(b=>b.id===overviewBook))overviewBook=overviewGroups[0]?.id||'';
 $('#overviewBooks').innerHTML=overviewGroups.map(b=>{const ls=visible.filter(x=>x.b.id===b.id),done=ls.filter(({l})=>l.overall==='done').length;return `<button class="overview-book-switch" data-overview-book="${esc(b.id)}" aria-pressed="${b.id===overviewBook}"><strong>${esc(b.grade)}</strong><span>${esc(b.name)}</span><span><b>${done} / ${ls.length}</b> 课已确认完成</span></button>`}).join('');
 const overviewLabel={done:'已完成',draft:'制作中 / 待审阅',found:'有文件 · 待确认',todo:'未开始',unknown:'待确认',na:'不需要'};
 const badge=status=>`<span class="progress-state ${status}">${overviewLabel[status]||overviewLabel.unknown}</span>`;
 $('#overview').innerHTML=bs.map(b=>{const ls=visible.filter(x=>x.b.id===b.id);if(!ls.length)return '';const done=ls.filter(({l})=>l.overall==='done').length,na=ls.filter(({l})=>l.overall==='na').length;return `<section class="overview-book" data-overview-panel="${esc(b.id)}" ${b.id===overviewBook?'':'hidden'}><header class="book-progress-heading"><div><h2>${esc(b.grade)}</h2><p>${esc(b.name)}</p></div><p class="book-progress-count"><strong>${done}</strong> / ${ls.length} 课已确认完成<small>${ls.length-done-na} 课尚未确认完成${na?` · ${na} 课不需要`:''}</small></p></header><table class="progress-table"><caption class="sr-only">${esc(b.grade+' '+b.name)}各课材料进度</caption><thead><tr><th scope="col">课次 · 点击查看</th><th scope="col">整课确认</th>${types.map(([,name])=>`<th scope="col">${name}</th>`).join('')}</tr></thead><tbody>${ls.map(({l})=>`<tr><th scope="row"><button class="overview-lesson" data-go="${esc(selectedKey(b.id,l.id))}" aria-label="查看 ${esc(b.grade+' '+l.title)}">${esc(l.title)} <span aria-hidden="true">↗</span></button></th><td data-label="整课确认">${badge(l.overall||'unknown')}</td>${types.map(([k,name])=>`<td data-label="${name}">${badge(materialStatus(b,l,k))}</td>`).join('')}</tr>`).join('')}</tbody></table></section>`}).join('')||'<p class="empty">没有符合条件的课次，请调整筛选或添加教材。</p>';
 renderPicker(bs);updateSelection();showFocusedLesson();renderSchedule();setView(activeView);
 for(const id of ['addLesson','editBook']){$('#'+id).disabled=bs.length!==1;$('#'+id).title=bs.length!==1?'请先选择一个年级和一本教材':''}
 $('#export').disabled=!!storageError;
 if(storageError)notice(storageError);
}
const scheduleReferences=[
 {term:'2026 秋季学期',grade:'一年级',book:'博雅汉语听说：初级起步篇 I',files:[['一年级学期手册','../course/offerings/2026-fall/博雅汉语听说初级起步篇一/semester-teacher-manual.docx'],['第16—17课教学内容草稿','../course/offerings/2026-fall/博雅汉语听说初级起步篇一/10-design/content-draft/w08-l16-l17/实体课内容草稿.md']]},
 {term:'2026 秋季学期',grade:'二年级',book:'博雅汉语听说：准中级加速篇 I',files:[['二年级学期手册','../course/offerings/2026-fall/博雅汉语听说准中级加速篇一/semester-teacher-manual.docx'],['二年级课程基线与第7课安排','../course/offerings/2026-fall/博雅汉语听说准中级加速篇一/2026-fall-排课基线与第7课整理-20261102.md'],['期中安排历史审阅稿','../course/offerings/2026-fall/assessment/y2-midterm-2026/期中考试与课程安排调整-审阅稿.md']]}
];
function scheduleReferenceStatus(plan){
 const match=x=>x.term===plan.term&&x.grade===plan.grade&&x.book===plan.book;
 const refs=scheduleReferences.find(match),baseline=(window.SEMESTER_SCHEDULES||[]).find(match);
 if(!refs||!baseline)return '<div class="schedule-sync warning"><strong>相关文件尚未登记核对</strong><p>若另有学期手册、教师稿或考试安排，请在使用前与本页逐项核对。可打印本页作为当前周计划。</p></div>';
 const same=JSON.stringify({note:plan.note,weeks:plan.weeks})===JSON.stringify({note:baseline.note,weeks:baseline.weeks});
 return `<div class="schedule-sync ${same?'':'warning'}"><strong>${same?'与 11/02 核对的周计划一致':'周计划已变更：相关文件需要重新核对'}</strong><p>${same?'以下是已登记的主要参考文件；实际授课与文件适用版本仍须核实。':'保存只更新 APP。请核对以下文件及受影响的教师稿、课件和考试安排；历史记录应保留原样。'}</p><div>${refs.files.map(([name,path])=>`<a href="${esc(path)}">${esc(name)} ↗</a>`).join('')}</div></div>`;
}
let editingSchedule=-1;
function renderSchedule(){
 const all=data.schedules;
 const terms=unique([...data.books.map(b=>b.term),...all.map(x=>x.term)]);
 const termSelect=$('#scheduleTerm'),gradeSelect=$('#scheduleGrade');
 options(termSelect,terms,null,termSelect.value||'2026 秋季学期');
 const grades=unique([...data.books.filter(b=>b.term===termSelect.value).map(b=>b.grade),...all.filter(x=>x.term===termSelect.value).map(x=>x.grade)]);
 options(gradeSelect,grades,null,gradeSelect.value||'一年级');
 const plans=all.map((plan,index)=>({plan,index})).filter(x=>x.plan.term===termSelect.value&&x.plan.grade===gradeSelect.value);
 $('#scheduleContent').innerHTML=plans.length?plans.map(({plan,index})=>`<article class="schedule-plan"><header><div><p class="eyebrow">${esc(plan.term)} · ${esc(plan.grade)}</p><h2>${esc(plan.book)}</h2><p>${esc(plan.note)}</p><p>手册等原始文件是参考快照，不会随 APP 的修改自动更新。</p></div><div class="schedule-header-actions"><button class="secondary" data-edit-schedule="${index}">编辑安排</button>${safeLink(plan.source)?`<a href="${esc(safeLink(plan.source))}">查看原始参考 ↗</a>`:''}</div></header>${scheduleReferenceStatus(plan)}<div class="week-list">${plan.weeks.map((week,i)=>`<div class="week-row"><div class="week-label"><strong>第 ${i+1} 周</strong><span>${esc(week[0])}</span></div><p>${esc(week[1])}</p></div>`).join('')}</div></article>`).join(''):'<div class="empty"><h2>这个学期和年级还没有课程安排</h2><p>点击“新增学期课程安排”建立周计划。</p></div>';
}
$('#scheduleTerm').addEventListener('change',()=>{ $('#scheduleGrade').value='';renderSchedule() });
$('#scheduleGrade').addEventListener('change',renderSchedule);
function weekEditorRow(week=['','',[]]){const div=document.createElement('div');div.className='week-edit-row';div.innerHTML=`<strong class="week-edit-title"></strong><button type="button" class="text-button remove-week">移除此周</button><label>日期<input class="week-date" maxlength="100" value="${esc(week[0])}" placeholder="例如 09/07–09/13"></label><label>课程安排<textarea class="week-content" required maxlength="2000" rows="2">${esc(week[1])}</textarea></label><label>关联教材课号<input class="week-lessons" value="${esc(week[2].join(', '))}" placeholder="例如 4, 5"><small>用逗号分隔；无教材课次则留空。</small></label>`;$('#weekEditor').append(div);renumberWeeks()}
function renumberWeeks(){document.querySelectorAll('.week-edit-title').forEach((el,i)=>el.textContent=`第 ${i+1} 周`)}
function openSchedule(index){editingSchedule=index;const p=index<0?{term:$('#scheduleTerm').value,grade:$('#scheduleGrade').value,book:'',note:'',weeks:[]}:data.schedules[index];const f=$('#scheduleForm');f.reset();for(const k of ['term','grade','book','note'])f.elements[k].value=p[k];f.elements.createBook.closest('label').hidden=index>=0;$('#scheduleEditorTitle').textContent=index<0?'新增学期课程安排':'编辑学期安排';$('#weekEditor').innerHTML='';(p.weeks.length?p.weeks:[['','',[]]]).forEach(weekEditorRow);$('#scheduleEditor').showModal()}
$('#addSchedule').addEventListener('click',()=>openSchedule(-1));
$('#printSchedule').addEventListener('click',()=>window.print());
$('#scheduleContent').addEventListener('click',e=>{const button=e.target.closest('[data-edit-schedule]');if(button)openSchedule(Number(button.dataset.editSchedule))});
$('#addWeek').addEventListener('click',()=>{if($('#weekEditor').children.length<100)weekEditorRow();else notice('每份安排最多 100 周。')});
$('#weekEditor').addEventListener('click',e=>{if(e.target.closest('.remove-week')){e.target.closest('.week-edit-row').remove();renumberWeeks()}});
$('#scheduleForm').addEventListener('submit',e=>{e.preventDefault();const f=e.currentTarget,term=f.elements.term.value.trim(),grade=f.elements.grade.value.trim(),book=f.elements.book.value.trim();if(!term||!grade||!book||[term,grade,book].includes('all')){notice('请填写有效的学期、年级和教材名称。');return}const weeks=[];for(const row of $('#weekEditor').children){const date=row.querySelector('.week-date').value.trim(),content=row.querySelector('.week-content').value.trim(),raw=row.querySelector('.week-lessons').value.trim();if(raw&&!/^\d+(?:\s*[,，]\s*\d+)*$/.test(raw)){notice('课号请用数字及逗号填写，例如 4, 5。');return}const nums=raw?raw.split(/[,，]/).map(Number):[];if(nums.some(n=>n<1||n>999)||new Set(nums).size!==nums.length||!content){notice('请填写每周课程内容，并检查课号是否重复或超出 1—999。');return}weeks.push([date,content,nums])}if(!weeks.length){notice('请至少添加一周。');return}if(data.schedules.some((p,i)=>i!==editingSchedule&&p.term===term&&p.grade===grade&&p.book===book)){notice('这个学期、年级和教材已有安排，请编辑原有安排。');return}const next=structuredClone(data),old=editingSchedule<0?null:next.schedules[editingSchedule];const plan={term,grade,book,note:f.elements.note.value.trim(),source:old?.source||'',weeks};if(old){const linked=next.books.find(b=>b.term===old.term&&b.grade===old.grade&&b.name===old.book);if(linked&&(term!==old.term||grade!==old.grade||book!==old.book)){if(next.books.some(b=>b.id!==linked.id&&b.term===term&&b.grade===grade&&b.name===book)){notice('修改后的教材名称与现有教材冲突。');return}Object.assign(linked,{term,grade,name:book})}next.schedules[editingSchedule]=plan}else{next.schedules.push(plan);if(f.elements.createBook.checked&&!next.books.some(b=>b.term===term&&b.grade===grade&&b.name===book)){const max=Math.max(0,...weeks.flatMap(w=>w[2]));if(max>100){notice('自动建立课次最多支持 100 课，请检查课号。');return}next.books.push({id:uid(),term,grade,name:book,textbookId:'',lessons:Array.from({length:max},(_,i)=>({id:uid(),title:`第${i+1}课`,lessonNumber:i+1,schedule:'',status:{slides:'unknown',online:'unknown',assessment:'unknown'},next:'',note:'',updatedAt:null}))})}}if(!save(next))return;$('#scheduleEditor').close();selectors({term,grade,book});render();$('#scheduleTerm').value=term;renderSchedule();$('#scheduleGrade').value=grade;renderSchedule();$('#saved').textContent='课程安排已保存';});
function planForBook(b){return data.schedules.find(p=>p.term===b.term&&p.grade===b.grade&&p.book===b.name)}
function lessonSchedule(b,l){const plan=planForBook(b);if(!plan)return l.schedule?`旧版课次记录：${l.schedule}（尚未关联学期安排）`:'尚未安排时间';const n=lessonNumber(l),weeks=plan.weeks.flatMap((w,i)=>w[2].includes(n)?[`第${i+1}周${w[0]?' · '+w[0]:''}`]:[]);return weeks.length?weeks.join('；'):'学期安排中尚未关联此课';}
function renderLesson(b,l){
 const audit=auditFor(b,l),link=safeLink(l.evidence),key=esc(selectedKey(b.id,l.id));
 return `<article class="row" data-lesson="${key}"><div class="lesson-heading"><div><p class="book-context">${esc(b.grade)} · ${esc(b.name)}</p><h1>${esc(l.title)}</h1><p class="schedule">${esc(lessonSchedule(b,l))}${l.archived?' · 已归档':''}</p></div><button class="row-edit secondary" data-edit="${key}">编辑详情</button></div><div class="overall-strip"><label>课次整体<select data-quick="${key}|overall" aria-label="${esc(l.title)} 课次整体状态">${overallOptions(l.overall||'unknown')}</select></label><span>由你确认本课是否准备完成</span></div><div class="material-heading"><h2>制作进度</h2><span>选择状态后自动保存</span></div><div class="material-list">${types.map(([k,name],i)=>{const status=materialStatus(b,l,k);return `<div class="material-item"><span class="material-number" aria-hidden="true">0${i+1}</span><div class="material-name"><strong>${name}</strong><span>${statusOrigin(l,k)==='手动'?'手动记录 · 不受自动检查影响':'自动检查 · 找到文件不等于完成'}</span></div><select class="quick-status ${status}" data-quick="${key}|${k}" aria-label="${esc(l.title)} ${name} 状态">${materialOptions(l,k,b)}</select></div>`}).join('')}${(l.extras||[]).map((x,i)=>`<div class="material-item"><span class="material-number" aria-hidden="true">＋</span><div class="material-name"><strong>${esc(x.name)}</strong><span>自定义材料 · 手动记录</span></div><select class="quick-status ${x.status}" data-quick="${key}|extra:${i}" aria-label="${esc(l.title)} ${esc(x.name)} 状态">${statusOptions(x.status)}</select></div>`).join('')}</div>${l.next?`<div class="next-step"><span>下一步</span><p>${esc(l.next)}</p></div>`:''}<div class="lesson-records"><h2>材料与记录</h2>${link?`<a class="evidence-link" href="${esc(link)}" ${/^https?:/i.test(link)?'target="_blank" rel="noopener noreferrer"':''}>打开材料 / 依据 ↗</a>`:''}${localService?liveDetails(b,l):''}${l.note?`<details class="row-note"><summary>备注</summary><p>${esc(l.note)}</p></details>`:''}${legacyConfirmation(b,l)}${audit?`<details class="audit-detail"><summary>10/28 历史核对</summary><ul>${audit.lines.map(line=>`<li>${esc(line)}</li>`).join('')}</ul><div class="audit-sources">${audit.sources.map(source=>{const href=safeLink(source.path);return href?`<a href="${esc(href)}">${esc(source.label)}</a>`:''}).join('')}</div><p>历史核对仅供参考，不代表当前版本已完成。</p></details>`:''}</div><p class="saved-time">${l.updatedAt?'手动记录更新于 '+esc(new Date(l.updatedAt).toLocaleString('zh-CN')):'尚无手动更新时间'}</p></article>`;
}
function statusOptions(current){return Object.entries(labels).map(([v,t])=>`<option value="${v}" ${current===v?'selected':''}>${t}</option>`).join('')}
function overallOptions(current){return Object.entries(labels).filter(([v])=>v!=='found').map(([v,t])=>`<option value="${v}" ${current===v?'selected':''}>${t}</option>`).join('')}
function materialOptions(l,k,b){const manual=manualValue(l,k);return `<option value="auto" ${manual===null?'selected':''}>自动：${labels[materialStatus(b,{...l,manualStatus:{}},k)]}</option>`+statusOptions(manual)}
function setStatus(l,field,value){
 if(l.manualStatus===undefined){const previous=Object.fromEntries(types.map(([key])=>[key,manualValue(l,key)]));l.manualStatus={};for(const [key,value] of Object.entries(previous))if(value!==null)l.manualStatus[key]=value}
 if(field==='overall')l.overall=value;
 else if(field.startsWith('extra:'))l.extras[Number(field.slice(6))].status=value;
 else {if(value==='auto')delete l.manualStatus[field];else {l.manualStatus[field]=value;l.status[field]=value}}
 l.updatedAt=new Date().toISOString();
}
function showFocusedLesson(){
 const choices=visibleLessons(),index=choices.findIndex(({b,l})=>selectedKey(b.id,l.id)===focusedLesson),current=choices[index];
 $('#list').innerHTML=current?renderLesson(current.b,current.l):'<div class="empty"><h1>没有符合条件的课次</h1><p>调整左侧筛选，或添加一本教材开始记录。</p></div>';
 $('#lessonJump').value=focusedLesson;$('#lessonJump').disabled=!choices.length;
 document.querySelectorAll('#lessonNav [data-go]').forEach(button=>{if(button.dataset.go===focusedLesson)button.setAttribute('aria-current','true');else button.removeAttribute('aria-current')});
 $('#previousLesson').disabled=index<=0;$('#nextLesson').disabled=index<0||index===choices.length-1;
}
function setView(view){
 activeView=view;
 document.body.dataset.view=view;
 if(scanPending&&view!=='batch'&&!document.querySelector('dialog[open]')){render();return}
 for(const [name,id] of [['home','homeView'],['schedule','scheduleView'],['lesson','lessonView'],['overview','overviewView'],['batch','batchWorkspace']])$('#'+id).hidden=name!==view;
 document.querySelectorAll('[data-view]').forEach(button=>button.setAttribute('aria-pressed',String(button.dataset.view===view)));
}
function goToLesson(key){const fromOverview=activeView==='overview';focusedLesson=key;showFocusedLesson();setView('lesson');$('#workspace').scrollTop=0;if(fromOverview)$('#workspace').focus({preventScroll:true})}
document.addEventListener('click',e=>{const choice=e.target.closest('[data-overview-book]');if(choice){overviewBook=choice.dataset.overviewBook;document.querySelectorAll('[data-overview-book]').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.overviewBook===overviewBook)));document.querySelectorAll('[data-overview-panel]').forEach(x=>x.hidden=x.dataset.overviewPanel!==overviewBook)}const go=e.target.closest('[data-go]');if(go)goToLesson(go.dataset.go);const view=e.target.closest('[data-view]');if(view)setView(view.dataset.view)});
$('#lessonJump').addEventListener('change',e=>goToLesson(e.target.value));
for(const [id,step] of [['previousLesson',-1],['nextLesson',1]])$('#'+id).addEventListener('click',()=>{const select=$('#lessonJump');select.selectedIndex+=step;goToLesson(select.value)});
$('#resetFilters').addEventListener('click',()=>{filter.value='all';materialFilter.value='all';auditFilter.value='all';search.value='';render()});
function renderPicker(books){
 const groups=books.map(b=>({b,lessons:b.lessons.filter(l=>matched(l,b))})).filter(g=>g.lessons.length);
 $('#lessonPicker').innerHTML=groups.map(({b,lessons})=>`<div class="picker-group" data-picker-group="${esc(b.id)}"><div class="picker-group-head"><div><strong>${esc(b.grade)}</strong><span>${esc(b.name)}</span></div><button type="button" class="picker-group-toggle" data-pick-group="${esc(b.id)}">选择本教材显示的课次</button></div><div class="picker-chips">${lessons.map((l,i)=>{const n=lessonNumber(l),key=selectedKey(b.id,l.id),name=n?`第${n}课`:l.title;return `<button type="button" class="picker-chip" data-pick="${esc(key)}" data-index="${i}" aria-label="${esc(b.grade)} ${esc(b.name)} ${esc(l.title)}" title="${esc(l.title)}" aria-pressed="${selectedLessons.has(key)}">${esc(name)}</button>`}).join('')}</div></div>`).join('')||'<p class="picker-empty">当前筛选没有课次。请调整筛选条件。</p>';
}
function updateSelection(){
 const boxes=[...document.querySelectorAll('[data-pick]')],count=selectedLessons.size;$('#selectionCount').textContent=`已选 ${count} 课`;$('#batchCount').textContent=count?`(${count})`:'';$('#applyBatch').disabled=!count||!$('#batchStatus').value;$('#clearSelection').disabled=!count;$('#selectVisible').checked=boxes.length>0&&count===boxes.length;$('#selectVisible').indeterminate=count>0&&count<boxes.length;$('#selectVisible').disabled=!boxes.length;

 document.querySelectorAll('[data-pick]').forEach(chip=>chip.setAttribute('aria-pressed',String(selectedLessons.has(chip.dataset.pick))));
 document.querySelectorAll('[data-picker-group]').forEach(group=>{const chips=[...group.querySelectorAll('[data-pick]')],n=chips.filter(x=>selectedLessons.has(x.dataset.pick)).length;group.querySelector('[data-pick-group]').textContent=n===chips.length?'取消本教材显示的课次':'选择本教材显示的课次';});
 const descriptions=[];for(const b of selectedBooks()){const ls=b.lessons.filter(l=>selectedLessons.has(selectedKey(b.id,l.id)));if(ls.length)descriptions.push(`${b.grade} · ${b.name}：${ls.map(l=>l.title).join('、')}`)}
 $('#selectionPreview').textContent=count?`将更新 ${count} 课：${descriptions.join('；')}`:'尚未选择课次。先点上方课号，再选择要更新的项目和状态。';
}

function batchOptions(){const field=$('#batchField').value,el=$('#batchStatus');el.innerHTML='<option value="">请选择状态</option>'+(field==='overall'?overallOptions(''):'<option value="auto">恢复自动检查</option>'+statusOptions(''));el.value='';updateSelection()}

function addExtra(name='',status='unknown'){const div=document.createElement('div');div.className='extra-row';div.innerHTML=`<label>材料名称<input class="extra-name" required maxlength="100" value="${esc(name)}" placeholder="例如 教师手册"></label><label>状态<select class="extra-status">${statusOptions(status)}</select></label><button type="button" class="secondary remove-extra">移除</button>`;$('#extraMaterials').append(div)}
function openEdit(bid,lid){const b=data.books.find(x=>x.id===bid),l=b?.lessons.find(x=>x.id===lid);if(!l)return;editing={bid,lid};$('#editTitle').textContent=l.title;$('#editContext').textContent=`${b.term} · ${b.grade} · ${b.name}`;$('#editStatuses').innerHTML=types.map(([k,n])=>`<label>${n}<select name="${k}"><option value="auto" ${manualValue(l,k)===null?'selected':''}>自动检查（${labels[scanFor(b,l)?.[k]?.length?'found':'unknown']}）</option>${statusOptions(manualValue(l,k))}</select></label>`).join('');$('#extraMaterials').innerHTML='';(l.extras||[]).forEach(x=>addExtra(x.name,x.status));const f=$('#editForm');$('#legacyScheduleField').hidden=!!planForBook(b);for(const k of ['title','schedule','next','note','evidence'])f.elements[k].value=l[k]||'';f.elements.lessonNumber.value=lessonNumber(l)||'';f.elements.overall.value=l.overall||'unknown';f.elements.archived.checked=!!l.archived;$('#editor').showModal()}
function focusRow(bid,lid){const el=[...document.querySelectorAll('.row-edit')].find(x=>x.dataset.edit===`${bid}|${lid}`);(el||$('#resetFilters')).focus()}
term.addEventListener('change',()=>{selectors({term:term.value,grade:'all',book:'all'});render()});grade.addEventListener('change',()=>{selectors({term:term.value,grade:grade.value,book:'all'});render()});book.addEventListener('change',render);filter.addEventListener('change',render);materialFilter.addEventListener('change',render);auditFilter.addEventListener('change',render);search.addEventListener('input',render);$('#showArchived').addEventListener('change',()=>{selectors();render()});
$('#list').addEventListener('change',e=>{
 const el=e.target;if(el.dataset.select){if(el.checked)selectedLessons.add(el.dataset.select);else selectedLessons.delete(el.dataset.select);updateSelection();return}
 if(!el.dataset.quick)return;const [bid,lid,field]=el.dataset.quick.split('|'),next=structuredClone(data),l=next.books.find(b=>b.id===bid)?.lessons.find(x=>x.id===lid);if(!l)return;setStatus(l,field,el.value);const ok=save(next);if(!ok)notice('状态未保存。'+$('#notice').textContent.replace('表单仍保留输入。','').replace('请复制当前输入，刷新后重新填写；','请刷新后重新选择状态；'));render();if(ok){const target=[...document.querySelectorAll('[data-quick]')].find(x=>x.dataset.quick===el.dataset.quick);(target||$('#resetFilters')).focus()} });
$('#lessonPicker').addEventListener('click',e=>{const chip=e.target.closest('[data-pick]');if(chip){const group=chip.closest('[data-picker-group]'),chips=[...group.querySelectorAll('[data-pick]')],index=chips.indexOf(chip),select=chip.getAttribute('aria-pressed')!=='true';if(e.shiftKey&&pickerAnchor?.book===group.dataset.pickerGroup){const first=Math.min(index,pickerAnchor.index),last=Math.max(index,pickerAnchor.index);chips.slice(first,last+1).forEach(x=>select?selectedLessons.add(x.dataset.pick):selectedLessons.delete(x.dataset.pick))}else{select?selectedLessons.add(chip.dataset.pick):selectedLessons.delete(chip.dataset.pick)}pickerAnchor={book:group.dataset.pickerGroup,index};updateSelection();return}const toggle=e.target.closest('[data-pick-group]');if(toggle){const chips=[...toggle.closest('[data-picker-group]').querySelectorAll('[data-pick]')],select=chips.some(x=>!selectedLessons.has(x.dataset.pick));chips.forEach(x=>select?selectedLessons.add(x.dataset.pick):selectedLessons.delete(x.dataset.pick));pickerAnchor=null;updateSelection()}});
$('#clearSelection').addEventListener('click',()=>{selectedLessons.clear();pickerAnchor=null;updateSelection()});
$('#selectVisible').addEventListener('change',e=>{document.querySelectorAll('[data-pick]').forEach(box=>{if(e.target.checked)selectedLessons.add(box.dataset.pick);else selectedLessons.delete(box.dataset.pick)});pickerAnchor=null;updateSelection()});
$('#batchField').addEventListener('change',batchOptions);$('#batchStatus').addEventListener('change',updateSelection);batchOptions();
$('#applyBatch').addEventListener('click',()=>{if(!selectedLessons.size||!$('#batchStatus').value)return;const next=structuredClone(data),field=$('#batchField').value,value=$('#batchStatus').value;for(const b of next.books)for(const l of b.lessons)if(selectedLessons.has(selectedKey(b.id,l.id)))setStatus(l,field,value);const count=selectedLessons.size;if(!save(next))return;selectedLessons.clear();pickerAnchor=null;render();$('#saved').textContent=`已保存 ${count} 课的批量更新`});
$('#list').addEventListener('click',e=>{const el=e.target.closest('[data-edit]');if(el){const [b,l]=el.dataset.edit.split('|');openEdit(b,l)}});
document.addEventListener('click',e=>{const id=e.target.dataset.close;if(id)document.getElementById(id).close()});
$('#addMaterial').addEventListener('click',()=>{if($('#extraMaterials').children.length<30)addExtra();else notice('每课最多添加 30 项其他材料。')});$('#extraMaterials').addEventListener('click',e=>{if(e.target.matches('.remove-extra'))e.target.closest('.extra-row').remove()});
$('#editForm').addEventListener('submit',e=>{e.preventDefault();const f=e.currentTarget,next=structuredClone(data),l=next.books.find(b=>b.id===editing.bid)?.lessons.find(x=>x.id===editing.lid);if(!l)return;l.manualStatus={};for(const [k] of types){const value=f.elements[k].value;if(value!=='auto'){l.manualStatus[k]=value;l.status[k]=value}}l.lessonNumber=f.elements.lessonNumber.value?Number(f.elements.lessonNumber.value):null;for(const k of ['title','schedule','next','note','evidence'])l[k]=f.elements[k].value.trim();if(!l.title)return;if(l.evidence&&!safeLink(l.evidence)){notice('链接请使用 http(s) 地址或以 ../、./ 开头的相对路径。');return}l.extras=[...$('#extraMaterials').querySelectorAll('.extra-row')].map(row=>({name:row.querySelector('.extra-name').value.trim(),status:row.querySelector('.extra-status').value}));if(l.extras.some(x=>!x.name)){notice('请填写其他材料名称，或移除该项。');return}l.overall=f.elements.overall.value;l.archived=f.elements.archived.checked;l.updatedAt=new Date().toISOString();if(!save(next))return;$('#editor').close();render();focusRow(editing.bid,editing.lid)});
$('#addBook').addEventListener('click',()=>{$('#setupForm').reset();$('#setup').showModal()});
$('#setupForm').addEventListener('submit',e=>{e.preventDefault();const f=e.currentTarget,t=f.elements.term.value.trim(),g=f.elements.grade.value.trim(),n=f.elements.book.value.trim(),textbookId=f.elements.textbookId.value.trim(),count=Number(f.elements.count.value);if(textbookId&&!/^[a-z0-9-]{1,80}$/.test(textbookId)){notice('教材目录名称只能使用小写字母、数字和连字符。');return}if(!t||!g||!n||[t,g,n].includes('all'))return;if(data.books.some(b=>b.term===t&&b.grade===g&&b.name===n)){notice('这个学期、年级和教材已经存在。');return}const next=structuredClone(data),lessons=Array.from({length:count},(_,i)=>({id:uid(),title:`第${i+1}课`,lessonNumber:i+1,schedule:'',status:{slides:'unknown',online:'unknown',assessment:'unknown'},next:'',note:'',updatedAt:null}));next.books.push({id:uid(),term:t,grade:g,name:n,textbookId,lessons});if(!save(next))return;selectors({term:t,grade:g,book:n});filter.value='all';materialFilter.value='all';auditFilter.value='all';search.value='';$('#setup').close();render()});
$('#editBook').addEventListener('click',()=>{const b=selectedBooks()[0];if(!b)return;const f=$('#bookForm');f.elements.term.value=b.term;f.elements.grade.value=b.grade;f.elements.book.value=b.name;f.elements.textbookId.value=textbookId(b);f.elements.archived.checked=!!b.archived;$('#bookEditor').showModal()});
$('#bookForm').addEventListener('submit',e=>{e.preventDefault();const original=selectedBooks()[0],f=e.currentTarget,t=f.elements.term.value.trim(),g=f.elements.grade.value.trim(),n=f.elements.book.value.trim(),id=f.elements.textbookId.value.trim();if(id&&!/^[a-z0-9-]{1,80}$/.test(id)){notice('教材目录名称只能使用小写字母、数字和连字符。');return}if(!original||!t||!g||!n||[t,g,n].includes('all'))return;if(data.books.some(x=>x.id!==original.id&&x.term===t&&x.grade===g&&x.name===n)){notice('这个学期、年级和教材已经存在。');return}const next=structuredClone(data),b=next.books.find(x=>x.id===original.id);const linked=next.schedules.find(p=>p.term===original.term&&p.grade===original.grade&&p.book===original.name);if(linked){if(next.schedules.some(p=>p!==linked&&p.term===t&&p.grade===g&&p.book===n)){notice('修改后的教材与现有课程安排冲突。');return}Object.assign(linked,{term:t,grade:g,book:n})}Object.assign(b,{term:t,grade:g,name:n,textbookId:id,archived:f.elements.archived.checked});if(!save(next))return;selectors({term:t,grade:g,book:n});$('#bookEditor').close();render()});
$('#addLesson').addEventListener('click',()=>{if(selectedBooks().length!==1)return;$('#lessonForm').reset();$('#newLesson').showModal()});
$('#lessonForm').addEventListener('submit',e=>{e.preventDefault();const f=e.currentTarget,original=selectedBooks()[0],title=f.elements.title.value.trim();if(!original||!title)return;const next=structuredClone(data),b=next.books.find(x=>x.id===original.id);b.lessons.push({id:uid(),title,schedule:f.elements.schedule.value.trim(),status:{slides:'unknown',online:'unknown',assessment:'unknown'},next:'',note:'',updatedAt:null});if(!save(next))return;$('#newLesson').close();render()});
$('#export').addEventListener('click',()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));a.download=`教材进度备份-${new Date().toISOString().slice(0,10)}.json`;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)});
$('#importButton').addEventListener('click',()=>$('#import').click());
$('#import').addEventListener('change',async e=>{const file=e.target.files[0];if(!file)return;try{if(file.size>10_000_000)throw Error('文件超过 10 MB');const next=JSON.parse(await file.text());if(next.schedules===undefined)next.schedules=structuredClone(data.schedules);if(!validate(next))throw Error('备份格式不正确，或存在重复的教材 / 课次 ID');if(storageConflict())throw Error('另一页面已更改记录，请刷新后再导入');if(!confirm(localService?'导入将替换本地数据文件中的全部记录。当前数据会保留上一版备份，建议先导出。确定继续吗？':'导入将替换本浏览器中的全部教材进度。请先导出当前备份，确定继续吗？'))return;if(storageConflict())throw Error('另一页面已更改记录，请刷新后再导入');correctSeed(next);if(storageError&&localService)throw Error('本地数据文件无法读取，请先恢复备份');if(storageError&&!localService)storageError='';if(!save(next))throw Error('无法保存导入的数据，请查看页面提示');corrected=false;selectors({term:data.books[0]?.term,grade:'all',book:'all'});filter.value='all';materialFilter.value='all';auditFilter.value='all';search.value='';render();$('#saved').textContent='备份已导入并保存';}catch(err){alert(`导入失败：${err.message}`)}finally{e.target.value=''}});
window.addEventListener('storage',e=>{if(e.key===KEY&&e.newValue!==baseline)notice('另一个页面已更改记录。请刷新后查看最新数据；当前表单输入请先复制保存。')});
selectors({term:'2026 秋季学期',grade:'all',book:'all'});render();
if(localService){
 $('#modeInfo').textContent='本机自动检查已启用 · 手动状态保存在本机';
 async function refreshScan(){try{const response=await fetch('/api/scan',{cache:'no-store'});if(!response.ok)throw Error('无法读取扫描结果');const next=await response.json();const changed=JSON.stringify(scanData?.books)!==JSON.stringify(next.books);scanData=next;$('#textbookOptions').innerHTML=next.catalog.map(id=>`<option value="${esc(id)}">`).join('');$('#modeInfo').textContent=`本机自动检查：${new Date(next.checkedAt).toLocaleString('zh-CN')} · 手动状态保存在本机`;if(changed){if(activeView==='batch'||document.querySelector('dialog[open], #list details[open]') || $('#list').contains(document.activeElement))scanPending=true;else{render();scanPending=false}}if(storageConflict())notice('另一个页面已更新记录；请刷新后继续编辑。')}catch(e){$('#modeInfo').textContent='自动检查失败：'+e.message+'。已保存的手动记录不受影响；请检查本地服务。';}}
 $('#refreshScan').addEventListener('click',refreshScan);const flushScan=()=>{if(scanPending&&activeView!=='batch'&&!document.querySelector('dialog[open], #list details[open]')&&!$('#list').contains(document.activeElement)){render();scanPending=false}};document.addEventListener('close',flushScan,true);document.addEventListener('toggle',flushScan,true);$('#list').addEventListener('focusout',()=>setTimeout(flushScan,0));refreshScan();setInterval(refreshScan,30000);
}else{$('#modeInfo').classList.add('legacy');$('#modeInfo').textContent='这是旧版本地文件视图，不能自动扫描。请双击“打开教材进度.command”使用新版；如本页有旧记录，请先导出备份，再在新版导入。';$('#refreshScan').disabled=true;}

