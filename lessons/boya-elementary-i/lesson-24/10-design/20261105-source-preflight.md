# 第24课来源预检与研究提示（2026-11-05）

状态：来源预检／待实际 ChatGPT 研究。本文不是活动方案、学生逐页稿或批准记录。

## 适用范围

- offering_id：2026-fall；class_scope：BOYA-LS-E1-Y1S1-2026F；lesson_key：boya-elementary-i:lesson-24。
- W12（12/07—12/13）合并第24—25课，每周四节、净教学200分钟。课名：学得怎么样。
- W13（12/14—12/20）是200分钟缓冲与全册补强；W14（12/21—12/27）是整合评量计划，不能直接当作学校正式考试日期。
- 依据：dashboard/semester-schedules.js；docs/course-rules/BOYA-LS-E1-Y1S1-2026F/README.md；同目录 BOYA_Y1S1_2026_TBL_AGENT_SPEC_zh-Hans.md 的W12—W14段（约475—520行）。
- 当前checkout缺少 semester-teacher-manual.md；已用 git show vinh-uni-main:course/offerings/2026-fall/博雅汉语听说初级起步篇一/semester-teacher-manual.md 只读核对W12—W14。未切换分支或复制旧版本。指定新教法详案01/02文件在当前checkout缺失，未据此声称完成详案核对。

## 现有材料与状态

- 本课10-design只发现线上预习PPTX：pptx-draft/online/lesson-24-在线预习.pptx；不是实体课OpenSlide逐页审阅稿。
- 未发现本课实体逐页审阅稿、scoped内容批准、研究包或原生OpenSlide成品；不据文件缺失推断线上PPTX获批。
- SQLite来源状态：canonical_source_status=not_materialized_in_repo；project_audio_file_count=0；audio_manifest_path=None。
- 数据库仅供OCR检索，不能替代教材逐页视觉核查。词表 source_printed_page 有已知错配，不把其中24/25等值当教材页码。

## 教材定位与检索结果

数据库：textbooks/boya-elementary-i/source/derived/teaching-materials-database.sqlite。

- 第24课：数据库 source_pages 的扫描页220—228；学期手册范围为印刷P209—217。该范围来自手册／索引，尚未逐页视觉验证。
- 词语出现记录25项：短、书法、拍、帅、开心、删、结束、长、清楚、去年、练习、字、回来、报告、毛笔、确实、照片、放松、岁、狗、手、解决、累、难看、得。这些是OCR参考词条，不能宣称全部已人工核准；不直接复制其拼音与越南文翻译到学生页。

| 语法候选 | 扫描页 | 印刷页字段 | 原状态 |
|---|---|---|---|
| V+得+形容词 | 227 | 216 | explicit_section_ocr_needs_manual |
| V+得怎么样 | 227 | 216 | explicit_section_ocr_needs_manual |
| 的名词化+都 | 227 | 216 | explicit_section_ocr_needs_manual |
| 到结果补语（回到） | 227 | 216 | explicit_section_ocr_needs_manual |
| 都……了 | 227 | 216 | explicit_section_ocr_needs_manual |
| 不+V条件省略 | 227 | 216 | explicit_section_ocr_needs_manual |
| 真／挺+形容词 | 227 | 216 | explicit_section_ocr_needs_manual |
| 帮+人+V | 227 | 216 | explicit_section_ocr_needs_manual |

语法候选不是已批准教学目标；尤其由重点句归纳的条目须回到具体句子核对，不把候选数等同本课必练语法数。

## 音频边界

本课未发现项目音频文件及manifest；OCR中的Audio编号只是教材标签，不证明录音存在、语义匹配或可播放。后续若采用教师原创朗读，须完整保存教师稿与答案依据，学生写“听老师读”，不得伪造出版社Audio编号。

## W13／W14范围与未决输入

- W12规划的学生证据是有具体例子的表现反馈、准备状态和下一步；这只是既有课程目标，尚未生成本次活动。
- W13根据前12周实际覆盖和个人证据选缺口。当前未取得真实缺口清单，不能替班级假定薄弱项目，也不能把旧spec中的示例综合任务直接当成本次研究结论。200分钟是同一周总预算，补课、综合任务及预演不能重复计时。
- W14既有容量估算：说明／个人听力／独立准备50分钟；口头轮转100分钟；反馈重做和归档50分钟。28人、14对各6分钟只是规划，须按实际人数和考试日程复算。正式题卡与新听力不得提前出现在预演中。
- 缺口、到课人数、正式考试日期、评分制度与正式音频尚待真实资料；本文件不新增考试或成绩要求。

## 可直接提交给ChatGPT的完整研究提示词

以下是待发送提示，尚未实际发送或取得回复。研究完成后保存原始提示、完整回复、真实会话链接、来源访问核对和后续改写对照，再进入逐页审稿；不得把此提示文件当研究完成。

```text
请为荣市大学2026秋季本届一年级第一学期《博雅汉语听说·初级起步篇I》研究W12（第24—25课，200分钟）以及后续W13缓冲与W14整合评量的可行教法。先进行来源研究并说明证据适用范围，不要直接沿用旧方案或把OCR候选当官方语法目录。

班级身份：offering_id=2026-fall，class_scope=BOYA-LS-E1-Y1S1-2026F。使用简体中文。每节50分钟，每周4节净教学200分钟；线上准备另计，未预习者需能在课堂进入任务。程度混合，不按自报HSK永久分组；免练只针对已有独立听懂和口头回应证据的具体目标。每人应有轻量独立听说证据，教师观察可轮换，不以小组成果代替个人表现。

W12既有目标：根据具体表现给简短反馈；听懂准备进度；区分已完成、未完成与信息不清；找出缺口并说明下一步。请研究怎样让表现评价与结果状态的区别真正进入学生使用语言的任务，而不是只在教师反馈中提到。第24课《学得怎么样》教材印刷P209—217，扫描220—228；第25课《准备好了吗》印刷P218—226，扫描229—237。下列附带原始OCR用于理解材料，可能有错字、漏字、顺序问题；不擅自将其标为教材已核实。

研究输出须包含：适合此班的教法及其理由、必要输入与答案依据、学生具体动作和可检查的口头成果、程序负担、整周分钟预算、全体参与方式、支持与新输入延伸的区分、同内容改进重说与新情境迁移的区分、逐课教材目标如何进入学生任务、可能误解和删减无必要手续的建议。请引用可访问的教学研究／权威来源，并区分方法证据、教材事实和原创建议。不要编造已试教结果或来源访问。

后续投影采用可直接编辑文字及独立可拖动元素的原生OpenSlide，学生正文1920×1080默认56px、最低54px；因此研究方案必须适合清楚的记录表、材料、完整问题与简洁可执行指示。参考初级11—12、13—14课以及准中级4—5课的页型功能：听记及资料→核对发表、选择计划→完整汇报、完整六格图叙事、综合问题与表达支持；不能机械照抄固定活动数／页数或所有页型。公共资料和私有角色资料分清，听前不泄露答案。未来新课不加“今天我能说清什么”或等价自动结尾。不要只有“轮流发表、提问、回答、必要时修改”的空泛指令。

出版社音频目前本课未取得，不可假装已试听或指定存在的文件。可以研究完整教师原创朗读的适用方式，明确原创性质，不伪造Audio编号。

W13（12/14—12/20）：200分钟缓冲与全册补强。真实覆盖缺口尚未取得，请只给如何根据实际证据选项、缩减综合任务和防止重复预算的方法及待填输入，不替本班编造薄弱点。W14（12/21—12/27）：整合评量计划；正式学校考试日期未定，28人仅容量估算。研究如何在200分钟中采集个人听力、个人简述、双人即时互动和反馈后重做证据，预演不得公开正式数据／答案，不自定成绩比例。不要把W13/W14旧spec示例直接当本次研究结论。

请先分别列两课教材目标与研究覆盖，再说明如何合理合并；不要让某一课语言只留在教师稿。未核实的教材事实明确标待核。

本次预检所附本课数据库OCR原文：

【扫描页220；数据库保存来源：.tmp/ocr-elementary-i/page-220.txt；原记录sha256：c9579a48208f0e9f28c376a1977090fc1165a70e5069c689fd7d745f86cbf3e3】
学得怎么样
第24课
听力录音
词语
24-1
短
duan
short
时间很短
2.
书法
shufa
calligraphy
学书法｜练书法
拍
pai
动
to take （a picture）； to pat
拍照片｜拍电影
4. 帅
shuai
形
handsome
他长得很帅
开心
Kaixin
形
happy
玩儿得很开心
6.
删
shan
动
to delete
删了一些照片
7.结束
jieshu
动
to finish; to end
课结束了
8.长
zhang
动
to grow
孩子长得很快
9. 清楚
qingchu
形
clear
记得很清楚
10. 去年
qunian
名
last year
11.
练习
lianxi
动、名
to practice, exercise
练习口语｜做练习
12.
字
Zi
名
character
写字｜汉字｜一个字
13
回来*
hui lai
to ggo back
旅行回来了
14.
报告*
baogdo
名
report
做报告｜准备报告
15.毛笔
maobi
名
Chinese writing brush
用毛笔练书法
16.
确实*
queshi
really; indeed
确实很累
17.
照片*
zhaopian
名
photo
一张照片
18.
放松*
fangsong
动
to relax
放松一下儿｜放松放松
209

【扫描页221；数据库保存来源：.tmp/ocr-elementary-i/page-221.txt；原记录sha256：877affc68547641886a237fb7444cc6fd729dcab8aeaedce1f34b426ed9a4d53】
博雅汉语听说•初级起步篇I
19.
记*
动
to remember, to bear
in mind
记生词｜记人名
20.
岁*
SUi
years old
他今年20岁
21.
够多*
gOu
动
to suffice; to be enough
时间不够钱够了
22.手
shou
名
hand
一只手｜一双手
23.
解决*
jiejue
动
to solve; to resolve
解决问题｜问题解决了
24.
累*
lei
形
tired
累死了｜累不累
25.
难看
nankan
形
ugly; unsightly
字写得很难看
26.
得*
de
助
structural particle
学得很好｜学得不太好
听说词语
听录音，把拼音写完整
Listen and complete the following Pinyin
24-2
1.写声调
duan（短）
shufa（书法）
pai（拍）
shuai（卯）
kaixin（开心）
shan（删）
jieshu（结束）
jinnian（今年）
zhang（长）
qingchu（清楚）
qunian（去年）
2.写声母
_ian_i（练习）
_（字）
_ui_ai（回来）
do__ao（报告）
ie__u（结束）
ao_Y（毛笔）
_ue__i（确实）
do__ian（照片）
-ang __ong（放松）
3.写韵母和声调
—（记）
S_
-（岁）
g（够）
sh_（手）
-（解决）
1（累）
b_（帮）
H_
|N_
（汉字）
kx
-（开心）
n__k_（难看）
210

【扫描页222；数据库保存来源：.tmp/ocr-elementary-i/page-222.txt；原记录sha256：ebcdd895ffd4cb7aa5a5ca5b877bfe9250046c78d502a84c975495be11d5873c】
第24课
学得怎么样
听录音，在下面的河语中迅速圈出听到的词
• Listen to the recording and
24-3
quickly circle the words you heard in the words below
今年
报告
书法
清楚
毛笔
练习
开心
好看
难看
结束
解决
写字
回来
放松
确实
照片
报告
去年
三
听录音，填空
Listen to the recording and fill in blanks
24-4
1. 累_
-丁
2.夜里两点了
3.学_
•怎么样
4. 对我_
|很难
5. 记_
_很清楚
6.问题_
7._
得很帅
8.|
-了很多照片
9.假期
了
10. 照片已经_
了
四
朗读词语
Read the following woras aloud
1. 学得怎么样（xue de zenmeyang）
学得很好（xue de hen hdo）
长得怎么样（zhdng de zenmeyang）
长得很漂亮（zhdng de hen pidoliang ）
长得很师（zhang de hen shuai）
长得很高（zhang de hen gao）
2. 前年（qiannian）
去年（qunian）
今年（jinnian）
明年（mingnian）
后年（hounian）
前天（qiantian）
昨天（zuotian）
今天 （jintian）
明天（mingtian）
后天（houtian）
3.好看（hdokan）
难看（nankan）
好听（haoting）
难听（nanting）
好吃（hdochi）
难吃（nanchi）
好做（hdo zuo）
难做 （nan zuo）
好走（hdo zou）
难走 （nan zou）
好学（hdo xue）
难学（nan xue）
211

【扫描页223；数据库保存来源：.tmp/ocr-elementary-i/page-223.txt；原记录sha256：5c7fa4eba7acfb57c0e2f980958525f6a58251ea89c405c0c8feb89320c2cd20】
博雅汉语听说•初级起步篇I
五
读词语，连线
Read the words and match the phrases
记
活动
参加
朋友
解决
照片
约
问题
汉字
暑假
报告
删
电影
六
选词填空
Choose the appropriate words and say phrases
开心头疼
有意思
累
1. 长得
2. 跑得
3. 写得
4. 听得
5.玩儿得
6. 假期过得
7.照片拍得
8. 看书看得
听说句子
听求音，填空（可以写拼音） Listen and fill in the blanks （you can write in
24-5
Pinyin）
1. 他昨天确实来了，我记得很
2. 我用毛笔练习书法，练得
3.我写得很慢，半个小时
4. 对大卫来说，写汉字
有点儿难。
5. 拍得不好照片我都
-了。
212

【扫描页224；数据库保存来源：.tmp/ocr-elementary-i/page-224.txt；原记录sha256：ef34637be8bb6f2c95b55c1a781d036a89e82060b97a179e81b5bf8d645a779d】
第24课
学得怎么样
6.我觉得假期
，还有一天就结束了。
7. 老师让我们每个人做一个
8. 他旅行
了吗？
听句子，选择正确回答
Listen to the recording and choose the rght answer
24-6
1.（）A. 正在学中文
B. 唱得不太好
C. 听得不太清楚
2.（）A. 大概20岁
B. 再大一点儿吧
C. 有点儿大
3.（）A.认识，他25岁
B. 他是一个好人
C. 当然，他长得挺帅
4.（）A.拍得挺漂亮
B. 我没删
C. 我放在电脑里了
5.（）A. 上周开始学
B. 不怎么样
C.离得不远
三
听录音中的问题，选择合适的回答，把相关问题前序号填在括号里
Listen
24-7
to the questions, choose the proper answers and fill in the serial numbers of
corresponding questions
（
）假期旅行是最开心。
）今天上午没有课。
）是啊，小孩子长得很快。
）确实是这样，再有十分钟就好了。
）挺好钓，不过没去玩儿，我参加了一个书法班。
） 没有，我记得很清楚。
四
跟着录音重复句子 Listen to the recording and repeat the sentences
24-8
五
两个人一组，互相问答 Ask and answer each other in pairs
1. A：你会写毛笔字吗？写得怎么样？
B：
2. A：什么时候你会觉得很放松？
B：
213

【扫描页225；数据库保存来源：.tmp/ocr-elementary-i/page-225.txt；原记录sha256：5054c2ba6d26a03813211b2789100d0729951cd3f7d9a08210cb2fe0744f4fb6】
博雅汉语听说•初级起步篇I
3.A：去年暑假你干什么了？
B：
4.A：你唱歌唱得怎么样？
B：
5. A：你觉得汉字难写吗？为什么？
B：
6.A：我想要解决汉语听力的问题，你有什么建议？
B：
7.A：三个人吃一斤饺子够不够？
B：
8.A：暑假什么时候开始？什么时候结束？
B：
六
听录音中的三个短语，然后按照正确的顺序组成一句话，并读出来 Listen
24-9
to the three phrases in the recording, then compose a sentence in the correct
order and read it aloud
1.
2.
3.
4.
5.
214

【扫描页226；数据库保存来源：.tmp/ocr-elementary-i/page-226.txt；原记录sha256：8171235e2b97b92cb7f83f45e88084be84ecc3ccddca55b09dc36c1239a77418】
第24课
学得怎么样
听说一段话
听录音，选择正确答案
Listen to the recording and choose the right answer
［第一段录音］ 用毛笔写字好难
24-10
1. 今天下午大卫为什么没去上书法课？（
A. 书法课改时间了
B. 课结束了
C. 身体不舒服
2. 大卫自己觉得书法学得怎么样？（
A. 还不错
B. 不太好
C. 挺好
3.大卫写的书法送给安娜了吗？为什么？（）
A. 送了，他想让安娜帮他看看
B.没送，因为没有时间练习书法
C. 没送，现在写得不好，以后再送
［第二段录音］谈旅行
24-11
1. 玛丽的旅行怎么样？（）
A. 时间很短
B. 累但很开心
C. 回来得很早
2. 旅行回来可以休息几天？（）
A. 三天
B. 好几天
C. 没时间休息
3.玛丽忘了什么？他们打算怎么办？（）
A. 忘了准备礼物，大卫帮她准备
B. 忘了准备报告，大卫帮她准备
C. 忘了上课时间，大卫帮她请了假
［第三段录音］暑假过得很有意思
24-12
1. 那些照片是什么时候拍的？（）
A. 今年暑假
B. 去年暑假
C. 旅行回来以后
2.那些照片拍得怎么样？（
A. 都很好
B. 大部分都删了
C. 有的好，有的不好
215

【扫描页227；数据库保存来源：.tmp/ocr-elementary-i/page-227.txt；原记录sha256：9db49c1d24c9e1280078050aca52d17afb4c5738f2e80c7142b1a9b6562e8993】
博雅汉语听说•初级起步篇1
3.谁长得很师？（
）
A. 一起旅行朋友
B. 拍照片朋友
C. 一起学英语朋友
两三个人一组，互相询问下面的问题，然后每组选一个人报告 In a group
of two or three, ask each other the following questions, and then each group
selects one person to report
1. 互相问假期过得怎么样。
2.互相询问考试考得怎么样。
三
成段表达 Whole passage expression
话题：1.一次有意思的旅行
2.介绍一张照片
参考词语
1. 不太有点儿很非常 特别太⋯⋯了⋯⋯极了
2. 清楚 开心短累 够 照片 解决
参考句式
四
交际练习
Communicative practice
全班分几个小组，每个小组准备材料教另外一个小组的同学学一种语言、
唱一首歌、跳一个舞或者别的技能。教完以后，在课堂上报告自己的小组教了
什么，教得怎么样，学得怎么样，有什么问题，是怎么解决的。
The whole class is divided into several groups. Each group prepares materials to
teach another group of students to speak a language, sing a song, dance or other skills.
After the teaching is finished, please give a report in class, the report should include
the following content: What did your group teach? How was the teaching going? And
how was the study? What problems did you have? How were they solved？
216

【扫描页228；数据库保存来源：.tmp/ocr-elementary-i/page-228.txt；原记录sha256：e2bf87b5d186f13a350c10f17f137725fac8fa7c31f687d2239b288e522b0840】
第24课
学得怎么样
重点句子
1. 你学得怎么样？Ni xue de zenmeyang？
2. 你记得真清楚。Niji de zhen qingchu.
3.昨天坐火车回到北京，都夜里三点了。Zuotian zuo huOche hurddo Beijing，
dou yeli san aian le.
4. 那确实挺累的。Na queshi ting lei de.
5.你不说，我都忘了。Ni bi shuo,wo dou wang le.
6. 拍得不好的都删了。Pai de bi hdo de dou shan le.
7. 他帮我解决了很多问题。Ta bang wo jiejue le hen duo wenti.
217

```

## 继续工作的实际阻挡

尚无本次真实ChatGPT研究回复、会话链接、来源核对与改写对照。初始Mac锁定／Work本地browser禁用由主agent核实；随后用户已解锁联网，主agent已在native CUA打开Chrome ChatGPT并开始本次实际研究。本agent未操作共享浏览器。此预检自身尚未收到／保存该研究回复，研究完整性以主agent随后保存的真实会话证据为准。研究门禁完成前不能自行写活动逐页审阅稿。另须完成教材扫描页视觉核对；数据库OCR及现有线上PPTX不能代替该检查。

## 本轮后续完成记录

此预检保留准备阶段状态。其后用户已明确确认沿用现有来源版本；真实ChatGPT研究已完成，见lesson-24/10-design/research/y1-w12-l24-l25/v01/session.md及research-record.json；完整10页审阅包见lesson-24/10-design/reviewed/y1-w12-l24-l25-v01/review.md。第24、25课classroom-research均ready，证据见gate-results.json。该状态不等于具体内容批准或原生课件完成。
