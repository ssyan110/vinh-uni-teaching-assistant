# 第25课来源预检与研究提示（2026-11-05）

状态：来源预检／待实际 ChatGPT 研究。本文不是活动方案、学生逐页稿或批准记录。

## 适用范围

- offering_id：2026-fall；class_scope：BOYA-LS-E1-Y1S1-2026F；lesson_key：boya-elementary-i:lesson-25。
- W12（12/07—12/13）合并第24—25课，每周四节、净教学200分钟。课名：准备好了吗。
- W13（12/14—12/20）是200分钟缓冲与全册补强；W14（12/21—12/27）是整合评量计划，不能直接当作学校正式考试日期。
- 依据：dashboard/semester-schedules.js；docs/course-rules/BOYA-LS-E1-Y1S1-2026F/README.md；同目录 BOYA_Y1S1_2026_TBL_AGENT_SPEC_zh-Hans.md 的W12—W14段（约475—520行）。
- 当前checkout缺少 semester-teacher-manual.md；已用 git show vinh-uni-main:course/offerings/2026-fall/博雅汉语听说初级起步篇一/semester-teacher-manual.md 只读核对W12—W14。未切换分支或复制旧版本。指定新教法详案01/02文件在当前checkout缺失，未据此声称完成详案核对。

## 现有材料与状态

- 本课10-design只发现线上预习PPTX：pptx-draft/online/lesson-25-在线预习.pptx；不是实体课OpenSlide逐页审阅稿。
- 未发现本课实体逐页审阅稿、scoped内容批准、研究包或原生OpenSlide成品；不据文件缺失推断线上PPTX获批。
- SQLite来源状态：canonical_source_status=not_materialized_in_repo；project_audio_file_count=0；audio_manifest_path=None。
- 数据库仅供OCR检索，不能替代教材逐页视觉核查。词表 source_printed_page 有已知错配，不把其中24/25等值当教材页码。

## 教材定位与检索结果

数据库：textbooks/boya-elementary-i/source/derived/teaching-materials-database.sqlite。

- 第25课：数据库 source_pages 的扫描页229—237；学期手册范围为印刷P218—226。该范围来自手册／索引，尚未逐页视觉验证。
- 词语出现记录31项：聚餐、输、外卖、订、懂、对方、赢、烤鸭、充值、结果、纠正、杯子、碗、洗、比赛、干净、带、辛苦、收到、办法、声调、更、到、交、努力、简单、节目、学期、商店、表演、晚会。这些是OCR参考词条，不能宣称全部已人工核准；不直接复制其拼音与越南文翻译到学生页。

| 语法候选 | 扫描页 | 印刷页字段 | 原状态 |
|---|---|---|---|
| 结果补语好／干净／清楚 | 237 | 226 | sentence_inferred_ocr_needs_manual |
| 吗问句 | 237 | 226 | sentence_inferred_ocr_needs_manual |
| 什么列举（杯子、碗什么） | 237 | 226 | sentence_inferred_ocr_needs_manual |
| 都 | 237 | 226 | sentence_inferred_ocr_needs_manual |
| 会+V | 237 | 226 | sentence_inferred_ocr_needs_manual |
| 好几个+名词 | 237 | 226 | sentence_inferred_ocr_needs_manual |
| V得更+形容词 | 237 | 226 | sentence_inferred_ocr_needs_manual |
| 该+V+了 | 237 | 226 | sentence_inferred_ocr_needs_manual |
| 为+对象+V | 237 | 226 | sentence_inferred_ocr_needs_manual |
| 也+没+V | 237 | 226 | sentence_inferred_ocr_needs_manual |
| 时量 | 237 | 226 | sentence_inferred_ocr_needs_manual |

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

【扫描页229；数据库保存来源：.tmp/ocr-elementary-i/page-229.txt；原记录sha256：dc3936aecc7d19ab3b45d7be1f0a4a79adf12f171d48a7e9afeda340e8cc37ed】
准备好了吗
第25课
听力录音
词语
25
1.
聚餐
ju can
to dine together
一次聚餐
2.
输
shu
动
to lose
比赛输了
外卖
wdimai
名
takeout
叫外卖｜送外卖
4.订
ding
动
to book
订机票｜订座位
5.懂*
dong
动
to understand
听懂了｜听不懂
对方
duifang
名
the opposite side
对方和我方谁输了
ying
动
to win
比赛嬴了
烤鸭
kdoya
名
roast duck
一只烤鸭
充值
chong zhi
top up; recharge
给手机充值
10.
结果
jieguo
名
result
比赛结果
11.
纠正
jiuzheng
动
to correct
纠正声调
12.
杯子
beizi
名
cup
一个杯子
13.
矽*
wan
名
bowl
一个碗｜一碗米饭
14. 洗*
xi
动
to wash
洗衣服｜洗手
15.
比赛*
bisai
名
match; competition
篮球比赛｜参加比赛
16.
干净*
ganjing
形
clean
洗得很干净
17. 帯*
dai
动
to bring
带了两个朋友
18.
辛苦
xinku
形
hard; toilsome; laborious
练习得很辛苦
218

【扫描页230；数据库保存来源：.tmp/ocr-elementary-i/page-230.txt；原记录sha256：14571a54739d2c38a6ddec7f9cd5d940b27ca84a257b5ee33c8445cef955f7ba】
第25课
准备好了吗
19.
收到
shouddo
动
to receive
收到短信
20.
办法*
banfa
名
method; means
简单办法｜好办法
21.
声调*
shengaido
名
tone
汉语的声调
22.
更
geng
到
more
昨天热，今天更热
23.
交
JiaO
动
to hand over
交钱｜交电话费
24. 努力＊
nuli
形
hard; arduous
努力学习｜努力练习
25.
简单*
jiandan
形
simple
很简单
26.
节目*
jiemu
名
program
表演节目｜一个节目
27.1
学期*
xueqi
名
semester
这个学期｜上个学斯
28.
商店*
shangaian
名
shop; store
一家商店
29.
表演*
bidoyan
动
to perform
表演节目
30.
晚会*
wdnhui
名
evening party
开一个晚会
听说词语
听录音，把拼音写完整
Listen and complete the following Pinyin
25-2
1.写声调
ju can（聚餐）
ka（卡）
shu（输）
waimai（外卖）
ding （订）
dong（懂）
duifang（对方）
ying（赢）
kaoya（烤鸭）
chong zhi（充值）
jieguo（结果）
jiuzheng（纠正）
2.写声母
ei_i（杯子）
an（碗）
（洗）
_ai（比赛）
an_ing（干净）
ai（帯）
219

【扫描页231；数据库保存来源：.tmp/ocr-elementary-i/page-231.txt；原记录sha256：df45d131800149eb64b3c892a32f86b2b4260e3ab4c5dfd8383e6a390c173875】
博雅汉语听说•初级起步篇I
in_u（辛苦）
Ou_ao（收到）
an__a（办法）
_eng__ido（声调）
3.写韵母和声调
9
（更）
-（交）
n-
-（努力）
（简単）
m
-（节目）
x__9-
（学期）
sh
（商店）
-y_（表演）
w_h
（晚会）
听录音，在下面的词语中迅速圈出听到的词
Listen to the recording and
25-3
quickly circle the words you heard in the words below
干净
外卖
烤鸭
晚会
聚䬸
节目
结果
比赛
辛苦
对方
声调
纠正
充值
努力
收到
办法
输赢
表演
听录音，填空
Listen to the recording and fill in blanks
25-4
1. 洗
了
2.准备_
-丁
3. 果
好了
4. 听_
-了
5.看
了
6. 对方打得_
一好
7. 比赛打
8.充值卡买_了
9. 怎么
钱
10.外卖
四
朗读词语
Read the following words aloud
1. 订外卖（ding waimai）
叫外卖 （jido wdimai）
送外卖（song waimai）
一份外卖yi fen waimai）
2. 聚餐 （ju can）
聚会 （juhui）
聚在一起 （ju zai yiqi）
餐厅（canting）
中餐（zhongcan）
西餐（xican）
早餐（zdocan）
午餐（wiican）
晚餐（wdncan）
220

【扫描页232；数据库保存来源：.tmp/ocr-elementary-i/page-232.txt；原记录sha256：458cc08ff75e21e53cdb3380e313f58b61b6bf0a4e6ee9f4a5d966904e6d26ac】
第25课
准备好了吗
3.手机SIM卡 （shouji SiM ka）
充值卡（chongzhika）
银行卡（yinhangka）
刷卡（shua ka）
公交卡（gongjiaokd）
一张卡 （yizhang ka）
4.充值（chong zhi）
充电（chong dian）
充多少钱（chong duoshao qian）
充一会儿电（chong yihuir dian）
给手机充值 （gei shouji chong zhi）
5. 听懂了 （tingdong le）
看懂了（kandong le）
读懂了（dudong le）
没听懂（mei tingdong）
没看懂（mei kandong）
没读懂 （mei dudong）
五
说出下列词语的反义词
Write down the antonyms of the following words
1. 输一
2. 上车-
3. 错一
4. 难看一
5.短—
6. 结束一
六
填空说短语
Fill in the blanks and say phrases
例 已经准备好了
1.长得_
2. 跑得
3.和朋友约_
了
4.说得太快，没听
5. 比赛打
了
6. 声调说
了
7.车票订
了
8.找_
—一本有意思书
9. 衣服都洗
-了
10. 昨天没看
-他
11. 没收_
你短信
12. 节目表演
-丁

【扫描页233；数据库保存来源：.tmp/ocr-elementary-i/page-233.txt；原记录sha256：a0c8a800c1e42d778a5939fbe4dfc0470e1301e0bc7d9e8f10dd11e0f5915dc4】
博雅汉语听说•初级起步篇I
听说旬子
一
听录音，填空（可以写拼音）
Listen and fill in the blanks （you can write in
25-5
Pinyin）
1. 聚餐用的杯子和碗
都准备好了。
2.我们很努力，可是
还是输了。
3. 晚会_
还没准备好呢。
4.第一次上课的时候我
_教室。
5.我们从饭店
两只烤鸭。
6. 打电话叫个
吧。
7.比赛时候
打得更好一点儿。
8.我请老师帮我纠正
问题。
听句子，选择正确回答
Listen to the recording and choose the right answer
25-6
1.（
） A. 还没考
B. 今天考完
C. 考得不太好
2.（
） A. 准备好了
B. 人挺多
C. 再多准备一点儿吧
3.（
） A. 手机丟了
B. 你该充值了
C. 没听见电话响
4.（
） A. 您要多少钱的
B. 已经充完值了
C.卖了两张卡
5.（）A. 我要送外卖
B. 太贵了
C. 谢谢，给你钱
听录音中的问题，选择合适的回答，把相关问题前序号填在括号里 Listen
25-7
to the questions, choose the proper answers and fill in the serial numbers of
Corresponding questions
（
）不会吧，昨天都约好了。
） 可以啊，打这个电话就行。
）应该没问题，他的汉语好极了。
） 打得不太好，输了。
222

【扫描页234；数据库保存来源：.tmp/ocr-elementary-i/page-234.txt；原记录sha256：9e99b822772d579399d717390ee17282586c2d4d03dc06277d44ded65c5e1659】
第25课
准备好了吗
（
）输赢不重要，努力就行了。
（
） 一般都是我洗。
）考得不太好，这次考试没准备好。
（
）你先去学校书店看看吧，或者上网买。
四
跟着录音重复句子 Listen to the recordind and repeat the sentences
25-8
五
两个人一组，互相问答 Ask and answer each other in pairs
1. A：你觉得你的汉语声调说得怎么样？
B：
2.A：你希望别人纠正你的声调吗？
B：
3.A：上课时老师说的话你都能听懂吗？
B：
4.A：你一般怎么给手机充值？
B：
5.A：你一般上网订火车票还是去车站买票？为什么？
B：
6.A：你喜欢吃食堂还是叫外卖？为什么？
B：
7.A：你常常和同学们一起聚䬸吗？聚賓的时候要准备什么？
B：
8. A：什么时候可以知道考试的结果？
B：
223

【扫描页235；数据库保存来源：.tmp/ocr-elementary-i/page-235.txt；原记录sha256：62c8b341210d5564195960cf66b446704c65d81b9998138e2a2334d85655005f】
博雅汉语听说•初级起步篇I
听录音中的三个短语，然后按照正确的顺序组成一句话，并读出来 Listen
25-9
to the three phrases in the recording, then compose a sentence in the correct
order and read it aloud
1.
2.
3.
4.
5.
6.
听说一段话
听录音，选择正确答案
： Listen to the recording and choose the right answer
［第一段录音］ 聚督准备好了吗
25-10
1. 他们正在说什么？（
A. 明晚聚餐东西
B. 去饭店吃烤鸭
C. 从饭店叫外卖
2. 大卫觉得安娜准备得怎么样？（
）
A. 非常好
B. 有点儿少
C. 太多了
3. 李军会带几个朋友来参加聚䬸？（
A. 没说清楚
B. 十几个
C. 两个
4.他们打算怎么准备烤鸭？（
A. 去饭店买
B. 让饭店送外卖
C.自己做
224

【扫描页236；数据库保存来源：.tmp/ocr-elementary-i/page-236.txt；原记录sha256：dd0a3ba9bce3d9d84b516ed20f35a0b0284e6518a69845d42d2060fa1657d868】
第25课
准备好了吗
［第二段录音］ 比赛打输了
25-11
1. 篮球比赛的结果怎么样？（）
A. 打贏了
B. 打输了
C. 还不知道
2. 马克觉得为什么会有这样的结果？（
）
A. 没准备好
B. 准备时间不够
C. 对方打得更好
［第三段录音］ 手机该充值了
25-12
1.女的请李军帮她干什么？（）
A. 发短信
B. 看短信
C. 给手机充值
2. 女的打算怎么给手机充值？（
A. 去银行交钱
B. 请李军帮助
C. 买手机充值卡
3.在哪儿可以买到手机充值卡？（
）
A. 银行
B. 商店
C. 食堂
［第四段录音］开晚会
25-13
1.说话人和安娜打算一起做什么？（）
A. 在晚会上表演
B. 纠正声调
C. 跟张红吃饭
2.她们和张红约好了干什么？（ ）
A. 一起表演节目
B. 安排晚会节目
C. 纠正声调
3. 张红为什么没来？（
）
A. 她忘了
B. 听错了地点
C. 记错了时间
二两个人一组，进行对话练习
Work in pairs, make a dialogue
1. 谈论学汉语的方法
（1）你觉得学汉语的问题是什么？
（2）你认为怎么学更好？
2. 谈一谈聚会的准备
（1）你组织聚会都准备了什么（吃的、喝、用的、节目、活动等）？
（2）你准备得怎么样了？
225

【扫描页237；数据库保存来源：.tmp/ocr-elementary-i/page-237.txt；原记录sha256：65c7c2edfdaaa758805852e058fe4c8fbdbbeaff9a19789753736f63de0157ff】
博雅汉语听说•初级起步篇I
（3）你认为还要准备什么？
三
选择下面钓一个话题，进行成段表达 Select one of the following topics and
make a whole passage expresson
1.我已经准备好了考试、假期旅行、节目等。
2. 这个学期我的汉语学习情况。
四
交际练习
Communicative practice
全班分为A、B两组，每组商量准备一个晚会，安排晚会的活动和节目，然
后两组都要请老师参加。但老师只能参加一个组的活动，两个组要想办法说服
老师参加自己组的晚会。
The whole class is divided into two groups, A and B. Each group will discuss
about preparing for a night party and arrange the activities and performances for the
party. Then both groups should ask the teacher to join in. But the teacher can only join
in one group. So both groups should try to convince the teacher to attend the party of
their own group.
重点句子
1. 明天晚上的聚餐准备好了吗？Mingtian wdnshang de ju cain zhinbei hdo le ma？
2. 杯子、碗什么我都洗干净了。Beizi、 wdn shenme de wo dou xi ganjing le.
3. 李军说他会带好几个朋友来呢。LiJin shuo ta huiddi hdo ji ge pengyou lai ne.
4. 他没说清楚。Ta mei shuo qingchu.
5. 对方打得更好。Duifang da de geng hao.
6.你手机该充值了。Ni de shouji gai chong zhi le.
7. 可以用微信为手机充值。Keyi yong weixin wei shouji chong zhi.
8. 我们等了半天，张红也没来。Wimen dengle bantian, Zhang Hong ye mei lai.
226

```

## 继续工作的实际阻挡

尚无本次真实ChatGPT研究回复、会话链接、来源核对与改写对照。初始Mac锁定／Work本地browser禁用由主agent核实；随后用户已解锁联网，主agent已在native CUA打开Chrome ChatGPT并开始本次实际研究。本agent未操作共享浏览器。此预检自身尚未收到／保存该研究回复，研究完整性以主agent随后保存的真实会话证据为准。研究门禁完成前不能自行写活动逐页审阅稿。另须完成教材扫描页视觉核对；数据库OCR及现有线上PPTX不能代替该检查。

## 本轮后续完成记录

此预检保留准备阶段状态。其后用户已明确确认沿用现有来源版本；真实ChatGPT研究已完成，见lesson-24/10-design/research/y1-w12-l24-l25/v01/session.md及research-record.json；完整10页审阅包见lesson-24/10-design/reviewed/y1-w12-l24-l25-v01/review.md。第24、25课classroom-research均ready，证据见gate-results.json。该状态不等于具体内容批准或原生课件完成。
