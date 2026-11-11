# 教材进度回归检查 — 2026-10-29

结果：以下测试通过。写入使用项目内独立临时数据目录与端口 4181/4183/4188/4189；实际进度只读。

## 自动化

- `node .agent/runs/local-dashboard-test/fresh-redesign.cjs`：第25课直达、只呈现一课、快速状态保存、恢复自动、Shift连续选择、跨教材批量更新、隐藏选择清除、总览返回焦点、刷新持久性、过期窗口防覆写、375/768/1024/1440宽度以及1366×768直达选择器。
- `node .agent/runs/local-dashboard-test/current-integration.cjs`：新增教材、扫描文件新增与移除、批量选择期间延迟扫描显示并在返回时刷新、手动状态优先、恢复自动、上一版备份、表单冲突保留输入、独立浏览器上下文读取、服务中断后保留输入、跨来源请求拒绝。
- `node .agent/runs/local-dashboard-test/backup-validation.cjs`：导出和导入完整往返一致、取消导入不改变资料、重复ID备份拒绝、自定义材料、添加学期/教材/课次、教材改名、归档及显示归档、错误请求类型/过期版本/跨来源写入拒绝、损坏JSON禁止覆盖及导出。
- `node .agent/runs/local-dashboard-test/restart.cjs`：服务重启后持久性、数据文件直接访问受保护、项目依据链接可访问。
- `node --check dashboard/app.js` 与 `node --check dashboard/server.mjs`。
- `codesign --verify --deep --strict dashboard/教材进度.app` 和 Info.plist 验证。

旧的 integration.cjs、quick-batch.cjs 等长列表版脚本保留为历史；当前布局请运行上述脚本。

## 原生应用检查

通过 LCU 实际打开应用，发现窗口仍是旧页面；Cmd-R 后读取到新版三个工作区。点击第25课显示对应标题与三类材料，手动完成状态正确呈现。批量选择第1和25课显示已选2课，随后清除，未保存。退出并重新打开应用成功加载37课及现有完成状态。检查了原生画面和可及性树。

## 修复的测试失败

1. 根网址 `/` 原先返回页面但相对资源路径错误；现在重定向至 `/dashboard/index.html`。备份测试从根网址进入并成功加载。
2. 新种子数据未应用与加载/导入一致的历史修正，导致备份往返时部分未编辑课次额外增加说明。初始化时应用已有修正函数；往返现在逐项一致。现有人工编辑记录仍由 updatedAt 保护，未修改实际数据。

## 实际数据完整性

检查前后 SHA-256 相同：

- progress.json: `8e4ca01d8cf9cdc6715711f54dec3d327ac8aa02eeaaa472d81555b5b0221bf4`
- progress.previous.json: `7bcf4b9aac84aeca8f8678f69b562e04df0af0dcc47ec693821b0b3f100560c7`

## 边界

没有写入生产记录；保存/导入测试使用隔离浏览器和本地服务，未在原生保存文件对话框里做真实数据恢复。未重启整台Mac、未做断电测试；旧浏览器独立缓存记录仍未核实。手动教材完成状态的教学事实不属于软件回归测试结论。
