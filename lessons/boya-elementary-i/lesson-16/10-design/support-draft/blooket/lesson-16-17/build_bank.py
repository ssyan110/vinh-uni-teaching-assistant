"""Build the merged Year 1 Lessons 16–17 Blooket review draft."""
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VOCAB = [
    (16, "饺子", "jiǎozi"), (16, "包子", "bāozi"), (16, "面条儿", "miàntiáor"),
    (16, "份", "fèn"), (16, "两", "liǎng"), (16, "座位", "zuòwèi"),
    (16, "猪肉", "zhūròu"), (16, "白菜", "báicài"), (16, "光临", "guānglín"),
    (16, "菜单", "càidān"), (16, "离", "lí"), (16, "多", "duō"),
    (16, "味道", "wèidao"), (16, "北方", "běifāng"), (16, "米饭", "mǐfàn"),
    (16, "点", "diǎn"), (16, "菜", "cài"), (16, "这儿", "zhèr"),
    (16, "面食", "miànshí"), (16, "鸡肉", "jīròu"), (16, "不错", "búcuò"),
    (16, "位", "wèi"), (16, "南方", "nánfāng"), (16, "蘑菇", "mógu"),
    (16, "馅儿", "xiànr"), (17, "喝", "hē"), (17, "茶", "chá"),
    (17, "还是", "háishi"), (17, "搬", "bān"), (17, "往", "wǎng"),
    (17, "尝", "cháng"), (17, "走", "zǒu"), (17, "地方", "dìfang"),
    (17, "进", "jìn"), (17, "以前", "yǐqián"), (17, "不用", "búyòng"),
    (17, "做菜", "zuò cài"), (17, "红酒", "hóngjiǔ"), (17, "会", "huì"),
    (17, "帮忙", "bāng máng"), (17, "看起来", "kàn qilai"),
    (17, "行", "xíng"), (17, "忙", "máng"), (17, "走路", "zǒu lù"),
    (17, "第一", "dì-yī"), (17, "随便", "suíbiàn"), (17, "路口", "lùkǒu"),
]

# Each item: question, correct answer, three distinct distractors, source label.
CONTEXT = [
    ("两个人去餐厅。服务员问：‘请问几位？’客人怎么回答？", "两位", ["一位", "三位", "四位"], "teacher-v07/story-order"),
    ("客人说：‘来半斤猪肉白菜饺子。’他们点了多少饺子？", "半斤", ["一斤", "二两", "两份"], "teacher-v07/story-order"),
    ("客人说：‘来半斤猪肉白菜饺子。’饺子是什么馅儿？", "猪肉白菜", ["鸡肉蘑菇", "白菜鸡蛋", "蘑菇鸡蛋"], "teacher-v07/story-order"),
    ("客人又说：‘还要一碗鸡肉蘑菇面。’他们又点了什么？", "鸡肉蘑菇面", ["猪肉白菜饺子", "米饭", "豆腐汤"], "teacher-v07/story-order"),
    ("客人说：‘还要两杯水。’他们点了什么喝的？", "两杯水", ["一杯茶", "两杯茶", "一杯水"], "teacher-v07/story-order"),
    ("客人点完餐，服务员又说了一遍订单。服务员在做什么？", "确认订单", ["请客人搬家", "介绍路线", "问客人住哪儿"], "source-check-v09/story-order"),
    ("菜单上半斤猪肉白菜饺子12元，一斤24元。客人只要半斤，应付多少？", "12元", ["10元", "20元", "24元"], "student-v09/menu"),
    ("菜单上茶一杯3元，水一杯0元。两人各喝一杯茶，一共多少钱？", "6元", ["0元", "3元", "9元"], "student-v09/menu"),
    ("小美说：‘我不吃肉。’菜单有白菜鸡蛋饺子和鸡肉蘑菇面。她能选哪一种？", "白菜鸡蛋饺子", ["鸡肉蘑菇面", "猪肉白菜饺子", "猪肉面"], "teacher-v07/menu-order"),
    ("小安要半斤猪肉白菜饺子和水；小美要半斤白菜鸡蛋饺子和茶。饮品是谁喝茶？", "小美", ["小安", "两个人都喝茶", "两个人都不喝茶"], "teacher-v07/menu-order"),
    ("从学校南门往东走，第一个路口不要转。应该在哪里转？", "第二个路口", ["第一个路口", "学校南门", "公园门口"], "teacher-v07/route"),
    ("从学校南门往东走，到第二个路口往左转。往左是哪个方向？", "北", ["南", "东", "西"], "teacher-v07/route"),
    ("从学校南门往东走，在第一个路口往左转，会先到哪里？", "书店", ["便利店", "咖啡馆", "小林家"], "teacher-v07/route"),
    ("走到便利店，小林家在便利店东边的楼里。终点是哪里？", "小林家", ["便利店", "书店", "公园"], "teacher-v07/route"),
    ("小美来做客，小安问：‘喝茶还是喝咖啡？’小美选了茶。她喝什么？", "茶", ["咖啡", "水", "红酒"], "teacher-v07/visit"),
    ("小美来做客，答应帮忙摆三个杯子。她帮忙做什么？", "摆三个杯子", ["煮面", "搬桌子", "点菜"], "teacher-v07/visit"),
    ("小美摆杯子，小安煮面。谁煮面？", "小安", ["小美", "两个人一起", "没有人"], "teacher-v07/visit"),
    ("小林请小安选茶或咖啡，小安选茶。小安选了什么？", "茶", ["咖啡", "水", "红酒"], "teacher-v07/comic"),
    ("小安摆杯子，小林煮面。谁摆杯子？", "小安", ["小林", "小美", "服务员"], "teacher-v07/comic"),
    ("两人都饿了，决定去餐厅。他们为什么去餐厅？", "两个人都饿了", ["要去搬家", "要去书店", "要去找小林"], "teacher-v07/video"),
    ("一位客人想吃清淡的，另一位喜欢辣的。他们的口味怎么样？", "不一样", ["都喜欢辣的", "都喜欢清淡的", "都不想吃饭"], "teacher-v07/video"),
    ("两人各要一份芒果布丁。一共点了几份？", "两份", ["一份", "三份", "四份"], "teacher-v07/video"),
]
INTEGRATION = [
    ("菜单上半斤猪肉白菜饺子12元，半斤白菜鸡蛋饺子10元，茶3元，水0元。各买一份饺子和一杯饮品，共多少钱？", "25元", ["22元", "27元", "30元"], "teacher-v07/menu-order"),
    ("小美不吃肉。菜单上白菜鸡蛋饺子半斤10元，茶3元；小安要猪肉白菜饺子半斤12元和水。哪张订单符合两人的需要？", "两种饺子各半斤、茶一杯、水一杯", ["两份猪肉饺子、两杯茶", "鸡肉蘑菇面、猪肉饺子、两杯水", "一斤猪肉饺子、一杯水"], "teacher-v07/menu-order"),
    ("两人最多花30元。小安点鸡肉蘑菇面16元，小美点白菜鸡蛋饺子10元，还要一杯茶3元。还剩多少钱？", "1元", ["0元", "3元", "5元"], "teacher-v07/menu-order"),
    ("从学校南门往东走，第二个路口往左到便利店。小林家在便利店东边。到便利店后还要往哪里走？", "往东", ["往西", "往南", "回学校"], "teacher-v07/route"),
    ("从学校南门到小林家，先经过第一个路口，再在第二个路口左转。哪句指路正确？", "第一个路口直走，第二个路口往左", ["第一个路口往左，第二个路口直走", "第一个路口往右，第二个路口往右", "两个路口都往左"], "teacher-v07/route"),
    ("小安去小林家做客。小林请他选茶或咖啡；小安选茶，之后摆杯子。小安做了哪两件事？", "选茶、摆杯子", ["选咖啡、煮面", "点饺子、摆杯子", "选茶、煮面"], "teacher-v07/comic"),
    ("小美来做客，选茶并摆三个杯子；小安煮面。哪句把饮品和分工都说对了？", "小美喝茶、摆杯子；小安煮面", ["小美喝咖啡、煮面；小安摆杯子", "小美喝茶、煮面；小安摆杯子", "小美喝红酒；两人点菜"], "teacher-v07/visit"),
    ("菜单上半斤白菜鸡蛋饺子10元，茶3元，水0元；小美不吃肉且想喝茶。哪份选择同时符合需要和价格？", "半斤白菜鸡蛋饺子和茶，共13元", ["半斤猪肉白菜饺子和茶，共15元", "鸡肉蘑菇面和水，共16元", "半斤白菜鸡蛋饺子和水，共10元"], "teacher-v07/menu-order"),
]

HEADER = ["Question #", "Question Text", "Answer 1", "Answer 2", "Answer 3\n(Optional)", "Answer 4\n(Optional)", "Time Limit (sec)\n(Max: 300 seconds)", "Correct Answer(s)\n(Only include Answer #)"]


def main():
    questions = []
    for i, (lesson, word, pinyin) in enumerate(VOCAB):
        distractors = []
        for offset in (1, 7, 17, 23, 31):
            value = VOCAB[(i + offset) % len(VOCAB)][2]
            if value != pinyin and value not in distractors:
                distractors.append(value)
            if len(distractors) == 3:
                break
        questions.append(dict(type="vocabulary", lesson=lesson, question=f"“{word}”的拼音是什么？", answer=pinyin, distractors=distractors, source=f"online-lesson-{lesson}/vocabulary"))
    for kind, data in (("context", CONTEXT), ("integration", INTEGRATION)):
        for question, answer, distractors, source in data:
            questions.append(dict(type=kind, lesson="16-17", question=question, answer=answer, distractors=distractors, source=source))
    assert len(questions) == 77
    rows = [["Blooket\nImport Template"] + [""] * 7, HEADER]
    for i, item in enumerate(questions):
        position = i % 4
        choices = item["distractors"].copy()
        choices.insert(position, item["answer"])
        assert len(choices) == len(set(choices)) == 4
        item.update(number=i + 1, options=choices, correct_answer=position + 1)
        rows.append([i + 1, item["question"], *choices, {"vocabulary": 30, "context": 45, "integration": 60}[item["type"]], position + 1])
    csv_path = ROOT / "lesson-16-17-blooket-审阅稿.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as out:
        csv.writer(out).writerows(rows)
    (ROOT / "lesson-16-17-blooket-题库.json").write_text(json.dumps(questions, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    qa = dict(offering_id="2026-fall", class_scope="BOYA-LS-E1-Y1S1-2026F", lesson_keys=["boya-elementary-i:lesson-16", "boya-elementary-i:lesson-17"], state="review_draft", total=len(questions), mix=dict(Counter(q["type"] for q in questions)), vocabulary_coverage={"lesson-16": 25, "lesson-17": 22}, answer_positions=dict(Counter(q["correct_answer"] for q in questions)), time_limits={"vocabulary": 30, "context": 45, "integration": 60}, sources={"lesson_16_pptx": "lessons/boya-elementary-i/lesson-16/10-design/pptx-draft/online/lesson-16-在线预习.pptx", "lesson_17_pptx": "lessons/boya-elementary-i/lesson-17/10-design/pptx-draft/online/lesson-17-在线预习.pptx", "reviewed_teacher": "lessons/boya-elementary-i/lesson-17/10-design/reviewed/y1-w08-l16-l17-v07/teacher.md", "student_candidate": "lessons/boya-elementary-i/lesson-16/10-design/reviewed/y1-w08-l16-l17-v09/student.md", "source_intake": "lessons/boya-elementary-i/lesson-16/10-design/source-snapshots/y1-w08-l16-l17/source-intake.json"}, source_notes={"vocabulary": "Online pre-study PPTX vocabulary pages; lesson-17 会 and 随便 require teacher visual readback because their PPTX text is embedded as images.", "context": "Teacher-v07 supplies story, route, menu, visit, comic and video facts; student-v09 confirms current prompts and menu. Each question gives the facts needed to answer it and is not labelled textbook dialogue.", "limitations": "Book source PDF is outside the authorized project root. Earlier derived CSV contains OCR-corrupt pinyin and omits 离; it was not used for answer keys. Teacher review and Blooket import remain pending."})
    (ROOT / "lesson-16-17-blooket-qa.json").write_text(json.dumps(qa, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
