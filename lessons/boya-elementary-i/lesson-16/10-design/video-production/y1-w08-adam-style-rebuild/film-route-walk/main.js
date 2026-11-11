import * as T from 'three';
const W=1280,H=720,renderer=new T.WebGLRenderer({canvas:document.querySelector('#view'),antialias:true,alpha:false,preserveDrawingBuffer:true});
renderer.setSize(W,H,false);renderer.setPixelRatio(1);renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.08;
const scene=new T.Scene();scene.background=new T.Color('#f2e6cf');
const camera=new T.OrthographicCamera(-8,8,4.5,-4.5,.1,100);camera.position.set(0,5.0,15);camera.lookAt(0,1.4,0);
scene.add(new T.HemisphereLight('#fff5e2','#a4876c',2.2));let lamp=new T.DirectionalLight('#fff1d8',3.4);lamp.position.set(-5,10,9);scene.add(lamp);let fill=new T.DirectionalLight('#c6e8ea',1.0);fill.position.set(7,5,-5);scene.add(fill);
const mat=(color,roughness=.75)=>new T.MeshStandardMaterial({color,roughness});
const M={cream:mat('#f6e9d2'),brown:mat('#a46e49'),grey:mat('#929b9a'),pink:mat('#e8a9a0'),dark:mat('#293331'),white:mat('#fff8e9'),red:mat('#a85646'),blue:mat('#7298a7'),wood:mat('#a77351'),gold:mat('#e4b24f'),green:mat('#a6b79a'),floor:mat('#e5d1ad'),glass:mat('#d5e8e2')};
const sphere=new T.SphereGeometry(1,32,24);
function ball(parent,m,x,y,z,sx,sy,sz){let o=new T.Mesh(sphere,m);o.position.set(x,y,z);o.scale.set(sx,sy,sz);parent.add(o);return o}
function box(parent,m,x,y,z,sx,sy,sz){let o=new T.Mesh(new T.BoxGeometry(sx,sy,sz),m);o.position.set(x,y,z);parent.add(o);return o}
function animal(kind,color,clothes){let root=new T.Group(),body=new T.Group();root.add(body);ball(body,clothes,0,1.15,0,.67,.83,.39);ball(body,color,0,2.35,0,.85,.78,.57);
 if(kind==='rabbit'){for(let s of [-1,1]){let ear=ball(body,color,s*.48,3.26,-.05,.22,.78,.16);ear.rotation.z=-s*.14;let e=ball(body,M.pink,s*.48,3.28,.10,.12,.56,.07);e.rotation.z=-s*.14}}
 if(kind==='bear'){for(let s of [-1,1]){ball(body,color,s*.68,2.97,-.07,.30,.30,.21);ball(body,M.pink,s*.69,2.98,.10,.15,.15,.07)}}
 if(kind==='cat'){for(let s of [-1,1]){let ear=new T.Mesh(new T.ConeGeometry(.31,.69,4),color);ear.position.set(s*.6,3.04,0);ear.rotation.z=-s*.12;body.add(ear);let inner=new T.Mesh(new T.ConeGeometry(.15,.33,4),M.pink);inner.position.set(s*.6,3.05,.17);body.add(inner)}}
 for(let s of [-1,1]){ball(body,M.white,s*.30,2.43,.505,.22,.26,.09);ball(body,M.dark,s*.30,2.43,.58,.11,.16,.06);ball(body,M.white,s*.265,2.49,.633,.035,.05,.02);ball(body,M.pink,s*.49,2.13,.49,.15,.07,.04)}
 ball(body,M.white,0,2.05,.50,.35,.22,.15);ball(body,M.dark,0,2.20,.65,.085,.06,.04);const mouth=ball(body,M.red,0,1.99,.65,.11,.045,.025);
 const arms=[],legs=[];for(let s of [-1,1]){let pivot=new T.Group();pivot.position.set(s*.58,1.54,.02);body.add(pivot);ball(pivot,clothes,s*.19,-.24,0,.22,.39,.22);ball(pivot,color,s*.25,-.52,.05,.20,.19,.19);arms.push(pivot);const leg=new T.Group();leg.position.set(s*.35,.60,0);body.add(leg);ball(leg,color,0,-.26,0,.25,.40,.25);ball(leg,M.dark,0,-.50,.14,.28,.15,.33);legs.push(leg)}
 return {root,body,arms,legs,mouth};}
const rabbit=animal('rabbit',M.cream,M.blue),bear=animal('bear',M.brown,M.green),cat=animal('cat',M.grey,M.red);scene.add(rabbit.root,bear.root,cat.root);
// The call uses the same bear model in a separate circular camera, not a second character.
const callRenderer=new T.WebGLRenderer({canvas:document.querySelector('#call-view'),antialias:true,alpha:true,preserveDrawingBuffer:true});callRenderer.setSize(152,152,false);callRenderer.setPixelRatio(1);callRenderer.outputColorSpace=T.SRGBColorSpace;callRenderer.toneMapping=T.ACESFilmicToneMapping;callRenderer.toneMappingExposure=1.08;
const callScene=new T.Scene();callScene.add(new T.HemisphereLight('#fff5e2','#a4876c',2.2));const callLight=new T.DirectionalLight('#fff1d8',3.4);callLight.position.set(-5,10,9);callScene.add(callLight);
const callBear=bear.root.clone(true);callBear.position.set(0,0,0);callScene.add(callBear);const callCamera=new T.OrthographicCamera(-1.08,1.08,1.08,-1.08,.1,50);callCamera.position.set(0,2.35,9);callCamera.lookAt(0,2.35,0);
function draw(){renderer.render(scene,camera);callBear.children[0].rotation.copy(bear.body.rotation);callRenderer.render(callScene,callCamera)}
const worlds=[];for(let i=0;i<4;i++){const g=new T.Group();scene.add(g);worlds.push(g);box(g,M.floor,0,-.15,-1,30,.28,12)}
// School entrance: framed window and entrance, rendered as a compact set.
let g=worlds[0];box(g,mat('#d7ddd0'),0,2.7,-3.4,22,6,.25);box(g,mat('#9fb7ac'),-4.8,2.4,-3.1,3.7,3.7,.2);box(g,M.wood,4.2,2.1,-3.0,2.9,4.1,.25);box(g,M.glass,4.2,2.3,-2.8,2.4,3.1,.08);box(g,M.wood,4.2,2.3,-2.68,.08,3.1,.09);box(g,M.wood,4.2,2.3,-2.66,2.4,.08,.09);
// Restaurant counter and two takeout containers.
g=worlds[1];box(g,mat('#e8d0ac'),0,2.7,-3.4,22,6,.25);box(g,M.wood,0,.74,.65,12,1.35,1.1);box(g,mat('#d2a479'),0,1.47,.63,12,.17,1.2);for(let i=0;i<2;i++){box(g,M.white,-.55+i*1.1,1.67,.6,.9,.32,.65);box(g,mat('#d8cab5'),-.55+i*1.1,1.86,.6,.94,.09,.69)}
// Crossroads with distant bookshop; arrow points screen right as rabbit faces forward.
g=worlds[2];box(g,mat('#cbded5'),0,2.7,-3.4,22,6,.25);box(g,M.wood,4.8,2.1,-3.0,4,4,.25);box(g,M.glass,4.8,2.2,-2.8,3.4,2.9,.1);for(let i=0;i<6;i++)box(g,i%2?M.red:M.blue,3.4+i*.5,1.55,-2.65,.3,1.2,.15);
// Home table, two bowls and teapot.
g=worlds[3];box(g,mat('#e4d6bd'),0,2.7,-3.4,22,6,.25);box(g,M.wood,4.5,2.5,-3.0,3.6,3,.2);box(g,M.glass,4.5,2.5,-2.85,3.2,2.6,.08);box(g,M.wood,0,.75,.65,10,1.2,1.1);box(g,mat('#d2a479'),0,1.4,.65,10,.13,1.2);for(let x of [-1.3,1.3])ball(g,M.white,x,1.57,.55,.43,.20,.30);ball(g,mat('#c8874a'),0,1.67,.45,.35,.30,.30);
// Scene detail is kept behind the speakers and the subtitle area.
const leaf=mat('#8da88c'),leafLight=mat('#b5c7a0'),bark=mat('#997052'),pot=mat('#c78261'),paper=mat('#f6ead5');
function tree(parent,x,z){box(parent,bark,x,1.15,z,.24,2.3,.24);for(const [dx,dy,s] of [[0,2.6,.72],[-.45,2.37,.56],[.5,2.42,.6],[.08,3.05,.58]])ball(parent,dx<0?leafLight:leaf,x+dx,dy,z,s,s*.8,s*.6)}
function plant(parent,x,z){box(parent,pot,x,.36,z,.62,.65,.48);box(parent,bark,x,.90,z,.07,.7,.07);for(let s of [-1,1]){let l=ball(parent,leaf,x+s*.23,1.12,z,.30,.14,.11);l.rotation.z=s*.5}}
tree(worlds[0],-6.3,-2.7);plant(worlds[0],6.5,-2.7);
// Shop window: warm pendant lights, bamboo steamer and rising steam.
for(const x of [-5.5,0,5.5]){box(worlds[1],M.wood,x,4.4,-2.6,.06,.8,.06);ball(worlds[1],M.gold,x,3.95,-2.6,.38,.20,.25)}
const steam=[];for(let i=0;i<3;i++){let s=ball(worlds[1],paper,-3.9+i*.27,1.9+i*.22,-.1,.10,.12,.05);steam.push(s)}
ball(worlds[1],M.wood,-3.65,1.62,.1,.75,.16,.40);ball(worlds[1],M.gold,-3.65,1.73,.1,.68,.10,.37);
tree(worlds[2],-6.3,-2.6);plant(worlds[2],6.7,-2.7);
// At home: picture frame, houseplant and wall shelf.
box(worlds[3],M.wood,-5.1,3.1,-2.9,2.0,1.45,.15);box(worlds[3],M.glass,-5.1,3.1,-2.78,1.7,1.15,.04);plant(worlds[3],-6.5,-2.7);
box(worlds[3],M.wood,1.1,3.4,-2.85,3.1,.12,.35);for(let i=0;i<5;i++)box(worlds[3],i%2?M.red:M.blue,.05+i*.38,3.72,-2.7,.23,.53,.15);
const caps=document.querySelector('#captions'),location=document.querySelector('.location');const labels=['学校门口','饺子店','第一个路口','小林的新家'];const tl=gsap.timeline({paused:true,onUpdate:draw});
worlds.forEach((w,i)=>tl.set(w,{visible:i===0},0));
let sceneStarts=[0,31.5,62.5,97];for(let k=0;k<4;k++){let t=sceneStarts[k];worlds.forEach((w,i)=>tl.set(w,{visible:i===k},t));tl.set(location,{textContent:labels[k]},t);tl.set(rabbit.root.position,{x:-2.4,y:0,z:k===1?1.3:0},t);tl.set(bear.root.position,{x:2.5,y:0,z:0},t);tl.set(cat.root.position,{x:2.5,y:0,z:-.9},t);tl.set(rabbit.root,{visible:true},t);tl.set(bear.root,{visible:k!==1},t);tl.set(cat.root,{visible:k===1},t);}
// During the call Xiao Lin stays in the inset; he appears by the bookshop when he waves.
tl.set(bear.root,{visible:false},62.5);tl.set(bear.root,{visible:true},90.1);
tl.set('.call',{visibility:'visible'},63.65);tl.to('.call',{opacity:1,duration:.32,ease:'sine.out'},63.65);tl.to('.call',{opacity:0,duration:.3},92.15);tl.set('.call',{visibility:'hidden'},92.46);
tl.set('.route',{visibility:'visible'},73.7);tl.to('.route',{opacity:1,duration:.35,ease:'sine.out'},73.7);tl.set('.arrowtext',{opacity:0},0);tl.to('.arrowtext',{opacity:1,duration:.3},79.85);tl.to('.route-line',{strokeDashoffset:0,duration:2.3,ease:'sine.inOut'},79.95);tl.to('.arrow-head',{opacity:1,duration:.25},82);tl.set('.route-dot',{opacity:1},80);tl.to('.route-dot',{attr:{cx:510},duration:3.1,ease:'sine.inOut'},80.1);tl.to('.route',{opacity:0,duration:.35},89.4);tl.set('.route',{visibility:'hidden'},89.76);
// A brief warm dissolve happens in the pauses between dialogue scenes.
for(const t of sceneStarts.slice(1)){tl.fromTo('.transition',{opacity:0},{opacity:1,duration:.24,ease:'sine.inOut',immediateRender:false},t-.24);tl.to('.transition',{opacity:0,duration:.38,ease:'sine.out'},t)}
for(const [i,s] of steam.entries()){for(let t=33+i*.45;t<60;t+=4){tl.fromTo(s.position,{y:1.9+i*.22},{y:2.5+i*.22,duration:2.2,ease:'sine.out',immediateRender:false},t)}}
for(const c of window.CUES){let d=document.createElement('div');d.className='cap';d.textContent=c['台词'];caps.appendChild(d);let a=c['开始秒'],b=c['结束秒'],actor=c['角色']==='小安'?rabbit:c['角色']==='小林'?bear:cat;tl.set(d,{opacity:1},a);tl.set(d,{opacity:0},b);tl.to(actor.body.rotation,{z:c['角色']==='小安'?-.045:.045,y:c['角色']==='小安'?.10:-.10,duration:.45,ease:'sine.out'},a);tl.to(actor.arms[c['角色']==='小安'?1:0].rotation,{z:c['角色']==='小安'?-.8:.8,duration:.55,ease:'sine.out'},a+.18);tl.to(actor.arms[c['角色']==='小安'?1:0].rotation,{z:0,duration:.6,ease:'sine.inOut'},Math.max(a+.9,b-.7));tl.to(actor.body.rotation,{z:0,y:0,duration:.45},b-.4);for(let t=a+.3;t<b-.2;t+=.5){tl.to(actor.mouth.scale,{y:.085,duration:.18,yoyo:true,repeat:1},t)} }
// These beats change spatial relationships in addition to conversational gestures.
tl.to(rabbit.root.position,{x:-.9,duration:2,ease:'sine.inOut'},80.5);
tl.to(rabbit.body.rotation,{y:.55,duration:.5},80.6);
tl.to(rabbit.body.rotation,{y:0,duration:.5},83.1);
// Alternating feet make the two route movements read as steps rather than a glide.
for(const [start,count] of [[80.5,4],[93.1,3]]){for(let i=0;i<count;i++){let t=start+i*.43;tl.to(rabbit.legs[0].rotation,{x:i%2?.55:-.55,duration:.20,ease:'sine.inOut'},t);tl.to(rabbit.legs[1].rotation,{x:i%2?-.55:.55,duration:.20,ease:'sine.inOut'},t);tl.to(rabbit.body.position,{y:.07,duration:.19,yoyo:true,repeat:1,ease:'sine.inOut'},t)}let stop=start+count*.43;tl.to(rabbit.legs[0].rotation,{x:0,duration:.16},stop);tl.to(rabbit.legs[1].rotation,{x:0,duration:.16},stop)}
tl.to(bear.arms[0].rotation,{z:1.0,duration:.45,yoyo:true,repeat:3},90.1);
tl.to(rabbit.root.position,{x:.1,duration:1.7,ease:'sine.inOut'},93.1);
tl.fromTo('.progress',{scaleX:0},{scaleX:1,duration:129.55,ease:'none'},0);tl.set({}, {},129.55);window.__timelines.main=tl;draw();
