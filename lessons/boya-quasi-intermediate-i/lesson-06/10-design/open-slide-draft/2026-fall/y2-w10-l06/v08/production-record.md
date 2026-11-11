# 第6课原生 OpenSlide v08 制作记录

**状态：** 学生文案 v08 已获批准；原生页面已制作并通过技术核验；尚未课堂试教或批准正式发布。  
**日期：** 2026-11-02  
**适用：** 2026-fall，LT_01／LT_02／LT_03，`boya-quasi-intermediate-i:lesson-06`

## 页面修改

- **第07页：** 采用 ChatGPT Image 生成六幅无字校园活动插画，组成两列三行。活动名称、时段、地点与内容仍是 OpenSlide 原生可编辑文字；六项资料与课堂假设说明均按已批准文案保留。时间格式已与批准稿统一。
- **第10页：** 改成使用第07页菜单为同伴推荐活动的四步任务：先问兴趣与空闲时间、比对菜单、说明推荐、回应是否合适；保留配套句型与完成条件。
- 其他页面沿用当前批准稿内容；全套仍为10页。

## 参考页对照

- **第07页对照：** 准中级第4—5课第07页，`w09-l04-l05-page-07`，源文件 `lessons/boya-elementary-i/lesson-04-05-06/10-design/open-slide-draft/w02-lessons-04-06/slides/boya-quasi-intermediate-i-lesson-04-05-w09/index.tsx`。参考页用三张活动卡呈现可选项目、时间限制和共同选择。本页需比较六项活动，因此改为两列三行插画资料卡，把小插画放左、可编辑资料放右，保留相同的“资料→选择”层级。
- **第10页对照：** 同一源文件的第07页（活动资料与选择输入）及第08页（`w09-l04-l05-page-08`，口头报告句型）。本页把两者合成双人决策流程：四步流程与句型分栏，底部明确输出共同选择或说明兴趣／时间不合处。没有沿用该课第10页的无资料开放讨论。
- 全页缩略总览逐页检查了页序、活动标记、图文层级和页面间变化；第09页保持看图说故事图片主导的页面。对照依据和文案保留／改变详见 [`change-map.md`](../../../../reviewed/y2-w10-l06-v08-review/change-map.md)。

## 技术核验

- 学生文案批准记录：`lessons/boya-quasi-intermediate-i/lesson-06/10-design/approvals/y2-w10-l06-v08-content.json`。其中绑定的文案、教师稿和变更表 SHA-256 均与当前文件一致。
- `production_gate.py --purpose classroom-native --stage draft` 预检与 `--verify-native-output` 后核验均为 `ready`，无 blockers；输出共10页、132个可编辑文字边界。后核验不授予内容批准或发布批准。
- 从共享 OpenSlide 工作区运行 `./node_modules/.bin/open-slide build` 成功（2505 modules transformed）。构建输出有全站 JS chunk 超过500 kB的通用提示，不影响本次成功构建。
- 在实际 OpenSlide 中检查第07、10页与全套10页；确认菜单六项资料可见、活动时间可读、任务输入与口语结果连贯。
- 第07页“中文俱乐部”文字对象通过 live edit、拖动、保存、重新载入核验；临时修改和位移均恢复至原值与原位，最终无未保存修改。该项验证的是代表性原生文字边界的编辑和保存行为。
- 首页已有第6课卡片，页面显示10页；未更改原有目录分组。

## 版本边界

- 原生当前源为 `lessons/boya-elementary-i/lesson-04-05-06/10-design/open-slide-draft/w02-lessons-04-06/slides/y2-w10-l06/index.tsx`，插画为 `lessons/boya-elementary-i/lesson-04-05-06/10-design/open-slide-draft/w02-lessons-04-06/slides/y2-w10-l06/assets/activity-menu-six-panels-v08.png`。
- 旧输出目录中的 v07 HTML、QA 和教师材料保持原样；本 v08 记录放在独立子目录。旧 `mapping.json` 的修改时间为2026-10-31，保存旧 JSX 行号且没有发现仓库内代码读取它，因此未将其误当成本次原生输出清单或覆盖。
- 未进行课堂播放、教师排演、学生试教或正式发布核准。
