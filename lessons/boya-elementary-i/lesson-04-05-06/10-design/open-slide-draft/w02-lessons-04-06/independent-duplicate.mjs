import { parse } from '@babel/parser';
import fs from 'node:fs/promises';
import path from 'node:path';

// Duplicate only pages whose editable JSX is local to the page definition.
// Shared React components require a deeper clone and must never be silently linked.
export function duplicateIndependentPage(source, index) {
  let ast;
  try { ast = parse(source, { sourceType: 'module', plugins: ['typescript', 'jsx'] }); }
  catch { throw new Error('Cannot parse this deck. No changes were made.'); }
  const body = ast.program.body;
  const exp = body.find(n => n.type === 'ExportDefaultDeclaration');
  const arr = exp?.declaration;
  if (arr?.type !== 'ArrayExpression' || !Number.isInteger(index) || !arr.elements[index]) throw new Error('This deck does not use a supported page list.');
  const selected = arr.elements[index];
  if (selected.type !== 'Identifier') throw new Error('This page does not have an independent named definition.');
  const name = selected.name;
  let declaration, nameNode;
  for (const statement of body) {
    const node = statement.type === 'ExportNamedDeclaration' ? statement.declaration : statement;
    if (node?.type === 'FunctionDeclaration' && node.id?.name === name) { declaration = node; nameNode = node.id; break; }
    if (node?.type === 'VariableDeclaration' && node.declarations.length === 1 && node.declarations[0].id.type === 'Identifier' && node.declarations[0].id.name === name && ['ArrowFunctionExpression','FunctionExpression'].includes(node.declarations[0].init?.type)) { declaration = node; nameNode = node.declarations[0].id; break; }
  }
  if (!declaration) throw new Error('This page uses a shared or generated definition and cannot be duplicated safely.');
  let unsupported = false;
  const idValues = [];
  function walk(node) {
    if (!node || typeof node !== 'object') return;
    if (node.type === 'JSXOpeningElement' && node.name.type === 'JSXIdentifier' && /^[A-Z]/.test(node.name.name)) unsupported = true;
    if (node.type === 'JSXOpeningElement' && node.name.type === 'JSXMemberExpression') unsupported = true;
    if (node.type === 'JSXAttribute' && node.name?.name === 'data-osd-stable-id' && node.value?.type === 'StringLiteral') idValues.push(node.value);
    for (const [key,value] of Object.entries(node)) if (!['loc','start','end','extra','tokens','comments'].includes(key)) { if (Array.isArray(value)) value.forEach(walk); else if (value && typeof value === 'object') walk(value); }
  }
  walk(declaration);
  if (unsupported) throw new Error('This page uses shared components; independent duplication is not supported yet.');
  let copyName = name + 'Copy', i = 2;
  const identifiers = new Set();
  function collect(n) { if (!n || typeof n !== 'object') return; if (n.type === 'Identifier') identifiers.add(n.name); for (const [k,v] of Object.entries(n)) if (!['loc','start','end','extra'].includes(k)) { if (Array.isArray(v)) v.forEach(collect); else if (v && typeof v === 'object') collect(v); } }
  collect(ast.program);
  while (identifiers.has(copyName)) copyName = name + 'Copy' + i++;
  const suffix = '-' + copyName.toLowerCase();
  const edits = [{start:nameNode.start,end:nameNode.end,text:copyName}, ...idValues.map(n=>({start:n.start,end:n.end,text:JSON.stringify(n.value+suffix)}))];
  let clone = source.slice(declaration.start,declaration.end);
  for (const edit of edits.sort((a,b)=>b.start-a.start)) clone = clone.slice(0,edit.start-declaration.start)+edit.text+clone.slice(edit.end-declaration.start);
  const changes = [{start:declaration.end,end:declaration.end,text:'\n\n'+clone},{start:selected.end,end:selected.end,text:', '+copyName}];
  const notesDecl = body.filter(n=>n.type==='ExportNamedDeclaration').flatMap(n=>n.declaration?.type==='VariableDeclaration'?n.declaration.declarations:[]).find(n=>n.id?.name==='notes');
  if (notesDecl) {
    const notes = notesDecl.init;
    if (notes?.type !== 'ArrayExpression' || notes.elements.some(n=>!n)) throw new Error('This deck has unsupported notes; no changes were made.');
    if (notes.elements[index]) changes.push({start:notes.elements[index].end,end:notes.elements[index].end,text:', '+source.slice(notes.elements[index].start, notes.elements[index].end)});
  }
  let result=source;
  for (const edit of changes.sort((a,b)=>b.start-a.start)) result=result.slice(0,edit.start)+edit.text+result.slice(edit.end);
  return result;
}

export function independentDuplicatePlugin(workspace) {
  const slidesRoot=path.join(workspace,'slides');
  return {name:'vinh-independent-duplicate', enforce:'pre', configureServer(server) {
    server.middlewares.use(async (req,res,next)=>{
      const m = (req.url || '').match(/^\/__slides\/([a-z0-9_-]+)\/pages\/(\d+)\/duplicate(?:\?.*)?$/i);
      if (!m || req.method !== 'POST') return next();
      const send=(status,message)=>{res.statusCode=status;res.setHeader('Content-Type','application/json');res.end(JSON.stringify(message));};
      try {
        const origin=req.headers.origin, host=req.headers.host;
        if (!origin || origin !== `http://${host}` || req.headers['sec-fetch-site']==='cross-site') return send(403,{error:'Invalid request origin'});
        const root=await fs.realpath(slidesRoot), entry=await fs.realpath(path.join(root,m[1],'index.tsx'));
        if (!entry.startsWith(root+path.sep) || entry !== path.join(root,m[1],'index.tsx')) return send(400,{error:'Invalid deck path'});
        const source=await fs.readFile(entry,'utf8');
        const updated=duplicateIndependentPage(source,Number(m[2]));
        await fs.writeFile(entry,updated,'utf8');
        return send(200,{ok:true,slideId:m[1],index:Number(m[2])});
      } catch(error) { return send(422,{error:error.message || 'Could not duplicate page'}); }
    });
    server.middlewares.use('/__independent_duplicate_health',(_req,res)=>{res.end('vinh-independent-duplicate-v1');});
  }};
}
