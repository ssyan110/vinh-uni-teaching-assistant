# 准中级第6–7课合并 OpenSlide v09 制作记录

**日期：**2026-11-02  
**状态：**制作完成，课堂原生草稿待教师审阅；未获正式发布批准。

## 已批准来源与制作

- 第6课原生 OpenSlide v08 共10页，沿用为合并课件第1–10页。
- 第7课 v04 学生文案、教师朗读稿、页图分镜与活动映射已获本次明确批准；接续到第11–16页，不增加封面、路线页。
- 旧版第7课 PPTX 被排除。学生页面按批准文案制作；教师朗读稿和教师提示不投影。
- 第15页使用 OpenAI ImageGen 生成六格校园登山故事图，图中无文字；其余活动说明、数字、页码、标签与句型保留为 OpenSlide 原生文字。
- 第14页最终保留无运动经历时讲真实课外活动、讲想尝试的运动，且「不必编造」。

## 参考页与设计处理

| 合并页 | 同型参考 | 具体设计处理 |
|---|---|---|
| 11 | 准中级第4–5课实体课第3页（index 2） | 听两遍并记录原因、担心、路线条件；使用三个并列记录卡。 |
| 12 | 同课第4页（index 3） | 将听力记录转为有依据的口头介绍，按三项顺序呈现。 |
| 13 | 同课第7页（index 6） | 台北运动场所变成两张资料卡，接个人偏好与理由、同伴提问。 |
| 14 | 同课第10页（index 9） | 三段叙述顺序取代密集文字，保留真实性替代方案。 |
| 15 | 同课第9页（index 8） | 维持完整六格图片主导，不额外添加故事正文。 |
| 16 | 同课第10页（index 9） | 口语任务明确为偏好→听经历与追问→回应是否尝试及理由。 |

参考文件：`lessons/boya-quasi-intermediate-i/lesson-04/10-design/open-slide-draft/w09-l04-l05/lesson-04-05-实体课.html`；活动映射见 `lessons/boya-quasi-intermediate-i/lesson-07/10-design/reviewed/y2-w10-l07-v04-review/page-map.md`。

## 技术与实时编辑证据

- 制作前 `production_gate.py --purpose classroom-native --stage draft` 已绑定第6课 v08 与覆盖第7课 v04 批准记录。完成后同门 `--verify-native-output` 检查为 `ready`：16页、202个可编辑文字边界、无 blockers。
- 实时 OpenSlide 首页显示合并标题和16页；共享项目卡链接可直接打开该课件。
- 在第16页原生文字面板临时编辑后保存、重开确认修改持久，再恢复原文并保存；文字对象临时拖动、保存重开确认位置变化持久，然后拖回并保存。结束时再次重开确认原文与页面布局已恢复。
- 第11–16页均在当前 OpenSlide 中检查；重点逐页检查了新加图像页15及密度较高的第16页。第14页核实「不必编造」完整呈现。

## 产物位置

- React 页面：`lessons/boya-elementary-i/lesson-04-05-06/10-design/open-slide-draft/w02-lessons-04-06/slides/y2-w10-l06/index.tsx`
- 样式：同目录 `styles.css`；新增活动视觉样式限定于 v09。
- 新生成插画：同目录 `assets/comic-hiking-xiaowen-v04.png`。
- 本版本 QA 与机器契约：本目录 `v09/QA.md`、`v09/slide-contract.json`、`v09/native-output-manifest.json`。

没有进行课堂排演、学生试教或正式发布核准。
