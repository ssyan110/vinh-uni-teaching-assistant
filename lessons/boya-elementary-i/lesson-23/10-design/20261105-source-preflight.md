# 第23课来源前检（2026-11-05）

状态：来源检索与研究提示已备。未实际提交ChatGPT，未取得本次完整研究回复；本文件不是活动审阅稿或内容批准。

- offering_id：2026-fall
- class_scope：BOYA-LS-E1-Y1S1-2026F
- lesson_key：boya-elementary-i:lesson-23
- 课名：《假期有什么打算》
- 计划周次：W11（11/30–12/06），与第22课共用200分钟。依据 `dashboard/semester-schedules.js` 和 `docs/course-rules/BOYA-LS-E1-Y1S1-2026F/BOYA_Y1S1_2026_TBL_AGENT_SPEC_zh-Hans.md`。计划不代表已授课。
- 教材范围：印刷P198–208；扫描PDF 209–219。页码由课程规范与数据库课次页映射交叉定位，不采用词语表的旧source_printed_page。
- 结构化主来源：`textbooks/boya-elementary-i/source/derived/teaching-materials-database.sqlite`，SHA-256 `dc517385b13738714b7aa21bf2ab6bee62b326c2544173d397ed2e9bb8c0d054`；只读查询。
- 分页OCR：11页，路径 `.tmp/ocr-elementary-i/page-209.txt` 至 `.tmp/ocr-elementary-i/page-219.txt`。下方提示保留数据库原文；本次未视觉复核扫描图，OCR错字和标点不构成核准教材。 本课11个OCR本地文件均存在，逐个SHA-256与数据库source_sha256一致。未打开原扫描图，不能据此断言PDF与OCR无差异。
- 目标：假期计划、旅行和停留、兴趣、还没决定／可能／考虑、还是／或者；区分已决定与未定事项。

## 检索结果与限制

`lesson_source_status` 当前显示 canonical_source_path=null、canonical_source_status=not_materialized_in_repo、canonical_approved=null、audio_manifest_path=null、project_audio_file_count=0。
数据库词语28项、语法候选8项。语法候选状态为sentence_inferred_ocr_needs_manual，不能将候选数量当完整覆盖核准。第20课重点句参考表缺失，须直接回PDF190/OCR核对。

本课 `10-design` 检索仅有线上预习PPTX；没有课堂学生／教师逐页审阅稿、classroom批准记录或research-record。线上PPTX不能授权实体课内容。

课程决策读取：`docs/course-rules/BOYA-LS-E1-Y1S1-2026F/EFL-REDESIGN-2026-10-05.md`、`docs/course-rules/BOYA-LS-E1-Y1S1-2026F/BOYA_Y1S1_2026_TBL_AGENT_SPEC_zh-Hans.md`、`docs/classroom-activity-workflow.md`、`docs/workflow/classroom-chatgpt-research-gate.md`、PROJECT_REQUIREMENTS.md相关范围。EFL详案与学生任务包在当前checkout缺失，已用 `git show vinh-uni-main:<路径>` 只读定位第20–23课及W10/W11旧方案；旧方案自标教师审核后试行，不作本次研究或内容批准。本次未修改或恢复该旧文件。

本次尚未取得实际ChatGPT会话URL、完整回复和来源访问核查，故不能编写新活动／学生投影稿并提交审阅。准备提示不等于研究完成。下一步由主agent实际使用ChatGPT，保存原始prompt/response、会话链接、真实保存时间、来源核对，再编写改写对照和学生／教师审阅稿，补coverage_check并运行classroom-research门禁。

## 本课词语与语法检索结果

词语：假期、一直、旅行、暑假、好好儿、票、趟、待、班、节、历史、风景、听说、想家、报名、大概、应该、决定、可能、考虑、参加、或者、老家、感兴趣、西安、云南、华山、国庆节。

语法候选：快要+V+了；得+V（必须）；对+对象+感兴趣；打算+V；时量+待；形容词+极了；还没+V；可能……也可能……。

## 可直接提交ChatGPT的研究提示词（W11两课共用）

请先进行本次教学方法研究，再提出适用于本班的活动候选。请查阅并给出实际访问的可靠来源链接和支持的具体结论；分清研究证据、教法实践建议和针对本班的设计推断。不要把网页简介、付费未读全文或其他语种实验写成直接验证本课效果。以下教材为项目内OCR原文，可能有识别错误；遇到不清楚的内容标待核，不自行补成教材事实。

班级：荣市大学2026秋季一年级第一学期，BOYA-LS-E1-Y1S1-2026F，约28人、1名教师，每周4节×50分钟=200分钟。教材boya-elementary-i《博雅汉语听说·初级起步篇 I》。班级实际逐人熟练度和当前已教语言记录未在本次确认；不要以HSK或教材出现过推定已掌握。

已采用方法：先短检独立听懂及口头回应，再决定具体目标免练；核心＋支持、E新输入和新交际目标、必要时E＋，动态调整，不能永久按HSK分组。常规两课周P/P/D/T四节，保留个人听说证据、反馈后同内容重说、新情境迁移；约30分钟储备只能替换，不计为额外必做。最新简化决定优先：听教师朗读后介绍为两页，第一页少量具体问题，第二页看笔记介绍，不机械附加核对、追问、回应；其他确有交流目标的任务保留必要问答。不要设计无必要角色卡交换、转身、换站或复杂手续。

本次输出是供后续改写的研究与候选方案。请给出：1.方法比较、出处与适用限制；2.全周输入→学生动作→口头成果→下一活动连接；3.逐课关键目标如何进入学生实际动作，而非仅教师反馈；4.活动材料、可能答案及开放答案边界、完整教师朗读候选稿；5.四节各50分钟的可执行估时与个人证据安排；6.核心支持与E新增学习、同内容改进与迁移的区别；7.建议学生投影需要看什么，教师侧保留什么；8.来源不清、OCR疑点和仍需核实项。先列每种候选的程序负担、思考价值和取舍理由，再选择。若需真实天气、费用或当地政策请改为明确模拟资料，不编造现实数据。请勿生成图片、PPT、HTML或最终课件。

投影规则：简体中文；新OpenSlide学生正文1920×1080默认56px、最低54px；不能用缩字解决内容堆积。整周一个封面、一个路线，后续课次不重复。活动页按实际任务一页／必要的两页，漫画单人讲述、六格完整同屏，不默认额外格号/指令/句式；本次尚无每课一张漫画的独立要求，不套用其他课特例。省去“今天我能说清什么”及其等价自动总结页。学生任务具体说明对象、材料和所说内容，避免通用“轮流发表、追问、修改”尾句。完整朗读稿和答案只在教师侧。出版社音轨未取得或未核听时不得虚构Audio或声称已听；可明确用原创教师朗读。

参考结构：初级第11–12、13–14课与准中级第4–5课的路线／同类活动结构，第9–10课仅封面和总体视觉参考。真实参考页的逐页映射须在后续制作者打开实页后完成，本提示不声称已完成视觉参考核查。

本次范围：2026-fall W11，11/30–12/06，第22—23课。artifact_id=y1-w11-l22-l23。

### 第22课《明天你下了课去哪儿》
必须覆盖：课后活动、将来事件先后、建议和提醒、快……了；协调共同活动。
教材词语（数据库OCR抽取、未核准）：约、篮球、选、安排、开学、忘、游戏、开玩笑、别、意见、聚会、快……了、活动、下载、建议、展览、门口、生气、刚、特别、这样、有意思、放心、聊天儿、……死了、对了
语法候选（句子推断，须回原页核对，不当作已核准语法清单）：V了+O（下了课）；别+V；什么+名词反问；快+V+了／V死了；V了……就……；哪儿有……反问；这么+形容词；……以前；吧／呀句末语气

教材分页OCR全文：

[扫描PDF页200；OCR，非人工核准]
明天你下了课去哪儿
第22课
听力录音
词语
22-1
1.
约
yue
动
to ask or invite in advance
约朋友去玩儿
2.
篮球
Ianqiu
名
basketball
打篮球
3.
选
xudn
动
to select; to choose
选课选书
4.安排*
anpai
动
to plan
怎么安排｜这样安排
5.
开学
Kai xue
term begins
开学了｜几月几号开学
忘*
wang
动
to forget
忘了｜别忘了
游戏
youxi
名
game
玩儿游戏
8.
开玩笑
kai wanxido
to crack a joke, to make
fun of
开了一个玩笑
别*
bie
do not
别去｜别说话
10.
意见*
yjjian
名
suggestion;opinion
有什么意见｜我的意见
11. 聚会＊
juhui
名
to have a get-together
or party
一次聚会
12.•
快……了
kudi⋯・・・・le
be about to do
快上课了｜快开学了
13. 活动
huodong
名
activity
有什么活动
14. 下载
xiazai
动
to download
从网上下载
15. 建议
jianyi
动、名
to suggest; to advise；
suggestion
我建议别去了 有什么建议
16.
展览*
zhanlan
名
exhibition
看展览｜一个展览
17.门口*
menkou
名
entrance, gate
学校门口｜教室门口
18.
生气*
sheng qi
to be angry
生气了｜生谁气
189

[扫描PDF页201；OCR，非人工核准]
博雅汉语听说•初级起步篇I
19.刚*
gang
Just
刚来｜刚开学
20.
特别*
tepie
到
especially; particularly
特别好特别有意思
21.
这样*
zheyang
代
like this; this way
这样做｜这样行吗
22.
有意思*
you yisi
interesting
很有意思｜没有意思
23.
放心*
fang xin
to be at ease
放心吧 放心了
24.
聊天儿*
lido tianr
to chat
和朋友聊天儿
25.
…死了
….sile
“adj. +死了” indicates
饿死了｜热死了
a high degree
26.
对了*
duile
oh yeah; by the way
对了，我们下午有课
听说词语
听录音，把拼音写完整
Listen and complete the following Pinyin
22-2
1. 写声调
yue（约）
si（死）
lanqiu（篮球）
xuan（选）
anpai（安排）
kai xue（开学）
wang（芯）
youxi（游戏）
kai wanxiao（开玩笑）
hao jiu bu jian（好久不见）
2.写声母
ie（别）
-ian（意见）
i_ui（聚会）
udi（快）
uO_ ong（活动）
_iddi（下载）
ian__i（建议）
dn_an（展览）
_en_ou（门口）
eng_i（生气）
3.写韵母和声调
d（打）
9.
（刚）
-（特別）
zh__y_（这样）
Z
-（下载）
y__y__S
-（有意思）
sh__w_（上网）
x（放心）
↓t_（聊天儿）
190

[扫描PDF页202；OCR，非人工核准]
第22课
明天你下了课去哪儿
听录音，把听到的词语写在相应前图片下面，并大声朗读
： Listen to the
22-3
recording. Write down the words that you heard under the corresponding
pictures and read them aloud
（2）
（3）
（4）
（5）
（6）
听录音，在下面钓词语中迅速圈出听到的词
Listen to the recording and
22-4
quickly circle the words you heard in the words below
展览
放心
开玩笑
有意思
上网
活动
聚会
意见
下载
门口
开学
建议
安排
聊天儿
约朋友
特别
游戏
四
听录音，填空
Listen to the recording and fill in the blanks
22-5
1.
_篮球
2.
一开学了
3.饿_
-丁
4.
—个玩笑
5.
|到学校
6.
—了一个朋友
7. 上网_
-课
8. 别』
9.
安排
五
朗读词语
Read the following words aloud
1. 打球（da qiu）
打篮球（da lanqiu）
打网球（dd wangqiu）
打手球（da shouqiu）
踢足球（ti zuqil）
191

[扫描PDF页203；OCR，非人工核准]
博雅汉语听说•初级起步篇I
2. 开玩笑（kai wanxido）
开个玩笑（kai ge wanxido）
别开玩笑（bie Kai wanxido）
喜欢开玩笑（xihuan kai wanxido）
开他的玩笑（kai ta de wanxido）
3. 快到了 （kudi ddo le）
快下雨了（kudi xid yu le）
快上课了（kudi shang ke le）
快考试了（kudi kdo shile）
电影快开始了 （dianying kudi kaishi le）
4.俄死了（esile）
热死了（resile）
难死了（nansile）
累死了 （leisi le）
困死了（kunsi le）
急死了 （jisile）
担心死了（dan xin sile）
5. 意见 （yijian）
有意见 （you yijian）
没意见（mei yijian）
有什么意见（you shenme yijian）
6. 和朋友聊天儿 （he pengyou lido tianr）
聊聊天儿 （lidoliao tianr）
聊一会儿天儿（lido yihuir tianr）
聊聊最近的生活（lidoliao zuijin de shenghuo）
六
灰同语，连线 Match the following phrases
打
生活习惯
葡萄酒
篮球
展览
朋友见面
聚会的活动
卡拉OK
安排
汉语语法课
192

[扫描PDF页204；OCR，非人工核准]
第22课
明天你下了课去哪儿
七
说出下列词语的反义词
Write down the antonyms of the following words
1. 因为
2.放心
3. 迟到
4. 生气
5. 晚
6. 口试
7. 出门
8. 有意思-
听说旬子
听录音，填空（可以写拼音）
Listen and fill in the blanks （you can write in
22-6
Pinyin）
1. 我们明天
-去看展览吧。
2. 明天的聚会是_
安排。
3. 六点半在宿舍_
见面吧。
4.他_
到北京就来看你了。
5. 我是跟你开玩笑的，你
—。
6.你_
吧，他没有意见。
7.下午马克
我去打篮球呢。
8.天气这么热，打什么
呀？
听句子，选择正确尚回答
Listen to the recording and choose the right answer
22-7
1.（
） A. 昨天妆去
B. 常常打球
C. 特别有意思
2.（
） A. 不认识同学
B. 早上八点出门
C. 我还约了丽丽
3.（
） A. 展兌不错
B. 没意见
C. 十点下课
4.（
） A. 晚饭吃饺子
B. 七点吃晚饭
C. 上网和朋友聊聊天儿
5.（
） A. 快开始了
B. 我喜欢玩儿游戏
C.我有事儿，就不去了
193

[扫描PDF页205；OCR，非人工核准]
博雅汉语听说•初级起步篇I
三
听录音中前问题，选择合适的回答，把相关问题前序号填在括号里 Listen
22-8
to the questions, choose the proper answers and fill in the serial numbers of
corresponding questions
（
） 我约了朋友去打篮球。
（）早上上课这么早，哪儿有时间吃饭呀？
（
） 这样安排挺好，我没意见。
（
） 真抱歉，我忘了。
） 好久不见，我挺好的，你呢？
（
） 没什么特别安排。
（）约了下午两点见。
（
） 不会，放心吧。
四
跟着求音重复句于 Listen to the recording and repeat the sentences
22-9
五
两个人一组，互相问答 Ask and answer each other in pairs
1. A：你会打篮球吗？
B：
2. A：你的朋友里，谁最喜欢开玩笑？
B：
3.A：你喜欢玩儿电脑游戏吗？
B：
4. A：你们学校下个学期几月几号开学？
B：
5.A：你会忘了和朋友约的时间吗？
B：
6. A：这个学期你选了什么课？
B：
194

[扫描PDF页206；OCR，非人工核准]
第22课
明天你下了课去哪儿
7. A：他一般什么时候出门？
B：
8.A：你和朋友们聚会的时候一般有什么活动？
B：
听录音中前三个短语，然后按照正确的顺疗组成一句话，并读出来 Listen
22-10
to the three phrases in the recording, then compose a sentence in the correct
order and read it aloud
2
3.
5.
6
听说一段话
一 听录音，选择正确答案
Listen to the recording and choose the right answer
［第一段录音］你们开学了吗
22-11
1. 安娜开学多长时间了？（）
A. 一个星期
B. 两天
C.三天
2.安娜是什么时候开始上课？（
A. 上个星期
B. 到学校第二天
C. 到学校第三天
3.他们明天中午一起去干什么？（
A. 去上课
B. 去吃午饭
C. 去学校门口上网
195

[扫描PDF页207；OCR，非人工核准]
博雅汉语听说•初级起步篇I
［第二段录音］看展览
22-12
1.大卫下了课要先去干什么？（
A. 看展览
B. 吃饭
C. 打篮球
2. 大卫今天吃早饭了吗？（
）
A. 吃了
B. 没吃
C. 不知道
3.大卫发微信给马克问什么？（
A.去不去打篮球
B. 会不会生气
C. 去不去看展览
［第三段录音］聚会
22-13
1. 聚会最后的活动是什么？（
A. 玩儿游戏
B. 看电影
C. 唱卡拉OK
2. 女的有什么建议？（
）
A. 吃饭以前唱歌
B. 吃了饭唱歌
C.上网听歌
3.大卫打算去哪儿找歌？（
）
A. 从网上下载
B. 去买CD
C. 找女生要
三 两三个人一组，互相询问下面的问题，然后每组选一个人报告 In a group
of two or three, ask each other the following questions, and then each group
selects one person to report
1. 开学钓第一天你干了什么？觉得怎么样？
2．上个星期你忙不忙？周末是怎么过的？
三
角色扮演
Role play
三个同学一组，一起商量周末聚会的事情，商量的具体内容如下：
In a group of three, please discuss the weekend party together. The details that
you have to discuss about are as follows：
1. 为什么聚会？
2.聚会时时间、地点、参加 （canjia, to attend）的人以及活动安排。
3.打电话给一个朋友，请朋友参加聚会。
196

[扫描PDF页208；OCR，非人工核准]
第22课
明天你下了课去哪儿
两三个人一组，看图编故事，然后在全班说故事，看看各组说的有什么
不同 In a group of two or three, read the pictures and compose stories. Then
each group tells the story in front of the class and see what are the differences
9月
开学
HAPPY BIRTHDAY
重点句子
1. 我们开学一个星期了。Wimen kai xue yi ge xingqi le.
2. 明天下了课你去哪儿？Mingtian xidle ke ni qu nar？
3. 你别忘了。ni bie wang le.
4. 你开什么玩笑？Ni kai shenme wanxido？
5.我快饿死了。W8 kudi esile.
6. 早上起了床就来上课了，哪儿有时间吃早饭？Zdoshang qile chuang jiu lai
shang ke le, nar you shijian chi zdofan？
7.天气这么热，打什么篮球呀？Tianqi zheme re, dd shenme lanqili ya？
8. 我有个建议，吃饭以前唱卡拉OK吧。Wo you ge jianyi,chi fan yiqian
chang kala OK ba.
191

### 第23课《假期有什么打算》
必须覆盖：假期计划、旅行和停留、兴趣、还没决定／可能／考虑、还是／或者；区分已决定与未定事项。
教材词语（数据库OCR抽取、未核准）：假期、一直、旅行、暑假、好好儿、票、趟、待、班、节、历史、风景、听说、想家、报名、大概、应该、决定、可能、考虑、参加、或者、老家、感兴趣、西安、云南、华山、国庆节
语法候选（句子推断，须回原页核对，不当作已核准语法清单）：快要+V+了；得+V（必须）；对+对象+感兴趣；打算+V；时量+待；形容词+极了；还没+V；可能……也可能……

教材分页OCR全文：

[扫描PDF页209；OCR，非人工核准]
假期有什么打算
第23课
听力录音
词语
1.
假期*
jiaqi
名
holiday; vacation period
假期很长
2.
一直*
yizhi
到
always; all along
一直往前走
3.
旅行*
luxing
动
to travel
去西安旅行
4.
暑假
shujia
名
summer vacation
放暑假
副
to one's heart content；
5.
好好儿*
haondor
all out
好好儿字习
6.
票*
pido
名
ticket
车票｜机票
extremely （used after
…极了*
adjective indicating to a
漂亮极了｜好极了
high degree）
8.
趟＊
tang
量
measure word （for trips）
去一趟上海
9.待*
dai
动
to stay
待在家里
10. 班*
ban
名
Class
汉语班；几班
11.节*
jie
量
measure word （for class）
一节课
12.
历史*
lishi
名
history
中国历史
13.风景*
fengjing
名
scenery
看风景
14. 放
动
to go on break; to start
fang
放假｜放了两天假
the vacation period
15. 听说*
tingshuo
动
to hear of
听说他要回国了
16. 想家
xiang jia
to be homesick
很想家｜想家了
17. 报名*
bdo ming
to enroll; to sign up
什么时候开始报名
198

[扫描PDF页210；OCR，非人工核准]
第23课
假期有什么打算
18.
大概*
dagai
approximately; roughly
大概一个星期
19.
应该*
yinggai
助动
Should; ought to
应该学习｜应该去
20.
决定*
jueding
动、名
to decide; decision
还没决定｜这个决定
21.
可能*
keneng
助动
maybe
可能去｜可能会下雨
22. 考虑*
kdolii
动
to consider
考虑一下儿｜考虑考虑
23.
参加*
canjia
动
to join; to attend; take
part in
报名参加这个活动
24.
或者
nuozhe
连
Or
今天或者明天都可以
25. 老家
laojia
名
hometown
回一趟老家
26.
感兴趣*
gan xingqu
to be interested in
对中文歌很感兴趣
专有名词
1
西安
Xian
Xi'an （capital of Shaanxi Province）
西安是一座古城
2.
云南
Yunnan
Yunnan Province
去云南旅行
3.
华山
Hud Shan
Hua Mountain
华山是一座名山
国庆节
Guoqing Jie
National Day
国庆节快到了
听说词语
听录音，把拼音写完整
Listen and complete the following Pinyin
23-2
1.写声调
Xi'an（西安）
yizhi（一直）
Yunnan（云南）
luxing（旅行）
Shujia（暑假）
haohaor（好好儿）
chepiao（车票）
Hua Shan（华山）
naojile（好极了）
2. 写声母
-ang（趟）
ai（待）
-an（班）
199

[扫描PDF页211；OCR，非人工核准]
博雅汉语听说•初级起步篇I
ie（节）
__i（历史）
eng__ing（风景）
Lang _ia（放假）
_ing__uo（听说）
_iang _ia（想家）
do __ing（报名）
uo__ing
ie（国庆节）
3.写韵母和声调
-9.
-（大概）
Y.
（应该）
（假期）
-（决定）
（可能）
-（考虑）
C_
-（参加）
n
zh_
（或者）
（老家）
听录音，把听到的词语写在相应钓图片下面，并大声朗读 Listen to the
23-3
recording. Write down the words that you heard under the corresponding
pictures and read them aloud
Z106L075347
蚌埠南站
BengbuBan
G32
北京南站
2018年08月27日14:46元
限來当日当次车
¥629.0元
15年13円号
-等座
3403221948キ＊＊*7924炭世炭
（2）
（3）
（4）
（5）
（6）
听录音，在下面的词语中迅速圈出听到的词
Listen to the recording and
23-4
quickly circle the words you heard in the words below
放假
假期
风景
历史
暑假
可能
旅行
老家
听说
决定
考虑
应该
想家
报名
或者
大概
参加
兴趣
200

[扫描PDF页212；OCR，非人工核准]
第23课
假期有什么打算
四
听求音，填空
Listen to the recording and fill in blanks
23-5
1.
-几天假
2.—多长时间
3.怎么着急
4. 人多_
丁
没问题
6. 回一-
-老家
-考试了
8.
很想去那儿
9. 挺_
10. 对
感兴趣
五
朗读词语
Read the following words aloud
1. 放假 （fang jia）
放寒假 （fang hanjia）
放暑假 （fang shijia）
放几天假（fang ji tian jia）
假期有多长 （jidqi you duo chang）
2. 兴趣很大（xingqu hen da）
不感兴趣（bu gan xingqu）
没有兴趣（meiyou xingqu）
对历史感兴趣（duilishi gan xingqu）
对旅行有兴趣 （duilixing you xingqu）
3. 待在家里（dai zai jia li））
待在北京（dai zai Beijing）
待多长时间（dai duo chang shfjian）
再待一会儿 （zdi dai yihuir）
4.漂亮极了（pidoliang jf le）
好极了 （haoji le）
好吃极了（hdochiji le）
多极了 （duoji le）
有意思极了 （you yisi jf le）
5. 车票（chepido）
机票（jipido）
电影票（dianyingpido）
门票（menpido）
一张票 （yi zhang pido）
6.好好儿学习（hdohaor xuexi）
好好儿休息（hdohaor xiuxi）
好好儿准备（hdohdor zhunbei）
好好儿我找（hdohaor zhdozhao ）
好好儿考虑考虑（hdohaor kaoli kdolii）
201

[扫描PDF页213；OCR，非人工核准]
博雅汉语听说•初级起步篇I
六
选词填空
Choose proper words and fill in blanks
跟对让
1. 对不起，我来晚了，
_你久等了。
我来说，这次考试太难了。
3.明天上课的时候我要
-老师请个假。
4.他一直
中国历史很感兴趣。
5. 老师
我们下课以后准备听写考试。
还是
或者
1. A：你决定今天去
明天去？
B：今天
明天都可以。
2. 你可以打电话__
发微信告诉他这件事。
3.好久不见，你说话
-这么有意思。
4.A：咱们吃饺子
-吃包子？
B：
吃饺子吧。
七
填空说短语
Fill in the blanks and say phrases
例 风景漂亮极了
1. 冬天_
极了
2. 他学习非常_
3. 哪天开始
-暑假
4.去一
-上海
5.从八点到八点五十是第一
课
6.回老家新年
7. 好久没回家，挺_家
8. 昨天没课，在家_了一天
听说可子
听录音，填空（可以写拼音）
Listen and fill in the blanks （you can write in
23-6
Pinyin）
202
1. 我和朋友打算_
-一起去旅行。

[扫描PDF页214；OCR，非人工核准]
第23课
假期有什么打算
2. 我在那儿」
了差不多一个星期。
3. 刚来中国的时候我很
4.那个地方
漂亮极了。
5. 我对
不太感兴趣。
6.上课时老师说了考试的安排，同学们
都知道了。
7. 看起来今天
会下雨。
他报名参加了一个暑期汉语班。
听句子，选择正确前回答 Listen to the recording and choose the right answer
1.（
）A. 很有兴趣
B. 我想学历史
C. 吃了早饭就去
2.（
） A. 我很着急
B. 我不着急
C.上课快迟到了
3.（
） A. 大概九点
B. 应该是明天
C. 已经决定了
4.（
） A. 八月三号
B. 已经买了
C. 买早上九点
5.（
） A. 我得安排时间
B. 那儿很漂亮
C. 大概两个星期
听录音中的问题，选择合适的回答，把相关问题钓序号填在括号里 Listen
23-8
to the questions, choose the proper answers and fill in the serial numbers of
corresponding questions
（
） 应该是七月十号吧。
（
）是啊，我打算去一个中国朋友家过春节。
（
） 可能去旅行，也可能回一趟老家。
（
）快半年了。
（
） 快要考试了，得好好儿准备。
（
）真不少，得早点儿去买。
（
） 真挺美的。
（
） 还没决定，再考虑考虑吧。
203

[扫描PDF页215；OCR，非人工核准]
博雅汉语听说•初级起步篇I
四
跟着录音重复句子 Listen to the recording and repeat the sentences
23-9
五
两个人一组，互相问答 Ask and answer each other in pairs
1. A：在你们国家，圣诞节放多长时间的假？
B：
2.A：放暑假的时候你一般干什么？
B：
3.A：下一个假期你有什么打算？
B：
4. A：你喜欢一个人去旅行吗？
B：
5. A：你对什么比较感兴趣？
B：
6.A：你多长时间没回老家了？想家吗？
B：
7. A：你觉得什么地方的风景比较漂亮？
B：
8. A：你觉得去哪儿买火车票比较好？
B：
六
听录音中的三个短语，然后按照正确尚顺序组成一句话，并读出来 Listen
23-10
to the three phrases in the tape, then compose a sentence in the correct order and
read it aloud
1.
2.
3.
204

[扫描PDF页216；OCR，非人工核准]
第23课
假期有什么打算
4.
七
找出下面句子中哪些“就”用法相同 Please find out which of the
following sentences have the same usage of“就”
1.他六点就出门了。
2.要是下雨，我就不去了。
3.上网查一下儿就知道了。
4. 如果你不喜欢，就算了。
5. 他就是你要找的人。
6.走路五分钟就到了。
7.他提前半个小时就来了。
8. 给他发个微信就行了。
9.食堂就在留学生宿舍楼旁边。
听说一段话
听录音，选择正确答案
Listen to the recording and choose the might answer
［第一段录音］假期你有什么打算
23-11
1. 女暑假有什么打算？（）
A. 去西安
B. 回老家
C. 去华山
2.男的打算在西安待多长时间？（
A. 一年
B. 两个星期
C. 大概一周
3.男的打算从西安再去哪儿玩儿？（
）
A. 上海
B. 华山
C. 风景漂亮地方
［第二段录音］去旅行
23-12
1.安娜打算去哪儿旅行？（
）
A. 云南
B. 内蒙古
C. 西安
2. 安娜打算怎么去旅行？
（
）
A. 还没决定
B. 坐飞机去
C. 坐火车去
205

[扫描PDF页217；OCR，非人工核准]
博雅汉语听说•初级起步篇I
3.大卫明天要干什么？（
）
A. 去旅行
B. 去买票
C. 在家休息
［第三段录音］要放暑假了
23-13
1. 什么时候开始放暑假？（
A. 下个星期
B. 两个月以后
C. 这个星期
2.她这个暑假打算干什么？（
）
A. 旅行
B. 学汉语
C. 回老家
3. 她暑假上午一般干什么？（
）
A. 上汉语课
B. 在家看书
C. 和朋友去打球
二 两个人一组，进行对话练习
Work in pairs, make a dialogue
1.你们什么时候考试？
2. 你觉得可能考什么？
3.你认为应该怎么准备考试？
成段表达：假期计划
Whole passage expression: The holiday plan
1. 你们什么时候放假？放多长时间的假？
2. 假期你有什么打算？
四
交际练习
Communicative practice
全班分组课下查资料，了解下面这几个地方的情况。每个组是一个旅行
社，选择一个地方，在课堂上介绍这个地方的风景、历史等情况，重点说明去
这个地方的旅行计划和安排。别的同学听了旅行社的介绍以后要提问题，然后
决定去不去这个地方旅行。最后看哪个旅行社吸引到的人最多。
The whole class will be divided into different groups and do some research
about the following places after class. Each group is a travel agency, and each group
should choose a place to introduce in the class, including the scenery, history and
206

[扫描PDF页218；OCR，非人工核准]
第23课
假期有什么打算
other aspects. The most important part should be travel plans and arrangements. Other
students are expected to ask their own questions after listening the introductions, and
then decide whether or not to travel to this place. At last, we will see which travel
agency attracts the most people.
u1q9.DH
Xian
Shanghai
西安
上海
早区
Yunnan
云南
重点句子
1. 快要放暑假了，假期你有什么打算？Kudi ydo fang shujia le, jiaqi ni you
shenme dasuan？
2. 我得回一趟老家。Wi dei hui yi tang ldojia.
3. 我对中国历史很感兴趣。Wi dui Zhongguo lishi hen gan xingqu.
4. 你打算在西安待多长时间？Ni ddsudn zai Xi'an dai duo chang shijian？
5. 风景漂亮极了。Fengjing pidoliang jf le.
6. 我还没决定，可能去内蒙古，也可能去再安。Wo hai mei jueding，keneng
qu Neimenggu, ye keneng qu Xi'an.
207

[扫描PDF页219；OCR，非人工核准]
博雅汉语听说•初级起步篇I
7.老师让我假期好好儿学学汉语语法。Ldoshi rang wo jiaqi hdohaor xuexue
Hanyi yufd.
8.天气好话，就去爬爬山，或者找朋友去打打球。Tianqi hdo dehud,jiu qu
papa shan, huozhe zhdo pengyou qu daida qiu.
208
