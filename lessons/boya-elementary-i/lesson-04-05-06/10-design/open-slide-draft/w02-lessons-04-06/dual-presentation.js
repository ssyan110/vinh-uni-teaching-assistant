export async function startDualPresentation(slideId, preparePlayer, resetPlayer) {
  if (typeof window.getScreenDetails !== 'function') {
    alert('当前浏览器不支持双屏窗口管理。请使用 Chrome，或使用原来的讲者模式。'); return null;
  }
  if (!window.screen.isExtended) {
    alert('没有检测到扩展的外接屏幕。请连接投影设备，并在 Mac 显示器设置中选择“扩展显示”。'); return null;
  }
  let details;
  try { details = await window.getScreenDetails(); }
  catch { alert('无法读取显示器。请在 Chrome 允许 localhost 管理窗口，并确认投影设备已连接。'); return null; }
  const external = details.screens.filter((screen) => !screen.isInternal);
  const teacher = details.screens.find((screen) => screen.isInternal) || details.screens.find((screen) => screen.isPrimary);
  if (!external.length || !teacher || !external.some((screen) => screen !== teacher)) {
    alert('找不到独立的投影屏幕和电脑屏幕。请检查 Mac 的扩展显示设置。'); return null;
  }
  const options = external.filter((screen) => screen !== teacher);
  let target = options[0];
  if (options.length > 1) {
    const choices = options.map((screen, i) => `${i + 1}. ${screen.label || '外接屏幕'} (${screen.width} × ${screen.height})`).join('\n');
    const selected = prompt(`请选择投影屏幕：\n${choices}`, '1');
    if (selected === null) return null;
    const index = Number(selected) - 1;
    if (!Number.isInteger(index) || index < 0 || index >= options.length) { alert('屏幕编号无效，请重新选择。'); return null; }
    target = options[index];
  }
  preparePlayer();
  let request;
  try { request = document.documentElement.requestFullscreen({ screen: target }); }
  catch { resetPlayer(); alert('无法在投影屏幕全屏。请检查显示设置后重试。'); return null; }
  const url = `/s/${encodeURIComponent(slideId)}/presenter`;
  const features = `popup,left=${teacher.availLeft},top=${teacher.availTop},width=${Math.min(1280, teacher.availWidth)},height=${Math.min(800, teacher.availHeight)}`;
  const presenter = window.open(url, `open-slide-presenter-${slideId}`, features);
  try { await request; }
  catch {
    presenter?.close(); resetPlayer();
    alert('无法在投影屏幕全屏。请检查 Chrome 的全屏和窗口管理权限后重试。'); return null;
  }
  if (!presenter) {
    await document.exitFullscreen().catch(() => {}); resetPlayer();
    alert('Chrome 阻止了讲者窗口。请允许 localhost 打开弹出式窗口，再重试。'); return null;
  }
  return presenter;
}
