# v07 原生 OpenSlide 验收记录｜lesson-17

- Deck：`y1-w08-l16-l17`；Offering：`2026-fall`；Class：`BOYA-LS-E1-Y1S1-2026F`。
- 共享入口：`lessons/boya-elementary-i/lesson-04-05-06/10-design/open-slide-draft/w02-lessons-04-06/slides/y1-w08-l16-l17/index.tsx`；样式：`lessons/boya-elementary-i/lesson-04-05-06/10-design/open-slide-draft/w02-lessons-04-06/slides/y1-w08-l16-l17/styles.css`；映射：`lessons/boya-elementary-i/lesson-04-05-06/10-design/open-slide-draft/w02-lessons-04-06/slides/y1-w08-l16-l17/mapping.json`。
- 原生页面检查：OpenSlide 显示 PAGES 13；全页稳定 ID 保留；`--verify-native-output` 门禁通过；目标内容为原生 React 可编辑文本与独立元素。
- 交互检查：在第13页选中文字作临时编辑、保存并重开后确认保留；恢复原文后再保存／重开。拖动一个文本对象约10 px，保存／重开确认位置保留，再拖回原位并保存／重开。最终页面未留测试标记，文字与对象位置均已还原。
- 编辑器中逐页核对第02、05、10、12、13页；第01—13页概览显示共13页。第12页学生视图无答案；第13页保留六题，教师答案仅在配套。
- `mapping.json` 在界面编辑保存前后哈希保持不变；本记录以实际保存／重开后的 UI 状态作为编辑持久性证据。
- 未做课堂播放、教师试教或学生理解测试；当前状态不等于正式发布。
