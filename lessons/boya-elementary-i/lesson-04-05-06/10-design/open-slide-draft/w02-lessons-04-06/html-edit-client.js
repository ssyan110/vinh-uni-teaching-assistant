(() => {
  const config = window.__vinhEditor;
  if (!config || window.parent === window) return;
  let enabled = false, busy = false, selected = null, drag = null, editing = null;
  const bar = document.createElement('div');
  bar.setAttribute('data-vinh-editor-ui', '');
  bar.style.cssText = 'display:none;position:fixed;z-index:2147483647;top:12px;left:50%;transform:translateX(-50%);padding:8px 14px;border-radius:8px;background:#17324d;color:white;font:15px system-ui;box-shadow:0 2px 12px #0005';
  bar.textContent = 'Drag or use arrow keys to move an element. Double-click text to edit. Changes save automatically.';
  document.body.append(bar);
  const target = (event) => event.target instanceof Element && !event.target.closest('[data-vinh-editor-ui]') ? event.target.closest('[data-vinh-edit-path]') : null;
  const path = (el) => el.dataset.vinhEditPath === '' ? [] : el.dataset.vinhEditPath.split(',').map(Number);
  const select = (el) => {
    if (selected) selected.style.removeProperty('outline');
    selected = el;
    if (selected) selected.style.setProperty('outline', '3px solid #0c92a1', 'important');
  };
  const save = (el, operation) => {
    busy = true;
    bar.textContent = 'Saving…';
    parent.postMessage({ type: 'vinh-html-save', deck: config.deck, page: config.page, sha256: config.sha256, path: path(el), operation }, '*');
  };
  window.addEventListener('message', (event) => {
    if (event.source !== parent || !event.data) return;
    if (event.data.type === 'vinh-html-mode') {
      enabled = event.data.enabled === true;
      bar.style.display = enabled ? 'block' : 'none';
      if (!enabled) { select(null); if (editing) editing.blur(); }
    } else if (event.data.type === 'vinh-html-save-result' && busy) {
      busy = false;
      if (event.data.ok) location.reload();
      else { bar.textContent = 'Save failed. Reload this page before trying again.'; alert(event.data.error || 'Save failed'); }
    }
  });
  document.addEventListener('pointerdown', (event) => {
    if (!enabled || busy || editing || event.button !== 0) return;
    const el = target(event);
    if (!el || el.dataset.vinhEditPath === '') return;
    event.preventDefault(); event.stopPropagation(); select(el);
    const current = (el.dataset.vinhSourceStyle || '').match(/(?:^|;)\s*translate\s*:\s*(-?[\d.]+)px(?:\s+(-?[\d.]+)px)?/i);
    drag = { el, x: event.clientX, y: event.clientY, baseX: current ? Number(current[1]) : 0, baseY: current ? Number(current[2] || 0) : 0, style: el.dataset.vinhSourceStyle || '', text: el.textContent || '', alt: el.getAttribute('alt') || '', moved: false };
    el.setPointerCapture(event.pointerId);
  }, true);
  document.addEventListener('pointermove', (event) => {
    if (!drag || !enabled) return;
    const frame = drag.el.closest('.os-frame');
    const scale = frame ? frame.getBoundingClientRect().width / frame.offsetWidth : 1;
    const dx = (event.clientX - drag.x) / (scale || 1), dy = (event.clientY - drag.y) / (scale || 1);
    if (Math.abs(dx) + Math.abs(dy) < 4 && !drag.moved) return;
    drag.moved = true; drag.nextX = Math.round(drag.baseX + dx); drag.nextY = Math.round(drag.baseY + dy);
    drag.el.style.translate = `${drag.nextX}px ${drag.nextY}px`;
  }, true);
  document.addEventListener('pointerup', () => {
    if (!drag) return;
    const item = drag; drag = null;
    if (item.moved) save(item.el, { kind: 'move', tag: item.el.tagName.toLowerCase(), previousStyle: item.style, previousText: item.text, previousAlt: item.alt, x: item.nextX, y: item.nextY });
  }, true);
  document.addEventListener('keydown', (event) => {
    if (!enabled || busy || editing || !selected) return;
    if (event.key === 'Escape') { select(null); return; }
    const directions = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] };
    const direction = directions[event.key];
    if (!direction) return;
    event.preventDefault(); event.stopPropagation();
    const style = selected.dataset.vinhSourceStyle || '';
    const current = style.match(/(?:^|;)\s*translate\s*:\s*(-?[\d.]+)px(?:\s+(-?[\d.]+)px)?/i);
    const step = event.shiftKey ? 10 : 1;
    const x = (current ? Number(current[1]) : 0) + direction[0] * step;
    const y = (current ? Number(current[2] || 0) : 0) + direction[1] * step;
    save(selected, { kind: 'move', tag: selected.tagName.toLowerCase(), previousStyle: style, previousText: selected.textContent || '', previousAlt: selected.getAttribute('alt') || '', x, y });
  }, true);
  document.addEventListener('dblclick', (event) => {
    if (!enabled || busy) return;
    const el = target(event);
    if (!el || !el.textContent || ['IMG', 'SVG', 'INPUT'].includes(el.tagName)) return;
    if (el.children.length) {
      const range = document.caretRangeFromPoint?.(event.clientX, event.clientY);
      const textNode = range?.startContainer;
      if (!textNode || textNode.nodeType !== Node.TEXT_NODE || textNode.parentElement !== el) return;
      const textNodes = Array.from(el.childNodes).filter((node) => node.nodeType === Node.TEXT_NODE);
      const textIndex = textNodes.indexOf(textNode), previous = textNode.textContent;
      if (textIndex < 0 || !previous?.trim()) return;
      event.preventDefault(); event.stopPropagation(); select(el);
      const editor = document.createElement('span'); editor.textContent = previous;
      textNode.replaceWith(editor); editing = editor; editor.contentEditable = 'true'; editor.focus();
      editor.addEventListener('blur', () => {
        const value = editor.textContent; editing = null;
        editor.replaceWith(document.createTextNode(value));
        if (value !== previous) save(el, { kind: 'text-run', tag: el.tagName.toLowerCase(), textIndex, previous, value });
      }, { once: true });
      return;
    }
    event.preventDefault(); event.stopPropagation(); select(el);
    const previous = el.textContent;
    editing = el; el.contentEditable = 'true'; el.focus();
    el.addEventListener('blur', () => {
      el.removeAttribute('contenteditable'); editing = null;
      if (el.textContent !== previous) save(el, { kind: 'text', tag: el.tagName.toLowerCase(), previous, value: el.textContent });
    }, { once: true });
  }, true);
  document.addEventListener('paste', (event) => {
    if (!editing) return;
    event.preventDefault(); document.execCommand('insertText', false, event.clipboardData.getData('text/plain'));
  });
  parent.postMessage({ type: 'vinh-html-ready' }, '*');
})();
