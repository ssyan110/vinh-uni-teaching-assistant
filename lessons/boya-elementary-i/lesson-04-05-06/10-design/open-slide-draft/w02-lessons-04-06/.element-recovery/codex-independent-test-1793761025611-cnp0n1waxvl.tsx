import React from 'react';
export const meta = { title: 'Duplication test' };
function Page1() { return <div data-osd-stable-id="test-page"><p>Original words</p></div>; }

function Page1Copy() { return <div data-osd-stable-id="test-page-page1copy"><p>Edited copy</p></div>; }
export const notes = ['Teacher note', 'Teacher note'];
export default [Page1, Page1Copy];
