import { editorInputFixPlugin } from './editor-input-fix.mjs';
import { savedHistoryPlugin } from './saved-history.mjs';
import { elementDeletePlugin } from './element-delete.mjs';
import { createViteConfig } from '@open-slide/core/vite';
import { createServer, mergeConfig } from 'vite';
import path from 'node:path';
import { htmlEditorPlugin } from './html-editor-plugin.mjs';
import { independentDuplicatePlugin } from './independent-duplicate.mjs';

const cwd = process.cwd();
const port = Number(process.env.OPENSLIDE_PORT || 5173);
const helper = path.join(cwd, 'dual-presentation.js');
const config = await createViteConfig({ userCwd: cwd });
const plugin = {
  name: 'vinh-openslide-dual-screen', enforce: 'pre',
  configureServer(server) {
    server.middlewares.use('/__openslide_dual_health', (_req, res) => { res.setHeader('Content-Type', 'text/plain'); res.end('vinh-openslide-dual-v2'); });
    server.middlewares.use('/__openslide_edit_boundary_health', (_req, res) => { res.setHeader('Content-Type', 'text/plain'); res.end('vinh-edit-boundary-config-v1'); });
  },
  transform(code, id) {
    // OpenSlide normally promotes inline text to its parent. Converted decks
    // mark independent text objects so changing one cannot replace siblings.
    const moduleId = id.replaceAll('\\', '/').split('?')[0];
    if (moduleId.includes('inspector_pick-target.js') || moduleId.endsWith('/inspector/pick-target.ts')) {
      const needle = moduleId.endsWith('.ts')
        ? 'export function pickInspectorTarget(el: HTMLElement | null): HTMLElement | null {\n  if (!el) return null;'
        : 'function pickInspectorTarget(el) {\n\tif (!el) return null;';
      if (!code.includes(needle)) throw new Error('OpenSlide inspector changed: edit-boundary integration cannot be applied safely.');
      return { code: code.replace(needle, needle + '\n  if (el.hasAttribute("data-osd-edit-boundary")) return el;'), map: null };
    }
    if (!id.replaceAll('\\', '/').endsWith('/src/app/routes/slide.tsx')) return null;
    const state = "const [playMode, setPlayMode] = useState<'window' | 'fullscreen' | null>(null);";
    const button = '                  <Button\n                    size="sm"\n                    variant="brand"\n                    onClick={() => setPlayMode(isMobile ? \'window\' : \'fullscreen\')}';
    const exit = 'onExit={() => setPlayMode(null)}';
    if (!code.includes(state) || !code.includes(button) || !code.includes(exit)) throw new Error('OpenSlide version changed: dual-screen integration cannot be applied safely.');
    code = `import { startDualPresentation } from ${JSON.stringify(`/@fs/${helper}`)};\nimport { flushSync } from 'react-dom';\n` + code;
    code = code.replace(state, `${state}\n  const dualMode = useRef(false);\n  const dualPresenter = useRef<Window | null>(null);\n  useEffect(() => { const changed = () => { if (dualMode.current && !document.fullscreenElement) { dualMode.current = false; dualPresenter.current?.close(); dualPresenter.current = null; setPlayMode(null); } }; document.addEventListener('fullscreenchange', changed); return () => document.removeEventListener('fullscreenchange', changed); }, []);`);
    code = code.replace(exit, "onExit={() => { if (dualMode.current && document.fullscreenElement) { document.exitFullscreen().catch(() => {}); } else { setPlayMode(null); } }}");
    code = code.replace(button, `                  <Button size="sm" variant="outline" className="mr-2" onClick={async () => { if (!slideId) return; const presenter = await startDualPresentation(slideId, () => { dualMode.current = true; flushSync(() => setPlayMode('window')); }, () => { dualMode.current = false; setPlayMode(null); }); if (presenter) dualPresenter.current = presenter; }}><MonitorSpeaker className="size-3.5" />双屏演示</Button>\n` + button);
    return { code, map: null };
  }
};
config.plugins.unshift(plugin);
config.plugins.unshift(htmlEditorPlugin(cwd));
config.plugins.unshift(independentDuplicatePlugin(cwd));
config.plugins.unshift(elementDeletePlugin(cwd));
config.plugins.unshift(savedHistoryPlugin(cwd));
config.plugins.unshift(editorInputFixPlugin());
const server = await createServer(mergeConfig(config, { server: { port, host: '127.0.0.1', strictPort: true } }));
await server.listen();
console.log(`OpenSlide dual-screen ready at http://localhost:${port}/`);
