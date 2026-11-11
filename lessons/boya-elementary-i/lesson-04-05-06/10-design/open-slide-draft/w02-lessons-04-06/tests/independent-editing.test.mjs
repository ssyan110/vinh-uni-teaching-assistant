import { test } from 'node:test';
import assert from 'node:assert/strict';
import { parse } from '@babel/parser';
import { duplicateIndependentPage } from '../independent-duplicate.mjs';
import { removeIndependentElement } from '../element-delete.mjs';
const source = `function Page1() { return <div data-osd-stable-id="p"><span>First</span><div style={{background:'red'}} /></div>; }\nexport const notes = ['note'];\nexport default [Page1];`;
test('duplicate creates independent page and unique stable id and copies notes',()=>{
  const output=duplicateIndependentPage(source,0);
  assert.match(output,/function Page1Copy\(\)/); assert.match(output,/p-page1copy/); assert.match(output,/\[Page1, Page1Copy\]/); assert.match(output,/\['note', 'note'\]/); parse(output,{sourceType:'module',plugins:['jsx']});
  assert.match(duplicateIndependentPage(output,1),/function Page1CopyCopy\(\)/);
});
test('shared components and generated pages fail closed',()=>{
  assert.throws(()=>duplicateIndependentPage('function Page1(){return <Shared />}; export default [Page1];',0),/shared components/);
  assert.throws(()=>duplicateIndependentPage('const pages = makePages(); export default pages;',0),/supported page list/);
});
test('delete a nested element without altering its sibling',()=>{
  const ast=parse(source,{sourceType:'module',plugins:['jsx']}); const element=ast.program.body[0].body.body[0].argument.children[0];
  const out=removeIndependentElement(source,element.loc.start.line,element.loc.start.column,'span');
  assert.match(out,/visibility:/); assert.match(out,/>First<\/span>/); assert.match(out,/background:'red'/); parse(out,{sourceType:'module',plugins:['jsx']});
});
test('reject root, shared and stale selections',()=>{
  const root=parse(source,{sourceType:'module',plugins:['jsx']}).program.body[0].body.body[0].argument;
  assert.throws(()=>removeIndependentElement(source,root.loc.start.line,root.loc.start.column,'div'),/inside a slide/);
  const child=root.children[0];
  assert.throws(()=>removeIndependentElement(source.replace('[Page1]','[Page1, Page1]'),child.loc.start.line,child.loc.start.column,'span'),/shared/);
  assert.throws(()=>removeIndependentElement(source,child.loc.start.line,child.loc.start.column,'div'),/selection has changed/);
});
