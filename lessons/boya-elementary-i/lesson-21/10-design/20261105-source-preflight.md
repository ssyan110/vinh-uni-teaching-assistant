# 第21课来源前检（2026-11-05）

状态：来源检索与研究提示已备。未实际提交ChatGPT，未取得本次完整研究回复；本文件不是活动审阅稿或内容批准。

- offering_id：2026-fall
- class_scope：BOYA-LS-E1-Y1S1-2026F
- lesson_key：boya-elementary-i:lesson-21
- 课名：《每个人要说多长时间》
- 计划周次：W10（11/23–11/29），与第20课共用200分钟。依据 `dashboard/semester-schedules.js` 和 `docs/course-rules/BOYA-LS-E1-Y1S1-2026F/BOYA_Y1S1_2026_TBL_AGENT_SPEC_zh-Hans.md`。计划不代表已授课。
- 教材范围：印刷P180–188；扫描PDF 191–199。页码由课程规范与数据库课次页映射交叉定位，不采用词语表的旧source_printed_page。
- 结构化主来源：`textbooks/boya-elementary-i/source/derived/teaching-materials-database.sqlite`，SHA-256 `dc517385b13738714b7aa21bf2ab6bee62b326c2544173d397ed2e9bb8c0d054`；只读查询。
- 分页OCR：9页，路径 `.tmp/ocr-elementary-i/page-191.txt` 至 `.tmp/ocr-elementary-i/page-199.txt`。下方提示保留数据库原文；本次未视觉复核扫描图，OCR错字和标点不构成核准教材。 本课9个OCR本地文件均存在，逐个SHA-256与数据库source_sha256一致。未打开原扫描图，不能据此断言PDF与OCR无差异。
- 目标：多长时间、考试组成、因为……所以……、对……来说、提前、故障和耽误；区分时间点与持续时长。

## 检索结果与限制

`lesson_source_status` 当前显示 canonical_source_path=null、canonical_source_status=not_materialized_in_repo、canonical_approved=null、audio_manifest_path=null、project_audio_file_count=0。
数据库词语24项、语法候选12项。语法候选状态为sentence_inferred_ocr_needs_manual，不能将候选数量当完整覆盖核准。第20课重点句参考表缺失，须直接回PDF190/OCR核对。

本课 `10-design` 检索仅有线上预习PPTX；没有课堂学生／教师逐页审阅稿、classroom批准记录或research-record。线上PPTX不能授权实体课内容。

课程决策读取：`docs/course-rules/BOYA-LS-E1-Y1S1-2026F/EFL-REDESIGN-2026-10-05.md`、`docs/course-rules/BOYA-LS-E1-Y1S1-2026F/BOYA_Y1S1_2026_TBL_AGENT_SPEC_zh-Hans.md`、`docs/classroom-activity-workflow.md`、`docs/workflow/classroom-chatgpt-research-gate.md`、PROJECT_REQUIREMENTS.md相关范围。EFL详案与学生任务包在当前checkout缺失，已用 `git show vinh-uni-main:<路径>` 只读定位第20–23课及W10/W11旧方案；旧方案自标教师审核后试行，不作本次研究或内容批准。本次未修改或恢复该旧文件。

本次尚未取得实际ChatGPT会话URL、完整回复和来源访问核查，故不能编写新活动／学生投影稿并提交审阅。准备提示不等于研究完成。下一步由主agent实际使用ChatGPT，保存原始prompt/response、会话链接、真实保存时间、来源核对，再编写改写对照和学生／教师审阅稿，补coverage_check并运行classroom-research门禁。

## 本课词语与语法检索结果

词语：修、笔试、急事、段、说话、语法、口语、因为、停、坏、抱歉、帮、部分、还是、提前、到、出门、翻译、辆、着急、打车、用功、倒霉、担心。

语法候选：每+量词+名词；要+V；多长时间；这么+形容词；对……来说；一定+形容词；怎么办；因为……所以……；提前+时量；就；还是；了。

## 可直接提交ChatGPT的研究提示词（W10两课共用）

请先进行本次教学方法研究，再提出适用于本班的活动候选。请查阅并给出实际访问的可靠来源链接和支持的具体结论；分清研究证据、教法实践建议和针对本班的设计推断。不要把网页简介、付费未读全文或其他语种实验写成直接验证本课效果。以下教材为项目内OCR原文，可能有识别错误；遇到不清楚的内容标待核，不自行补成教材事实。

班级：荣市大学2026秋季一年级第一学期，BOYA-LS-E1-Y1S1-2026F，约28人、1名教师，每周4节×50分钟=200分钟。教材boya-elementary-i《博雅汉语听说·初级起步篇 I》。班级实际逐人熟练度和当前已教语言记录未在本次确认；不要以HSK或教材出现过推定已掌握。

已采用方法：先短检独立听懂及口头回应，再决定具体目标免练；核心＋支持、E新输入和新交际目标、必要时E＋，动态调整，不能永久按HSK分组。常规两课周P/P/D/T四节，保留个人听说证据、反馈后同内容重说、新情境迁移；约30分钟储备只能替换，不计为额外必做。最新简化决定优先：听教师朗读后介绍为两页，第一页少量具体问题，第二页看笔记介绍，不机械附加核对、追问、回应；其他确有交流目标的任务保留必要问答。不要设计无必要角色卡交换、转身、换站或复杂手续。

本次输出是供后续改写的研究与候选方案。请给出：1.方法比较、出处与适用限制；2.全周输入→学生动作→口头成果→下一活动连接；3.逐课关键目标如何进入学生实际动作，而非仅教师反馈；4.活动材料、可能答案及开放答案边界、完整教师朗读候选稿；5.四节各50分钟的可执行估时与个人证据安排；6.核心支持与E新增学习、同内容改进与迁移的区别；7.建议学生投影需要看什么，教师侧保留什么；8.来源不清、OCR疑点和仍需核实项。先列每种候选的程序负担、思考价值和取舍理由，再选择。若需真实天气、费用或当地政策请改为明确模拟资料，不编造现实数据。请勿生成图片、PPT、HTML或最终课件。

投影规则：简体中文；新OpenSlide学生正文1920×1080默认56px、最低54px；不能用缩字解决内容堆积。整周一个封面、一个路线，后续课次不重复。活动页按实际任务一页／必要的两页，漫画单人讲述、六格完整同屏，不默认额外格号/指令/句式；本次尚无每课一张漫画的独立要求，不套用其他课特例。省去“今天我能说清什么”及其等价自动总结页。学生任务具体说明对象、材料和所说内容，避免通用“轮流发表、追问、修改”尾句。完整朗读稿和答案只在教师侧。出版社音轨未取得或未核听时不得虚构Audio或声称已听；可明确用原创教师朗读。

参考结构：初级第11–12、13–14课与准中级第4–5课的路线／同类活动结构，第9–10课仅封面和总体视觉参考。真实参考页的逐页映射须在后续制作者打开实页后完成，本提示不声称已完成视觉参考核查。

本次范围：2026-fall W10，11/23–11/29，第20—21课。artifact_id=y1-w10-l20-l21。

### 第20课《我想请一天假》
必须覆盖：请假、模拟看病语言、能／不能、如果……的话、跟；提出请求并确认回应和补做事项。
教材词语（数据库OCR抽取、未核准）：量、体温、感冒、后天、医院、补考、课间、大夫、张开、跟、嘴、开、舒服、发烧、能、打针、如果、咳嗽、休息、顺利、最好、考试、药、头疼、听写、病假条
语法候选（句子推断，须回原页核对，不当作已核准语法清单）：想+V；可以吗；哪儿+形容词／哪儿不舒服；好像+小句；如果……的话，再……；还+能；最好+V；跟+人+一起+V；连动句；了

教材分页OCR全文：

[扫描PDF页181；OCR，非人工核准]
我想请一天假
第20课
听力录音
词语
20-1
1.量
liang
动
to measure
量体温
名
2.
体温
tiwen
temperature
体温很高
3.
感冒*
ganmdo
动、名
to have a cold; cold
感冒了｜感冒很严重
4.
后天
houtian
名
the day after tomorrow
后天来
5.
医院*
yiyuan
名
hospital
在医院里
6.
补考
bukdo
动
to make-up examination
下周补考
7.
课间
Kejian
名
class break
课间十分钟
8.
大夫
daitu
名
doctor
看大夫
9.
张开
zhang kai
to open
张开嘴巴
10. 跟
gen
介
to
跟老师请假
11. 嘴
zui
名
mouth
一张嘴
to write （prescript; sick
12.
开＊
kai
动
开药
leave...）
13.
舒服*
shufu
形
comfortable
有点儿不舒服
14.
发烧*
fa shao
to have a fever
发了两天烧
15.
能*
neng
助动
can; be able to
能出去
16.
打针*
da zhen
to give or have an injection
打了两针
17.
如果*
ruguo
连
if
如果不明白就问
18. 咳嗽*
Kesou
动
to cough
咳嗽很厉害

[扫描PDF页182；OCR，非人工核准]
第20课
我想请一天假
19.
休息*
xiUxi
动
to rest
早点儿休息
20.
顺利*
shunli
形
smooth; successful
一切顺利
21.
最好*
zuinao
had better, it would be best
最好早睡
22.
考试*
kao shi
to examine
明天有考试
23.药*
yao
名
medicine
吃药
24.
头疼
touteng
形
headache
头疼三天了
25.
听写*
tingxie
动
to have a dictation
开始听写
26.
病假条
bingjiatido
名
certificate for sick leave
写病假条
听说词语
听录音，把拼音写完整
Listen and complete the following Pinyin
20-2
1.写声调
liang（量）
tiwen（体温）
ganmao（感冒）
houtian（后大）
yiyuan（医院）
bukao（补考）
kejian（课间）
daifu（大夫）
zhang kai（张开）
qing bingjia（请病假）
2.写声母
en（跟）
-ing（病）
_ui（嘴）
ai（开）
-u_u（舒服）
a_ao（发烧）
eng（能）
a en（打针）
ing _ia（请假）
_u_uo（如果）
_e_ou（咳嗽）
3.写韵母和声调
xx（休息）
sh
-（顺利）
z__h_
（最好）
k__sh__（考试）
ch__y__（吃约）
k__b__（看病）
tt
-（头疼）
f
-d_sh_
-（发低烧）
171

[扫描PDF页183；OCR，非人工核准]
博雅汉语听说•初级起步篇I
听录音，把听到前词语写在相应钓图片下面，并大声朗读 Listen to the
20-3
recording. Write down the words that you heard under the corresponding
pictures and read them aloud
（1）
（2）
（3）
（4）
（5）
（6）
（7）
（8）
听录音，在下面的河语中迅速圈出听到商词
Listen to the recording and
20-4
quickly circle the words you heard in the words below
看病
休息
补考
最好
课间
打针
医院
头疼
发烧
前天
病假
请假
感冒
体温
咳嗽
听写
舒服
吃药
顺利
大夫
听录音，填空
Listen to the recording and fill in blanks
20-5
1. 头很_
2.ー|
—考试
3.没_
—烧
4.
- 休息十分钟
5. 开_
一条
6. 不
-来上课
老师请假
8.
-休息一天
五
朗读词语
Read the following words aloud
1. 病了 （bingle）
病人（bingren）
看病（kan bing）
什么病（shenme bing）

[扫描PDF页184；OCR，非人工核准]
第20课
我想请一天假
请一天病假 （qing yi tian bingjid）
开一张病假条（kai yizhang bingjiatido）
2. 发烧（fa shao）
发高烧 （fa gaoshao）
发低烧（fa dishao）
发烧38度5 （fa shao sanshiba du wi ）
3.大前天（daqiantian）
前天（qiantian）
昨天（zuotian）
今天 （jintian）
明天（mingtian）
后天 （houtian）
大后天（dahoutian）
4.请假（qing jia）
请一天假（qing yi tian jid）
请一天病假（qing yi tian bingjia）
请两天事假（qing lidng tian shijia）
5. 开约（kaiydo）
开病假条（kai bingjiatido）
开了感冒葯（kaile ganmdoydo）
6. 补考（bukdo）
补课（buke）
补听写（bu tingxie）
补觉（bur jido）
补休 （bixiu）
补票 （bu pido）
7. 跟朋友一起 （gen pengyou yiqi）
跟我读（gen wo du）
跟老师请假 （gen ldoshi qing jid）
跟我走（gen wo zou）
注意：
1.“请假”是离合词。离合词和其他动词不同，词中的两个字可以拆开出
现，中间插入一些成分，比如“请了假，请了一天假”，并且离合词后面不能
再加宾语，不能说“请假老师”，应该说“跟老师请假”。这样的词还有“逛
街、上网、爬山、搬家、帮忙、走路、睡觉、请客、熬夜、堵车、考试、发
烧、打针”等。
“请假” is a detachable word. Different from other verbs, the two characters in the word
can be detached and insert other components into the middle. For example： “请了假，请了
一天假”.And you can't add an object after the detachable word. You can't say“请假老师”，
the right form is“跟老师请假”.Such words include“逛街、上网、爬山、搬家、帮忙、走
路、睡觉、请客、熬夜、堵车、考试、发烧、打针”and so on.
173

[扫描PDF页185；OCR，非人工核准]
博雅汉语听说•初级起步篇I
2.“跟”可以做动词，也可以做介词。做动词有“follow”的意思，比如
“跟我走”。做介词时，一是表示“和（with）”，比如“跟sb.一起”；二是表
示“向（to）”，比如“跟老师请假、跟老板报告”。
“跟” can be used as a verb or as a preposition. As a verb, it has the meaning of“follow”，
such as “跟我走”.when used as a preposition, the first meaning is“和（with）”， such as“跟
sb.一起”；the second meaning is“向（to）”
’， such as“跟老师请假、跟老板报告”.
五
读问语，连线 Read the words and match the phrases
去机场
看病
去医院
接朋友
去办公室
量一下儿体温
好像发高烧了
堵车很厉害
路上
找老师请假
六
在横线上填写合适动词
Fill in the blanks with appropriate verbs
1.体温
2.-
_嘴
3.大夫了药
4. 大夫
-了病假条
5. 去机场_
6.大夫说得
|一针
7.跟老师_
—一天假
8.今天没考试，老师让我明天
考
听说句子
听录音，填空（可以写拼音） Listen and fill in the blanks （you can write in
20-6
Pinyin）
1.我想请
假。
2. 老师说明天有
考试。
3. 医生开了点儿
药。
174

[扫描PDF页186；OCR，非人工核准]
第20课
我想请一天假
4.他
了体温，有点儿低烧。
5.7月
我有事不能来上课。
6. 我想.
休息时候补考。
7. 祝你明天考试
8.如果有时间的话，你
_跟他一起去医院。
い
听句子，选择正确前回答
Listen to the recording and choose the right answer
20-7
1.（
） A. 感冒很厉害
B. 没吃感冒药
C. 我还不习惯这儿的天气
2.（
） A. 大夫
B. 老师
C. 朋友
3.（
） A. 很舒服
B. 没关系
C. 头疼，咳嗽
4.（
） A. 请病假
B. 请一天假
C. 跟老师请假
5.（
） A. 头疼
B. 发烧了
C. 最好休息
听录音中的问题，选择合适的回答，把相关问题的序号填在括号里 Listen
20-8
to the questions, choose the proper answers and fill in the serial numbers of
corresponding questions
（
）不用，吃点儿绮就行了。Buyong，chididnr ydo jiu xing le.
）医生说慢点儿走没问题。Yisheng shuo mandianr zou mei wenti.
（
）有点儿头疼。Youdianr touteng.
）晚上7点半开始。Wanshang qi didn ban kaishi.
）他请病假了。Ta qing bingjid le.
）我刚量了体温，不烧。Wo gang lidingle tiwen, bu shdo.
）你可以补考。Ni keyi bukao.
）我想请三天假。Wo xidng qing san tian jia.
四
跟着录音重复句子 Listen to the recording and repeat the sentences
20-9
175

[扫描PDF页187；OCR，非人工核准]
博雅汉语听说•初级起步篇I
五
两个人一组，互相问答 Ask and answer each other in pairs
1. A：你最近感冒了吗？Ni zuijin ganmdo le ma？
B：
2. A：感冒的话，你跟老师请病假吗？Ganmdo dehud,ni gen ldoshi aing bingia
ma？
B：
3. A：每次感冒你都吃葯吗？Mei ciganmdo ni dou chi ydo ma？
B：
4.A：你来中国的时候，有人去机场接你吗？Ni lai Zhonggud de shihou,you
ren qu jichang jie ni ma？
B：
5.A：你们课间休息多长时间？Nimen kejian xiuxiduo chang shijian？
B：
6.A：如果你有事儿不能考试的话，可以补考吗？Ruguo ni you shir bi neng kdo
shi denud, keyi bukdo ma？
B：
7.A：人的体温一般是多少度？Ren de tiwen yiban shi duoshao du？
B：
8. A：后天你打算干什么？Houtian ni ddisuan gan shenme？
B：
听录音中的三个短语，然后按照正确的顺序组成一句话，并读出来 Listen
20-10
to the three phrases in the recording, then compose a sentence in the correct
order and read it aloud
2.
76

[扫描PDF页188；OCR，非人工核准]
第20课
我想请一天假
4.
听说一段话
听求音，选择正确答案
Listen to the recording and choose the right answer
［第一段录音］请假
20-11
1. 大卫为什么请假？Dawei wei shenme qing jia？（）
A. 准备考试 zhunbei kdo shi
B. 身体不舒服 shenti bu shufu
C. 去机场接爸妈 qu jichang jie bd ma
2. 大卫想什么时候补考听写？Dawei xidng shenme shihou bukdo tingxie？
A. 明天上课前 mingtian shang ke qian
B. 后天课间休息时 houtian kejian xiuxi shi
C. 明天课间休息时 mingtian kejian xiuxi shi
3.大卫请了多长时间的假？Dawei qingle duo chang shfjian de jia？（）
A. 半天 ban tian
B. 一天 yi tian
C. 两节课 liang jie ke
［第二段录音］ 我感冒了
20-12
1. 女的什么时候开始觉得不舒服哟？Nu de shenme shihou kaishi juede bu shufu
de？（
）
A. 昨天早上 zuotian zdoshang
B. 今天早上 jintian zdoshang
C. 昨天晚上 zuotian wanshang

[扫描PDF页189；OCR，非人工核准]
博雅汉语听说•初级起步篇I
2. 女的发烧了吗？Ni de fa shao le ma？（
A. 没发烧 mei fa shao
B. 低烧 dishao
C. 高烧 gaoshao
3.大夫怎么说？Daifu zenme shuo？（
A. 先打针 xian dd zhen
B. 先吃药 xian chi yao
C. 吃药、打针 chi yao、da zhen
4. 大夫给女的开了几天病假？Daifu gei Nu de kai le ji tian bingjia？（
）
A. 一天 yitian
B. 两天 liang tian
C. 三天 san tian
［第三段录音］我感冒很厉害
20-13
1. 安娜想告诉玛丽什么？Annd xiding gdosu Mali shenme？（
）
A. 帮自己请假 bang ziji qing jia
B. 明天去上课 mingtian qu shang ke
C. 不能去看电影了 bu neng qu kan dianying le
2. 安娜现在觉得怎么样？Annd xidnzdijuede zenmeyang？（
）
A. 很困 hen kin
B. 咳嗽很厉害 kesou hen lihai
C. 有一点儿不舒服 you yididnr bi shufu
3.安娜现在想干什么？Annd xidnzdi xidng gan shenme？（
A. 睡觉 shui jido
B. 去医院看大夫 qu yiyuan kan daifu
C. 去学校跟老师请假 qu xuexido gen ldoshi qing jid
两三个人一组，互相询问下面的问题，然后每组选一个人报告 In a group
of two or three, ask each other the following questions, and then each group
selects one person to report
1. 你感冒时候觉得哪儿不舒服？
2. 感冒了你一般怎么办？
178

[扫描PDF页190；OCR，非人工核准]
第20课
我想请一天假
E
角色扮演 Role play
四个人一组，进行下面的对话练习：
Work in four persons, make conversations practice：
1.A病了，去医院看医生B。
2. C帮A跟老师D请假。
四 两三个人一组，看图编故事，然后在全班说故事，看看各组说前有什么不同
In a group of two or three, read the pictures and compose stories. Then each
group tells the story in front of the class and see what are the differences
重点向子
1. 明天我想请一天假，可以吗？Mingtian wo xiang qing yi tian jia, Keyi ma？
2. 你哪儿不舒服？Ni ndr bu shufu？
3.我好像感冒了。Wo hdoxiding ganmdo le.
4. 明天如果还发烧的话，再来打一针。Mingtian ruguo hai fa shao dehua, zai
lai dd yi zhen.
5. 我还能去上课吗？Wi hdi neng qu shang ke ma？
6. 你最好在家休息休息。Ni zuihdo zai jia xiuxi xiuixi.
7. 我不能跟你一起去看电影了。Wo bi neng gen ni yiqi qu kan dianying le.
8.我跟老师请了假，去医院看了大夫。Wo gen Idoshi qingle jid, qu yiyuan
kanle daifu.
179

### 第21课《每个人要说多长时间》
必须覆盖：多长时间、考试组成、因为……所以……、对……来说、提前、故障和耽误；区分时间点与持续时长。
教材词语（数据库OCR抽取、未核准）：修、笔试、急事、段、说话、语法、口语、因为、停、坏、抱歉、帮、部分、还是、提前、到、出门、翻译、辆、着急、打车、用功、倒霉、担心
语法候选（句子推断，须回原页核对，不当作已核准语法清单）：每+量词+名词；要+V；多长时间；这么+形容词；对……来说；一定+形容词；怎么办；因为……所以……；提前+时量；就；还是；了

教材分页OCR全文：

[扫描PDF页191；OCR，非人工核准]
每个人要说多长时间
第21课
听力录音
词语
21-1
1.修
xiu
to repair
修车
2.
笔试
bishi
written examination
考笔试
3.
急事
jishi
名
emergency
有急事
4.
段
duan
量
section; paragraph
说一段话
5.
说话
shuo hud
to speak; to talk
说了什么话
6.
语法*
yufa
名
grammar
汉语语法
口语*
Kouyu
名
spoken language
汉语口语
8.
因为
连
because
因为太困，所以我
yinwei
早睡了
9.停
ting
动
to stop
停车
10.：
坏*
hudi
形
be broken or ruined
车坏了
11. 抱歉
baoqian
形
sorry
很抱歉
12.
帮*
bang
动
to help
帮你叫一辆车
13.
部分*
buten
名
part; section
几个部分
14.
还是
naishi
到
still; nevertheless; all
the same
还是觉得有点儿难
15.
这么*
代
this （as in “to this
zheme
degree”）； so
这么说｜这么好
16.
提前
tiqian
到
in advance
提前给我打电话
17. 出门
chu men
to gq0 out
今天别出门了
18.
翻译*
fanyi
动
to translate
翻译成中文
180

[扫描PDF页192；OCR，非人工核准]
第21课
每个人要说多长时间
19.
辆*
liang
量
measure word （ for
vehicles）
一辆车
20.
着急*
zhaoji
形
anxious
很着急
21.
打车*
dd che
to hire or take a taxi
打一辆车
22.
用功*
yonggong
形
dilgent, hard-working
in one's studies
这么用功
23.
倒霉*
ddomei
形
unlucky
真倒霉
24.
担心*
dan xin
to Worry
别担心 很担心
25.
对…•••来说*
dui：
• Iai shuo
for （Sb.）
对我来说很难
听说词语
听录音，把拼音写完整
Listen and complete the following Pinyin
21-2
1.写声调
xiu（修）
bishi（笔试）
jishi（急事）
duan（段）
shuo hua（说话）
yufa（语法）
kouyu（口语）
yinwei（因为）
chuzuche（出租车 ）
2. 写声母
_an难）
_u（修）
_ing（停）
_uai（坏）
do_ian（抱歉）
ang（帮）
_u_en（部分）
a_i（还是）
e_e（这么）
_ian（提前）
i_en（出门）
3.写韵母和声调
f_y-
-（翻译）
_（辆）
zh__i__（着急）
s_y_（所以）
d
ch
-（打车）
Y_
_g.
（用功）
d_m__（倒霉）
d
（担心）
。___sh__（半路上）
181

[扫描PDF页193；OCR，非人工核准]
博雅汉语听说•初级起步篇I
听录音，把听到的词语写在相应前图片下面，并大声朗读
： Listen to
21-3
the recording. Write down the words that you heard under the corresponding
pictures and read them aloud
（1）
（2）
（3）
（4）
（5）.
（6）
听录音，在下面的词语中迅速圈出听到词 Listen to the recording and
21-4
quickly circle the words you heard in the words below
因为
语法
迟到
部分
堵车
急事
着急
倒霉
用功
提前
出门
还是
翻译
修
坏
帮
难
口试
笔试
抱歉
担心
说话
听录音，填空
Listen to the recording and fill in the blanks
21-5
1.
一辆出租车
2.
一 路上堵车
3. 车|
-丁
4.说一诂
5. 有_
一事
6.
-出门
7.对我 _— 不难
8.
｜用功
182

[扫描PDF页194；OCR，非人工核准]
第21课
每个人要说多长时间
五
朗读词语
Read the following words aloud
1. 日语（kouyu）
口语考试（kouyi kdo shi）
口试（koushi）
笔试 （bishi）
2. 翻译（fanyi）
口语翻译（kouyu fanyi）
口译（kouyi）
笔译（biyi）
3. 看急 （zhaoji）
很着急 （hen zhaoji）
别着急（bie zhaoji）
着急事儿（zhaoji de shir）
急事儿 （jishir）
4. 一段路 （yi duan li）
一段时间（yi duan shrjian）
说一段话（shuo yi duan hua）
第一段课文（di-yi duan kewen）
5. 堵车（du che）
堵车很厉害（di che hen lihai）
路上堵车了（lushang di che le）
路上太堵了 （lishang tai du le）
堵在半路上 （du zai banli shang）
堵了半个小时（di le ban ge xidoshi）
6. 这么好 （zheme hdo）
这么难（zheme nan）
这么着急（zheme zhaoji）
这么厉害（zheme linai）
这么用功（zheme yonggong）
六 读词语，把词语与它的意思连接起来 Read the words and match expressions
that have the same meaning
提前
来晚了
迟到
早一点儿
倒霉
叫一辆出租车
抱歉
从家里出去
笔试
运气 （yunqi, luck）不好
出门
对不起
打车
用笔写的考试
183

[扫描PDF页195；OCR，非人工核准]
博雅汉语听说•初级起步篇I
七
在横线上填写合适动词
Fill in the blanks with appropriate veros
1. 车坏了，得_
2.
一辆出租车
3.他很早就_
」
4. 你怎么
车不走了
5. 我_
-急事
6. 可以
我一个忙吗
一段话
8.这件事你说怎么
呢
听说句子
听录音，填空（可以写拼音）
Listen and fill in the blanks （you can Write in
21-6
Pinyin）
1. 他昨天_
—了二十分钟。
2.你别_
-，再等一会儿。
3. 我用手机叫一辆_
吧。
4.这次考试的第一」
-比较容易。
5.我说了三次，他_
一不太明白。
6.请您快一点儿，我有_
1。
7.他们_
半个小时就出门了。
8.
堵车，所以来晚了。
听句子，选择正确的回答
Listen to the recording and Choose the right answer
21-7
1.（
） A. 路上堵车了
B. 我刚到一会儿
C.我常常骑自行车
2.（
） A. 去学校
B. 车坏了
C. 停了五分钟
3.（
）A. 两点半
B. 这么长时间
C. 半个小时
4.（
） A. 当然了
B. 上个学期
C. 学了一年
5.（
） A. 不学语法
B. 还行
C. 学了很长时间
184

[扫描PDF页196；OCR，非人工核准]
第21课
每个人要说多长时间
听录音中的问题，选择合适的回答，把相关问题韵序号填在括号里
21-8
Listen to the questions, choose the proper answers and fill in the serial numbers
of corresponding questions
）坏了。
（
） 我担心路上堵车。
（
） 没有，挺顺利。
）谢谢。我还得继续学习。
（
） 没事儿，我也刚到。
（
）挺不错的。
（
） 每个人说一段话。
（
） 不难，挺容易的。
四
跟着录音重复句子 Listen to the recording and repeat the sentences
21-9
五
两个人一组，互相问答 Ask and answer each other in pairs
1. A：你学了多长时间汉语了？
B：
2.A：对你来说，学习汉语什么最难？
B：
3.A：你是一个很用功的学生吗？
B：
4.A：你觉得自己的汉语语法怎么样？
B：
5.A：最近你有没有什么倒霉的事儿？
B：
6.A：要是有考试，你一般提前多长时间准备？
B：
185

[扫描PDF页197；OCR，非人工核准]
博雅汉语听说•初级起步篇I
7. A：上次感冒你休息了多长时间？
B：
8.A：下个学期你还在这儿学习吗？
B：
六
听录音中的三个短语，然后按照正确前顺京组成一句话，并读出来 Listen
21-10
to the three phrases in the recording, then compose a sentence in the correct
order and read it aloud
1.
2.
3.
4.
听说一段话
一
｜听录音，选择正确答案
Listen to the recording and choose the right answer
［第一段录音］明天考什么
21-11
1． 明天的考试第一部分考什么？（
A. 说一段话
B. 语法
C. 翻译
2. 每个人口试考多长时间？（
）
A. 四到五分钟
B. 十分钟
C. 半个小时
3.笔试考多长时间？
A. 半个小时
B. 一个小时
C. 一个半小时
186

[扫描PDF页198；OCR，非人工核准]
第21课
每个人要说多长时间
［第二段录音］修车
21-12
1. 师傅为什么停车了？（
A. 车坏了
B. 堵车了
C. 有急事
2. 女的打算怎么办？（
A. 等一会儿
B. 让师傅再叫一辆车
C. 自己再叫一辆车
［第三段录音］真倒霉
21-13
1. 他们为什么迟到了？（
）
A. 路上堵车
B. 出门晚了
C. 车坏了
2. 他们迟到了多长时间？（
）
A.一个小时
B. 十几分钟
C. 半个小时
二两三个人一组，互相询问下面钓问题，然后每组选一个人报告 In a group
of two or three, ask each other the following questions, and then each group
selects one person to report
1. 你们的汉语课一般怎么考试？考什么？难不难？
2. 你会游泳／做菜/说外语……吗？你学了多长时间？
三
角色扮演 Role play
A和B约 （yue, make an appointment）好了见面，可是A迟到了。
A and B made an appointment to meet each other, but A was late.
1.A说对不起。
2. A迟到了多长时间？为什么迟到？
187

[扫描PDF页199；OCR，非人工核准]
博雅汉语听说•初级起步篇I
两三个人一组，看图编故事，然后在全班说故事，看看各组说的有什么
不同 In a group of two or three, read the pictures and compose stories. Then
each group tells the story in front of the class and see what are the differences
重点句子
1. 每个人说一段话。Mei ge ren shuo yi duan hud.
2. 口试每个人要说多长时间？Koushi mei ge ren ydo shuo duo chaing shfjian？
3.你这么用功，对你来说一定不难。Ni zheme yonggong， dui ni lai shuo
yiding bi nan.
4.师傅，怎么停车了？Shifu, zenme ting che le？
5.那怎么办呢？Na zenme ban ne？
6.我们担心路上堵车，所以提前一个小时就出门了。Wimen dan xin lushang
du che, suoyi tiqian yi ge xidoshi jiu chu men le.
7.还是迟到了十几分钟。Haishichiddo le shiji fenzhong.
8. 因为半路上车坏了，所以我们迟到了。Yinwei banli shang che huai le，
suoyi women chiddo le.
188
