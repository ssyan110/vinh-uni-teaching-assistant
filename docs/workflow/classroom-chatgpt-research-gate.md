# 实体课活动 ChatGPT 研究门禁

2026-11-04起，所有新设计或实质重设计的实体课活动，先实际使用ChatGPT研究并保存完整记录，再编写方案。旧研究可供背景参考，不能代替本次会话。已完成课件及旧核准记录保持历史状态，不补造研究记录。

顺序：核对教材与班级→实际ChatGPT研究→保存提示、完整回复、会话链接→核对来源→编写改写对照和审阅稿→运行classroom-research→内容审阅→用户核准→content-approval及classroom-native。研究未完成、无法登录或无法保存时，报告实际阻断，不继续自行设计后标成研究产物。没有新增人工批准阶段。

每课 `10-design/research/<artifact-id>/<version>/research-record.json`：

```json
{
  "provider": "ChatGPT", "status": "captured",
  "lesson_keys": ["boya-elementary-i:lesson-18", "boya-elementary-i:lesson-19"],
  "offering_id": "2026-fall", "artifact_id": "y1-w09-l18-l19",
  "class_scope": "BOYA-LS-E1-Y1S1-2026F",
  "conversation_url": "https://chatgpt.com/c/ACTUAL-CONVERSATION-ID",
  "captured_at": "ACTUAL-ISO8601-TIME-WITH-TIMEZONE",
  "adapted_at": "ACTUAL-LATER-ISO8601-TIME-WITH-TIMEZONE",
  "sources_verified": true,
  "prompt": {"path": "PROJECT-RELATIVE-PATH", "sha256": "ACTUAL-HASH"},
  "response": {"path": "PROJECT-RELATIVE-PATH", "sha256": "ACTUAL-HASH"},
  "sources": {"path": "PROJECT-RELATIVE-PATH", "sha256": "ACTUAL-HASH"},
  "adaptation": {"path": "PROJECT-RELATIVE-PATH", "sha256": "ACTUAL-HASH"},
  "review": {"path": "PROJECT-RELATIVE-PATH", "sha256": "ACTUAL-HASH"}
}
```

五个文件必须非空、在对应课的10-design内、哈希匹配；合并课可在一个覆盖课次的10-design内保存共享研究包，lesson_keys须列出全部覆盖课次；每课仍须独立保存内容批准记录，并绑定同一完整合并审阅稿的哈希。若各课使用不同审阅稿或不同研究包，应逐课运行门禁，不得用一个包冒充其他版本。prompt/response保存原始全文，不能以摘要代替。sources记录实际访问的链接、核对结果和适用限制；adaptation逐项说明取用、删除或改写及原因。review是当前完整活动审阅稿。captured_at是完整回复保存时间，必须不晚于改写时间；不得修改文件时间冒充先研究。系统无法从哈希证明人机过程真实，仍须保存可回看的真实会话。

审阅前：

```bash
python3 scripts/production_gate.py --purpose classroom-research --lesson-key boya-elementary-i:lesson-18 --offering-id 2026-fall --artifact-id y1-w09-l18-l19 --class-scope BOYA-LS-E1-Y1S1-2026F --research-record lessons/boya-elementary-i/lesson-18/10-design/research/y1-w09-l18-l19/v01/research-record.json
```

后续 `--purpose content-approval --artifact-scope classroom`、`--purpose classroom-native` 和 `agent_loop.py init` 同时传 `--research-record`。缺失即阻断；没有跳过参数。用户批准不能自动补足研究证据。原始研究保持不变，审阅稿改动后需更新改写记录、研究清单哈希，并按现有流程核准新内容版本。

2026-11-05 既有版本维护：2026-11-04之前的真实 scoped 内容批准，只有来源、审阅稿、核对报告和批准证据哈希仍全部匹配时，才可原样复核而不补造研究。此路径只允许保持已批准教学内容的技术／排版维护；新活动、实质重设计或改变审阅稿必须取得新版本批准并按当前研究规则检查。保留历史批准不能授权新内容。

## 逐课与用户要求覆盖核对（2026-11-05 11:21:16 +07:00起捕获的新研究）

问题源于执行与审查：第18—19课v01的研究提示已列第19课「又／再」，改写却只把它留在教师反馈，学生页的活动05没有明确让学生练习；研究真实性、哈希及原生技术门禁本身无法检查语法是否真正进入学生任务。用户之后新指定两课各有一张看图说故事；v01当时的研究提示只要求一页六格图，不能据此声称当时已经有每课一图的明确要求。新要求必须进入下一版本，而不是追溯认定原批准无效。

新研究记录须新增 `coverage_check`。`student_copy` 绑定完整学生稿的项目相对路径和 SHA-256，全文须包含在 `review` 所指完整审阅包。`lessons` 按 `lesson_keys` 每课各列至少一项对象，含 `requirement`（教材或本次决定中的目标）、`student_action`（学生实际要做什么）和 `review_excerpt`（学生稿中逐字存在的任务或素材片段）。`user_requests` 用相同字段逐项记录当前用户明确要求；确实没有明确活动要求时可填空数组并写 `no_explicit_activity_requests: true`。只存在教师稿的活动不得冒充学生可见任务。图画叙事可用学生稿中描述画面／情节与口头任务的片段，不强制每一课都安排漫画；当用户明确要求每课一张时，应逐课列出并确保审阅稿体现。

门禁校验覆盖课键、字段、学生稿哈希及片段与学生稿的实际对应关系；它不能知道用户要求是否被有意漏写，也不能评判教学设计、文化事实或图画是否易懂。制作者必须先逐项对照实际教材、用户要求和同课程参考，再人工审查情节及课堂时间。不得捏造覆盖字段或把课名、标题当作已完成的学生练习。之前已保存的研究包不因新字段追溯失效；改变教学内容须按新版本研究与批准流程处理。

内容批准记录必须绑定实际使用的研究清单 SHA-256，可在顶层填写 `research_record_sha256`，或把该清单列入已绑定的 `artifacts`。捕获、改写、批准的时间须依次成立。合并课件的每个课次都须在该学期课次登记中解析，并独立通过本版本的批准检查。既有分课留档只有在完整研究内容与时间一致时才能共用；已核对的 W11 v04 历史决定只兼容其原始文件哈希。
