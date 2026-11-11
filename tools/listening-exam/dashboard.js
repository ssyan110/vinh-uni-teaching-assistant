const el = id => document.getElementById(id);
let state, part = 0, item = 0, busy = false, timer;
const key = (p, n) => 'P' + (p + 1) + '-' + String(n + 1).padStart(2, '0');
const source = () => state.parts[part].items[item];
const dirty = () => state && el('editor').value !== source();
function stale(p, n) {
  return state.parts[p].items[n] !== state.recorded[p]?.items[n] ||
    JSON.stringify(state.settings) !== JSON.stringify(state.recordedSettings);
}
function mark(p, n) {
  if (stale(p, n)) return '待重新生成';
  return state.reviewed.includes(key(p, n)) ? '已审核' : '待审核';
}
const audioURL = (version, which) => '/audio/' + encodeURIComponent(version) + '/' + which;
function loadAudio(id, url) {
  const player = el(id);
  if (player.getAttribute('src') !== url) player.src = url;
}
function options(id, labels, selected) {
  el(id).replaceChildren(...labels.map((v,i) => new Option(v, i, false, i === selected)));
}
function controls() {
  const locked = busy || state.job.running;
  el('save').disabled = locked || !dirty();
  el('generate').disabled = locked || dirty();
  el('editor').readOnly = locked;
  el('review').disabled = locked || dirty() || stale(part,item);
  el('badge').textContent = dirty() ? '改字尚未保存' : mark(part,item);
  el('generate').textContent = state.job.running ? '正在生成全卷…' : '生成新版全卷';
}
function draw() {
  const parts = state.parts, t = parts[part], id = key(part,item);
  options('part', parts.map(p => p.title), part);
  el('queue').replaceChildren(...t.items.map((text,n) => {
    const b = document.createElement('button'), preview = document.createElement('span');
    b.textContent = String(n+1).padStart(2,'0') + '　' + mark(part,n);
    preview.className = 'preview'; preview.textContent = text.replace(/^[AB] /,'');
    b.append(preview); b.setAttribute('aria-current', String(item === n));
    b.onclick = () => navigate(part,n); return b;
  }));
  let done = 0, total = 0;
  parts.forEach((p,i) => p.items.forEach((_,n) => { total++; if (mark(i,n)==='已审核') done++; }));
  el('count').textContent = '全卷已审核 ' + done + ' / ' + total;
  el('progress').max = total; el('progress').value = done;
  el('comparison').hidden = !stale(part,item);
  el('oldText').textContent = state.recorded[part]?.items[item] || '本版尚无这一题的录音。';
  el('section').textContent = t.title + '　/　' + id;
  el('question').textContent = (part < 2 ? '第 ' + (item+1) + ' 题' : '对话 ' + (item+1));
  el('editor').value = source(); el('editor').rows = Math.min(12, Math.max(3, source().split('\n').length));
  el('role').textContent = part >= 2 ? '每行一句，A 为女声，B 为男声。' : '';
  el('review').textContent = mark(part,item)==='已审核' ? '撤销本题审核' : '标记已审核';
  el('position').textContent = (item+1) + ' / ' + t.items.length;
  el('prev').disabled = part===0 && item===0;
  el('next').disabled = part===parts.length-1 && item===t.items.length-1;
  loadAudio('clip',audioURL(state.version,id)); loadAudio('full',audioURL(state.version,'full'));
  el('edition').textContent = state.version;
  el('settings').textContent = Object.entries(state.settings).map(([k,v]) => k+' '+v).join('　·　');
  options('history',state.versions,0); historyAudio();
  controls();
}
function historyAudio() {
  const url = audioURL(state.versions[Number(el('history').value)],'full');
  loadAudio('old',url); el('download').href = url;
}
function navigate(p,n) {
  if (busy || dirty()) {
    el('part').value = part; el('message').textContent = '请先保存本题修改。'; return;
  }
  part=p; item=n; el('message').textContent=''; draw();
}
function step(delta) {
  let p=part,n=item+delta;
  if (n<0) {p--; n=state.parts[p].items.length-1;}
  else if (n>=state.parts[p].items.length) {p++; n=0;}
  navigate(p,n);
}
async function request(path, body) {
  const res=await fetch(path,body ? {method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({...body,rev:state.rev,version:state.version})} : {});
  const s=await res.json(); if (!res.ok) throw Error(s.error || res.statusText); return s;
}
function monitor() {
  clearTimeout(timer);
  if(state.job.running) timer=setTimeout(refresh,1500);
}
async function refresh() {
  try {
    const wasRunning=state?.job.running;
    state=await request('/api/state'); draw();
    el('message').textContent=state.job.error || (state.job.running ? '正在合成四个部分。完成后会自动载入新版。' :
      wasRunning ? '新版已生成，可以开始试听。' : '');
    monitor();
  } catch(e) {el('message').textContent=e.message; if(state?.job.running) monitor();}
}
async function action(path,body,message) {
  if(busy) return;
  busy=true; controls();
  try {
    state=await request(path,{p:part,n:item,...body}); draw();
    el('message').textContent=message; monitor();
  } catch(e) {el('message').textContent=e.message;}
  finally {busy=false; controls();}
}
el('editor').oninput=controls;
el('part').onchange=e=>navigate(Number(e.target.value),0);
el('history').onchange=historyAudio;
el('prev').onclick=()=>step(-1); el('next').onclick=()=>step(1);
el('save').onclick=()=>action('/save',{text:el('editor').value},'原稿已保存。生成新版全卷后可审核新录音。');
el('review').onclick=()=>action('/review',{checked:mark(part,item)!=='已审核'},'审核记录已保存。');
el('generate').onclick=()=>action('/generate',{},'正在生成全卷，完成后会自动载入新版。');
window.addEventListener('beforeunload',e=>{if(dirty()){e.preventDefault(); e.returnValue='';}});
for(const audio of document.querySelectorAll('audio')) audio.onplay=()=>{
  for(const other of document.querySelectorAll('audio')) if(other!==audio) other.pause();
};
refresh();
