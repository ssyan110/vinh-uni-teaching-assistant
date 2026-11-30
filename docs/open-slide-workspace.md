# OpenSlide 统一首页

本项目的 OpenSlide 简报统一出现在同一工作区首页，当前地址是 http://localhost:5173/。

从项目根目录启动：

```sh
cd lessons/boya-elementary-i/lesson-04-05-06/10-design/open-slide-draft/w02-lessons-04-06
npm run dev
```

工作区保留历史路径名称，工作区路径由 `project.config.json` 的 `open_slide_workspace` 唯一管理；`course/open-slide-workspace.json` 管理课件登记，兼容的workspace字段必须与配置一致。实时内容以工作区 `slides/` 为准。

工作区 `AGENTS.md` 的 Vinh project adapter 是项目与 vendor skills 的接点。已确认风格、内容批准、系统字体、教师配套和首页 QA 按项目规则执行；vendor skills 只提供兼容的 runtime／文件结构方法。不要为了修规则修改会被 `sync:skills` 覆盖的缓存。原生 React 保留 runtime 需要的画布；教师朗读稿另行交付，presenter notes 不代替教师材料。为授权的首页 QA 可启动现有服务，先检查是否已有实例；不例行升级依赖。

实体课 slides 的制作完成条件包括：在共享工作区登记、确认首页卡片可见并打开课件。历史 HTML 课件按其受限兼容流程同步；原生课件不使用 HTML 包装同步。只提供独立文件不算完成首页接入。

## Adam 的课堂 PPT 与防重复检查（2026-11-19）

一年级和二年级的课堂材料还保存在 Adam 指定的 `/Users/ssyan110/Desktop/Work/teaching/vinh-university/00_上課教材/`。Adam 在 OpenSlide 完成后自行下载 PPT 并存入对应课次目录，作为确定上课使用的版本。未来准备或修订前，只读盘点对应课次的实际 PPT、线上预习、教师稿与共享工作区来源；记录路径、课次、页数、哈希和近期编辑，比较实际内容及版本。目录也可能含旧课件、在线课件、草稿及多版本：不能仅凭名称、日期或是否在该目录判定每个文件的状态。PPT 的用户后续修改可能未回到 OpenSlide，不能用较旧源码覆盖；先逐项对照并在获授权范围内协调。保留原件，未要求时不自动再导出、复制或生成备份。

按同课已有教学内容、同周实际课件及相邻课活动区分可复用内容与重复，提供具体页码和修改建议。出版社课文、练习、音频及其改写情节不冒充独立实体活动；审阅中另列教材教学与原创活动的时间，不重复安排。用户确认的已完成教材可按 `docs/workflow/canonical-workflow-contract.md` 的既有成品路径定位来源；不因缺少新建的整册数据库而否定该确认或重复建库。新设计或实质重设计活动仍须完成真实 ChatGPT 研究、适用门禁和该内容版本的批准；PPT 的存在不等于新稿已批准、OpenSlide 同步或课堂播放验证。

制作前与交付前按[实体课标准的QA清单](classroom-html-standard-2026-10-07.md)中适用于原生页面的视觉与教学要求执行；其中 HTML 制作、DOM 复制和 HTML 专用工具只适用于历史课件，并使用其2026-10-20补充：L9–10只作封面与整体视觉参考；路线与活动结构按 `docs/classroom-activity-workflow.md` 的页面映射，使用初级第11–12、13–14课及准中级第4–5课的适用参考；不混用其他课程的教学内容或HSK标签。首页逐页缩略图必须静止，播放页只加载本页图片，等目标页就绪后播放一次入页动画；检查连续翻页和直接选页时不闪回封面或重复动画。

## 未来新课的正文字号

2026-11-04 起，新制作的实体课采用 [实体课制作标准的正文字号规则](classroom-html-standard-2026-10-07.md#2026-11-04未来新制实体课正文字号)：1920×1080 画布正文默认 56 px，范围 54–60 px，最低 54 px。学生完成任务所需的说明、问题、例句和数据都按正文处理。交付前核对实际生效字号与 Present 全屏可读性，空间不足先调整版式，不缩小关键文字。已完成课件保持原状；本规则不触发历史课件改版，也不改变线上预习 PPTX 规则。

## 后续实体课简报加入方式

Adam 于2026-11-27再次确认：今后的实体课一律使用 OpenSlide，不再为实体课制作格式重复询问。既有实体课 PPT 不作为本次二年级第11、12课的设计或内容依据。

所有年级、课程的新制或修订实体课都在同一个配置的共享工作区制作原生 OpenSlide React 页面，源码放入 `slides/<artifact-id>/index.tsx`，资源放入同目录的 `assets/`。该目录是 OpenSlide 保存人工修改的真实来源。文字须能由人直接编辑，页面元素须能单独拖动；不得把 HTML、iframe 或整页图片包装成投影片，也不能用独立 HTML 编辑器代替。按课次保留已批准文案、来源和教师材料，保留独立的内容契约与参考页映射。逐页检查文字与元素可选中、修改和移动，保存、刷新或重开后再次确认修改持久，并检查首页卡片、页数、缩略图、播放和全部视觉与教学要求。

制作前运行 `python3 scripts/production_gate.py --purpose classroom-native --stage draft`，绑定每课自己的 scoped content approval 与 `open-slide-draft/<offering>/<artifact-id>` 输出路径；组合多课时，为每个额外课次重复传入 `--covered-approval <lesson_key>=<record-path>`。源码完成后用相同参数加 `--verify-native-output`；检查已登记的实时源码为原生 React 页面、每页有稳定 ID，且 deck 目录没有 HTML／iframe 包装。最后仍须在实时 OpenSlide 中实际编辑文字、拖动对象、保存并重开验证；逐页验证结果写入 QA 记录，静态检查不能替代此项。

历史 HTML 的同步、内容检查、渲染证据和默认发布路径只适用于该格式；它们不证明原生页面的编辑、拖动、保存或发布能力。原生文字编辑、元素移动、保存及重开持久性已在 Jady 隔离副本和 Year 2 Lesson 6 代表性验证；证据见 `.agent/runs/y2-w10-l06-native-conversion-20261031/QA.md`。这不代表每个新课件的每个元素都已验证；每份新课都必须运行原生源码 verifier，并逐页抽查编辑、拖动和重开持久性。原生课件的正式打包、批准和发布按下节执行。内容批准、教师审阅、播放／试教及正式发布仍分别按适用规则执行。

## 原生课件的正式交付

在主课次的 `10-design/open-slide-draft/<offering>/<deck-id>/native-package.json` 登记本次版本。`lesson_keys` 按工作区登记顺序列出，首项为主课次。`deck_id`、`offering_id`、`class_scope`、逐课的 `approval_records` 以及适用的 `research_record` 与制作门禁使用同一份记录。`deck_files` 将课件目录内每个交付文件的相对路径对应到 SHA-256。`teacher_materials` 按文件列出已审阅教师材料。每个材料或证据引用使用 `{"path":"项目相对路径","sha256":"文件哈希"}`。

- `page_contract` 指向根据已审阅文案独立建立的逐页契约。契约写明 `deck_id`、`lesson_keys`、`reviewed_copies`（批准文案路径与哈希），按播放顺序为每页填写 `id`、`role`（路线页用 `route`，六格看图说故事页用 `comic`，其余填写实际活动类型）、`expected_text` 和 `reference_page`（参考文件路径、SHA-256、从 1 开始的 `page` 页码）。
- `qa_report` 指向本版本目录内的检查记录。记录同一身份、`deck_files` 及 `page_contract_sha256`。把首页页数和缩略图数分别记入 `registered_page_count` 和 `verified_thumbnail_count`，用 `registration_evidence` 绑定实际观察记录。
- 在 QA 的 `pages` 中逐页记录实际的 `id`、`observed_text`、`compared_reference_page` 和独立 `evidence`。实际完成后才能把 `text_edited`、`object_dragged`、`saved_reopened`、`visual_review`、`played` 记为 true。证据要能看出修改了什么、拖动了哪个元素、重新打开后的结果及与参考页的比较。检查文字应从实际播放页面读回。
- 每页 `visual_comparison` 另绑定 `reference_render` 和 `current_render` 两份不同的页面图像（各用 `path`、`sha256`，放在该版本 draft 目录），以及 `comparison`：记录同类参考的层级、分组或留白如何对应，以及发现并解决的具体差异。相同参考页的截图可以复用；当前页截图必须与实际待验版本对应。路线页须核对图标、名称、活动编号和结构，其他页按活动类型核对。程序只能检查文件绑定及记录存在，不能判断图片是否真的匹配；制作者仍须逐页查看。缺少配对图片或说明时 native-plan 阻断交付审阅。
- 在实际播放模式下，为每张 `comic` 页解码图片后运行 `await slide.evaluate(require('./scripts/measure_native_story_page.cjs'), {image: 'img.story-art', header: 'header', footer: 'footer'})`。示例中的 `slide` 是整张投影页的 Playwright locator；按课件的实际结构选择漫画、完整页眉和页脚，每个选择器只匹配一个元素。将返回值原样写入该页 `visual_comparison.story_projection`。页眉和页脚之间出现文字提示、图片偏置、比例错误、裁切或过小时，`native-plan` 阻断。量测按实际画布缩放，保留 64px 页脚安全距离，以可用区域内最大 16:9 图的九成为过小诊断线。逐格目视确认 1–6 与图内线索清楚、同屏完整；另实测图片独立拖动、缩放、保存重开。逐页预期文字、实测和截图须来自各自的检查步骤。既存两份精确哈希的包保留原验收状态，修改后按现行规则复查。
- `production_gate.py --verify-native-output` 的 `ready` 仅表示该门禁检查的源码结构与范围通过，不代表参考版式、投影可读性、实际编辑拖动、播放或交付通过。交付前必须完成上面的逐页视觉和实时操作检查，运行 `native-plan`；结果未达到 `ready_for_human_review` 时只能报告为草稿，明确未完成项。

运行 `python3 scripts/classroom_release.py native-plan --deck-id ID`。只有得到 `ready_for_human_review` 后才能提交该哈希供人审阅。获得对应的人为决定后，使用 `promote --native --deck-id ID --candidate-sha256 HASH --evidence PATH`。课件与教师材料分开批准时另传 `--teacher-evidence PATH`。正式交付还须有指明版本、候选哈希和发布编号的决定，再执行 `release --native --lesson-key KEY --offering-id TERM --version VERSION --release-id RELEASE --evidence PATH` 和 `verify --native --lesson-key KEY --offering-id TERM --release-id RELEASE`。打包保留可编辑源码与资源，教师材料单列在 `teacher/`。发生中断时先用 `inspect` 核对事务记录。

## 历史 HTML 简报

已有 HTML 简报可保留现有首页登记、播放与独立 **Edit slide** 编辑方式；这些是历史兼容路径，不适用于未来新实体课页面，也不表示已有课件已迁移。`course/open-slide-workspace.json` 的 `html_decks`、`scripts/sync_open_slide_workspace.py` 和 HTML 专用契约／发布流程继续只描述其实际支持的 HTML。历史课件的修改仍受对应批准和 QA 规则约束。


## 实体课 ChatGPT 研究前置门禁（2026-11-04）

所有新设计或实质重设计实体课活动须先完成真实本次 ChatGPT 研究，再编写方案；按[研究门禁 owner](workflow/classroom-chatgpt-research-gate.md)保存全文／真实会话、来源核对、改写与全部绑定。该 owner 管理审阅前、内容核准与原生制作的 `--research-record` 检查和哈希有效的旧版本维护例外；不能靠哈希冒称真实会话，不补造证据、不增加例行批准阶段。
