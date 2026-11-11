const style = document.createElement('style');
style.textContent = 'main[data-vinh-html-edit="true"] iframe[data-vinh-editor] { pointer-events: auto !important; }';
document.head.append(style);

function activeFrame(source) {
  const frames = document.querySelectorAll('main[data-inspector-root] iframe[data-vinh-editor]');
  return Array.from(frames).find((frame) => frame.contentWindow === source);
}

function sendMode(frame) {
  const enabled = frame.closest('main')?.dataset.vinhHtmlEdit === 'true';
  frame.contentWindow?.postMessage({ type: 'vinh-html-mode', enabled }, '*');
}

window.addEventListener('message', async (event) => {
  const frame = activeFrame(event.source);
  if (!frame || !event.data || typeof event.data !== 'object') return;
  if (event.data.type === 'vinh-html-ready') { sendMode(frame); return; }
  if (event.data.type !== 'vinh-html-save' || frame.closest('main')?.dataset.vinhHtmlEdit !== 'true') return;
  const url = new URL(frame.src);
  if (url.origin !== location.origin || url.pathname !== '/__vinh_html/render' || url.searchParams.get('deck') !== event.data.deck || Number(url.searchParams.get('page')) !== event.data.page) return;
  try {
    const response = await fetch('/__vinh_html/save', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(event.data) });
    const result = await response.json();
    frame.contentWindow?.postMessage({ type: 'vinh-html-save-result', ok: response.ok, error: result.error }, '*');
    if (response.ok) {
      document.querySelectorAll('iframe[data-vinh-editor]').forEach((other) => {
        if (other === frame) return;
        const source = new URL(other.src);
        if (source.searchParams.get('deck') === event.data.deck && Number(source.searchParams.get('page')) === event.data.page) other.src = other.src;
      });
    }
  } catch (error) {
    frame.contentWindow?.postMessage({ type: 'vinh-html-save-result', ok: false, error: String(error) }, '*');
  }
});

new MutationObserver(() => {
  document.querySelectorAll('main[data-inspector-root] iframe[data-vinh-editor]').forEach(sendMode);
}).observe(document.documentElement, { subtree: true, childList: true, attributes: true, attributeFilter: ['data-vinh-html-edit'] });
