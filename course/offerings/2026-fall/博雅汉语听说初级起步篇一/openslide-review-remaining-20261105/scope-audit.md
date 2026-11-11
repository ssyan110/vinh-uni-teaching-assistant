# 一年级剩余 OpenSlide 审阅稿范围核对

核对日期：2026-11-05。范围：2026-fall／BOYA-LS-E1-Y1S1-2026F／boya-elementary-i。本文只抽取现有计划、文件与状态，没有新增活动，也没有改变批准记录、课件或 dashboard。

本文14周表格保留本轮开始时的盘点快照。后续多agent制作状态以本目录总索引与各周当前稿为准；不要把表格中的“未发现审阅包”当成本轮结束时仍无新文件。

## 结论与分工边界

一年级本学期从09/21开始，共14个教学周，不能套用二年级的16周编号。缺少新课逐页审阅稿的教材周是 **W10第20—21课、W11第22—23课、W12第24—25课**。W13、W14也在剩余学期内，但分别是全册补强／缓冲和整合评量，不能编造为第26课以后的新课。

W08已有v07审阅／制作记录；W09已有v01核准及原生制作记录，今天另有v02修订审阅稿待用户审阅。它们不属于“从零缺稿”，应保留现有版本和状态。

## 排课依据与14周盘点

排课来源：`course/offerings/2026-fall/博雅汉语听说初级起步篇一/semester-teacher-manual.docx`。本次直接读取DOCX内的表格，并与 `dashboard/semester-schedules.js:4–5,11` 和 `dashboard/data/progress.json` 的一年级 schedules 对照，14周课次和日期一致。计划不证明实际教学完成或校方考试日期。

| 周次 | 日期 | 已有安排 | 本次核对到的材料状态 | 剩余稿件处理范围 |
|---|---|---|---|---|
| W01 | 09/21–09/27 | 第1—3课；拼音与日常用语 | dashboard三课slides／overall均done，依据指向学期手册；本次未重新验收旧课件 | 保留 |
| W02 | 09/28–10/04 | 第4—6课 | dashboard三课slides／overall均done，依据指向学期手册；本次未重新验收旧课件 | 保留 |
| W03 | 10/05–10/11 | 第7—8课 | dashboard两课slides／overall均done；本次未重新验收旧课件 | 保留 |
| W04 | 10/12–10/18 | 第9—10课 | dashboard两课slides／overall均done；本次未重新验收旧课件 | 保留 |
| W05 | 10/19–10/25 | 第11—12课 | dashboard两课slides／overall均done；本次未重新验收旧课件 | 保留，作为适用参考不表示重新核准 |
| W06 | 10/26–11/01 | 第13—14课 | dashboard两课slides／overall均done；本地有逐页文案v03、历史实体课HTML及教师朗读PDF | 保留，作为适用参考不表示重新核准 |
| W07 | 11/02–11/08 | 第15课；第1—14课阶段听说检查 | dashboard slides／overall done；本地有历史实体课HTML、21页截图及教师朗读PDF | 保留；考试与课件状态分开 |
| W08 | 11/09–11/15 | 第16—17课 | 两课已有v07审阅稿、内容批准及原生制作／QA记录；dashboard next／evidence仍指旧草稿 | 不从零重写；保存v07 |
| W09 | 11/16–11/22 | 第18—19课 | v01两课各自内容批准，原生12页制作记录；v02合并15页审阅稿待审，尚无v02批准记录 | 保留v01；v02为当前修订审阅稿 |
| W10 | 11/23–11/29 | 第20—21课 | 六课目录盘点中，这两课只有online PPTX；未见classroom review／research／approval | 需要真实研究后新增逐页审阅包 |
| W11 | 11/30–12/06 | 第22—23课 | 两课只有online PPTX；未见classroom review／research／approval | 需要真实研究后新增逐页审阅包 |
| W12 | 12/07–12/13 | 第24—25课；核对全册覆盖缺口 | 两课只有online PPTX；未见classroom review／research／approval | 需要真实研究后新增逐页审阅包 |
| W13 | 12/14–12/20 | 全册补强与缓冲 | 手册有周目标、节次49—52；没有专属课次链接；未发现独立逐页审阅包 | 按实际个人缺口和覆盖证据确定补强；不能声称缺口已知 |
| W14 | 12/21–12/27 | 全册整合评量 | 手册有周目标、节次53—56；没有专属课次链接；未发现独立逐页审阅包 | 评量范围、轮换与时长须按实际到课人数及考试日期核对 |

## W08、W09具体版本

- W08 v07学生／教师／来源核对包：`lessons/boya-elementary-i/lesson-16/10-design/reviewed/y1-w08-l16-l17-v07/`。`review-meta.json`写明 `content_approved_for_production`，观测批准时间2026-11-04 18:25:43 +07:00；它不等于课堂接受或发布。
- W08原生制作与QA：`lessons/boya-elementary-i/lesson-16/10-design/open-slide-draft/2026-fall/y1-w08-l16-l17/`；第17课亦有对应v07伴随记录。未在本次重跑原生现场验收。
- W09 v01审阅包：`lessons/boya-elementary-i/lesson-18/10-design/reviewed/y1-w09-l18-l19-v01/`。
- W09 v01两课批准文件：`lessons/boya-elementary-i/lesson-18/10-design/approvals/y1-w09-l18-l19-v01-content.json` 与第19课对应同名文件。本次直接重算两份各12项绑定文件哈希及decision哈希，均匹配；这是完整性核对，不替代新的门禁或课堂验收。
- W09 v01制作记录：`lessons/boya-elementary-i/lesson-18/10-design/open-slide-draft/2026-fall/y1-w09-l18-l19/final-report.md`，记录12页、7活动、200分钟及原生编辑／移动／重载测试；记录链接为 `http://localhost:5173/s/y1-w09-l18-l19`。本次没有再次打开该现场页面。
- **W09当前修订v02完整审阅稿：** `lessons/boya-elementary-i/lesson-18/10-design/reviewed/y1-w09-l18-l19-v02/review.md`。同目录 `student.md`、`teacher.md`、`source-check.md`。review第3行明确写“待用户审阅；未核准、未制作新版图片或投影片”，共15页。
- W09 v02研究包：`lessons/boya-elementary-i/lesson-18/10-design/research/y1-w09-l18-l19/v02/research-record.json`，真实会话记录为 `https://chatgpt.com/c/6aec03f4-cef0-83ec-aaa9-b762a9d97477`，捕获时间2026-11-05 11:37:26 +07:00。本次prompt、response、sources、adaptation、review五项哈希均匹配；没有把v01批准套到v02。
- 主agent本轮实际运行W09 v02第18课与第19课的 `classroom-research` 门禁，均返回 `ready`、`write_performed=false`。研究门禁通过不等于v02内容批准。

## 新课来源与限制

可检索教材来源为 `textbooks/boya-elementary-i/source/derived/teaching-materials-database.sqlite`，本次以SQLite只读模式读取 `lesson_index`、`lesson_source_status` 和 `source_pages`。

| 课次 | 数据库课名 | 印刷页范围 | OCR扫描页范围 | 数据库现状 |
|---|---|---|---|---|
| 20 | 我想请一天假 | 170—179 | 181—190 | OCR 10页；词语26；语法10；reference_sentences 0 |
| 21 | 每个人要说多长时间 | 180—188 | 191—199 | OCR 9页；词语24；语法12；reference_sentences 8 |
| 22 | 明天你下了课去哪儿 | 189—197 | 200—208 | OCR 9页；词语26；语法9；reference_sentences 8 |
| 23 | 假期有什么打算 | 198—208 | 209—219 | OCR 11页；词语28；语法8；reference_sentences 6 |
| 24 | 学得怎么样 | 209—217 | 220—228 | OCR 9页；词语25；语法8；reference_sentences 7 |
| 25 | 准备好了吗 | 218—226 | 229—237 | OCR 9页；词语31；语法11；reference_sentences 8 |

六课的canonical_source_path均为空，canonical_source_status为 `not_materialized_in_repo`，来源状态为 `pdf_ocr_extracted_needs_translation_and_manual_review`。`course/lesson-registry.json` 尚未注册第20—25课。数据库内容可作为研究输入，不能表述为已经人工核准的教材内容。数据库README特别说明第20课重点句未完整入表，应核对扫描页190，不能因reference_sentences为0而断言教材没有重点句。

**整库审核证据已由本轮用户确认补足。** 初检时Book I README、2026-09-22 crosscheck及SQLite metadata没有提供整库教师审核完成证据，故当时记为unknown，而非认定用户从未审核。随后用户明确回复“已確認，沿用現有版本”；主agent已将该决定、范围和来源哈希保存在 `.agent/runs/20261105-year1-remaining-openslide-review/source-library-decision.md`。本次继续沿用现有版本；历史OCR／候选状态及已知缺口保留，不因这项确认改写为每条数据皆人工核准。每课canonical source未实体化和整库审核是两件事；`not_materialized_in_repo` 不等同整库未审核。

每课现有线上文件路径模式：`lessons/boya-elementary-i/lesson-XX/10-design/pptx-draft/online/lesson-XX-在线预习.pptx`。线上PPTX存在不构成实体课内容批准，也不授权复用为原生OpenSlide审阅稿。

## W13、W14权威安排与缺口

直接读取学期手册所得：W12目标是25课首轮覆盖；W13补强与缓冲；W14课程整合评量。

- W13手册要求补个人听说缺口、完成迁移任务和评量形式说明；更新覆盖与个人证据；整周仍为200分钟，不重复计算补课与综合活动。对应全册覆盖表、个人缺口清单及补强前后记录尚未在本次范围找到当前完整输入，不能先假设每人相同缺口，也不能把教材“上过”当成学生“掌握”。
- W14手册列个人听力、双人即时互动、个人简述、反馈和重做；每人保留这几类证据。按实际到课人数安排轮换；校方正式考试日期另行核实。本次没有核定最终试卷、到课人数、轮换表或考试日期。
- 两周均没有新的独立教材lesson_key。当前研究门禁按lesson_keys绑定，不能擅造lesson-26或把全册范围只挂在某一课冒充完整覆盖；后续研究包需如实表达实际覆盖课次及周范围。

## dashboard过时项

`dashboard/data/progress.json` 是本机持久数据，不是内容批准来源。L16—17 slides=done，但next仍写“审阅内容草稿，确认后制作课件”，evidence仍指旧的课程级w08草稿；L18—25 slides=unknown，其中L18—19与现存v01原生制作记录不一致。L20—25的unknown不能解释为已经做过审阅。旧周次的done仅在此记录为用户手动状态，本次没有重做旧课件验收。

本次保留dashboard原数据，没有替用户将内容批准、技术完成、课堂接受或发布状态合并。

## 研究环境初检与恢复

初检时主agent现场发现本机Mac处于锁定状态、Work本地浏览器工具被禁用，曾无法进入真实ChatGPT研究会话，因而向用户说明阻断。随后本轮已恢复Chrome扩展DOM浏览器能力；本盘点agent实际新建独立Chrome研究tab，提交W13／W14研究提示，并观察到ChatGPT搜索公开来源和生成回复。会话：`https://chatgpt.com/c/6aec5585-d354-83ec-b3e2-b530bfe21d91`。不再把先前环境问题描述为当前阻断。

后续状态以各周真实研究记录、稿件和门禁报告为准；研究生成中不等于完整研究证据已保存。依 `docs/workflow/classroom-chatgpt-research-gate.md`，先保存提示词、完整回复、会话链接及来源核对，再进行改写及classroom-research门禁。没有伪造会话或以agent构思替代当前研究。

## W13／W14本轮后续结果

真实研究已完整结束并于17:22:42 +07:00保存，来源、完整回复、原始提示、会话和改写对照在 `research-w13-w14/`。规划审阅稿在 `w13-v01/review.md`、`w14-v01/review.md`；W13含A／B互斥200分钟路径，B真实教材缺口页明确未填不可投影；W14含28／27人200分钟模拟运行及教师私密答案。全文及实际门禁限制见 `w13-w14-review-qa.md`。

两周classroom-research实际输出均blocked／write_performed=false：全册研究范围中早期课次没有本次具体学生任务，不能虚填25项必做来通过。新增规划不更动W08／W09的既有版本或批准。
