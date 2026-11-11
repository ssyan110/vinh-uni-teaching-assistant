from pathlib import Path
from bs4 import BeautifulSoup
from html import escape

ROOT = Path('/Users/ssyan110/Development/vinh-uni-teaching-assistant')
OLD = ROOT / 'lessons/boya-elementary-i/lesson-16/10-design/research/y1-w08-l16-l17-readaloud/v01/teacher-read-aloud-v08-openslide-14p.html'
OUT = Path(__file__).resolve().parent / 'teacher-read-aloud-v09-openslide-15p.html'
soup = BeautifulSoup(OLD.read_text(encoding='utf-8'), 'html.parser')
sections = soup.select('section.page')
assert len(sections) == 7
story1 = sections[1].select_one('.read p').get_text()
story2 = sections[4].select_one('.read p').get_text()

def page(n, title, meta, body):
    return f'''<section class="page"><div class="kicker">第16—17课 · 教师朗读稿 · v09 · 15页 OpenSlide 候选对照稿</div><h1 class="title">{title}</h1><div class="meta">{meta}</div>{body}<div class="footer"><span>教师专用 · 候选审阅稿 · 全文与答案勿投影</span><span>{n} / 8</span></div></section>'''

p1 = page(1, '课前定位与活动01｜个人报告', '课件第01—03页 · 2026-fall／初级起步篇 I 第16—17课 · 候选15页', '''<div class="flow"><b>课堂顺序</b><br>封面与路线 → 个人报告 → 听订单、核对并介绍 → 六格看图说点餐 → 图片菜单接单 → 听路线 → 听做客故事、核对并介绍 → 老家待客计划 → 六格故事 → 影片听记与问答。</div><h2>第01—02页｜开场</h2><p class="note">说明今天的8项活动。第02页四组路线分别为活动01、02—03、04—06、07—08。</p><h2>第03页｜介绍常去的食堂</h2><div class="read"><p>介绍你常去的一个学校食堂：在哪里？什么菜好吃？你为什么常去？只记关键词，再介绍给同学。听的人记下食堂和推荐的菜；没听清菜名，就请对方再说一次。</p></div><div class="label">带课做法</div><p class="note">给学生约5分钟想关键词，再安排个人报告。教师按实际人数抽听，反馈实际缺口。</p><div class="answer"><b>教师核对要点</b><p>位置、推荐菜与常去原因需清楚；无统一食堂答案。</p></div>''')
p2 = page(2, '活动02｜两个人去餐厅', '课件第04—05页 · 第16课 · 教师原创口语故事短文，沿用 v08 原文', f'''<div class="label">第04页｜听故事</div><p class="note">左侧“听老师读两次”；右侧五问。先让学生看问题，第一遍理解故事，第二遍补记关键词。两遍之间停约15秒。</p><div class="read"><p>{escape(story1)}</p></div><div class="label">第05页｜核对信息并发表</div><p class="note">先和同学核对听到的信息，再看笔记轮流介绍两位客人最后点了什么、服务员怎样确认。</p><div class="answer"><b>五问与教师核对答案｜勿投影</b><p>①几位客人？两位。②多少饺子、什么馅儿？半斤猪肉白菜馅儿。③还点了什么吃的？一碗鸡肉蘑菇面。④喝的？两杯水。⑤服务员最后做了什么？复述并确认订单。</p><p>“想吃”是选择过程，不另算订单。第06页六格图是看图说点餐过程，不把画面当作本短文逐格答案。</p></div>''')
p3 = str(sections[2]).replace('v08 · 14页', 'v09 · 15页').replace('3 / 7','3 / 8')
p4 = str(sections[3]).replace('v08 · 14页', 'v09 · 15页').replace('4 / 7','4 / 8')
p5 = page(5, '活动05｜小美来做客', '课件第10—11页 · 第17课 · 教师原创口语故事短文，沿用 v08 原文', f'''<div class="label">第10页｜听故事</div><p class="note">左侧“听老师读两次”；右侧四问。第一遍理解故事，第二遍补记关键词。两遍之间停约15秒。</p><div class="read"><p>{escape(story2)}</p></div><div class="label">第11页｜核对信息并发表</div><p class="note">先和同学核对，再看笔记轮流介绍小美喝了什么、帮了什么忙，最后谁煮面。</p><div class="answer"><b>四问与教师核对答案｜勿投影</b><p>①谁来做客？小美。②小美喝什么？茶。③她帮小安做了什么？摆好三个杯子。④最后谁煮面？小安。</p><p>小美问能否帮忙煮面只是提议；她实际没有煮。接受信息正确的不同句式。</p></div>''')
p6 = page(6, '活动06｜接待来老家的朋友', '课件第12页 · 学生个人接待计划', '''<div class="label">向学生说明</div><div class="read"><p>想一想老家的一个地方和一种餐食。朋友来玩时，你会带他／她去哪儿、请他／她吃什么、喝什么？按先后说两件事，并说明一个原因。</p></div><p class="note">给约2分钟想关键词。两人轮流介绍；听者问一个关于地点或餐食的具体问题，介绍者回答后交换角色。</p><div class="answer"><b>教师核对要点</b><p>接待计划须有地点、餐食、饮品、先后顺序和一个原因。学生自定安排，不照搬小美喝茶的故事；无唯一地点或菜名答案。</p></div>''')
p7 = str(sections[5]).replace('v08 · 14页', 'v09 · 15页').replace('活动06｜看图说完整六格故事','活动07｜看图说完整六格故事').replace('课件第12页','课件第13页').replace('6 / 7','7 / 8')
p8 = str(sections[6]).replace('v08 · 14页', 'v09 · 15页').replace('活动07｜影片听记与六题问答','活动08｜影片听记与六题问答').replace('课件第13—14页','课件第14—15页').replace('第13页｜看影片','第14页｜看影片').replace('第14页｜教师依次问','第15页｜教师依次问').replace('7 / 7','8 / 8')
source = OLD.read_text(encoding='utf-8')
head = source.split('<body>',1)[0].replace('v08 · 14页','v09 · 15页').replace('</title>', ' · 候选稿</title>')
html = head+'<body>'+''.join([p1,p2,p3,p4,p5,p6,p7,p8])+'</body></html>'
html = (html.replace('候选对照稿', '对照稿')
            .replace('候选审阅稿', '教师稿')
            .replace('候选15页', '15页')
            .replace(' · 候选稿</title>', '</title>'))
OUT.write_text(html,encoding='utf-8')
print(OUT)
