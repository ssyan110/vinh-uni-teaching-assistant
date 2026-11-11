from pathlib import Path
import json
import re
import subprocess

root = Path(__file__).resolve().parent
out = root / 'oral-exam-review'
out.mkdir(exist_ok=True)
ref = 'codex/oral-practice-mobile-ipad-20261027'
prefix = 'classroom-tools/speaking-challenge/exam/'
for name in ('index.html', 'styles.css', 'app.js', 'logic.js', 'test-logic.mjs'):
    data = subprocess.check_output(['git', 'show', f'{ref}:{prefix}{name}'])
    if name == 'index.html':
        data = data.replace('口语练习'.encode(), '口语考试审阅'.encode())
    (out / name).write_bytes(data)

text = (root / '口语问题-学生题卡审阅稿.md').read_text(encoding='utf-8')
blocks = re.findall(r'(?ms)^## (A\d{2})\n(.*?)(?=^## A\d{2}\n|\Z)', text)
questions = []
for item_id, block in blocks:
    lines = [line.strip() for line in block.splitlines() if line.strip()]
    assert len(lines) == 2, (item_id, lines)
    questions.append({'id': item_id, 'title': item_id, 'prompt': lines[0], 'hints': [lines[1]]})

index = (root / '口语图片题-审阅目录.md').read_text(encoding='utf-8')
rows = re.findall(r'\| (B\d{2}) \| ([^|]+?) \| \[查看(?:修订图)?\]\(([^)]+)\) \|', index)
pictures = []
for item_id, title, path in rows:
    target = (root / path).resolve()
    assert target.is_file() and target.parent == (root / 'speaking-images').resolve(), target
    pictures.append({'id': item_id, 'title': title.strip(), 'cue': '请按从左到右、从上到下的顺序讲故事。', 'src': '../' + path, 'alt': f'{title.strip()}：六格图片，按从左到右、从上到下的顺序讲述。'})
assert [q['id'] for q in questions] == [f'A{i:02}' for i in range(1, 31)]
assert [p['id'] for p in pictures] == [f'B{i:02}' for i in range(1, 21)]
(out / 'content.js').write_text('window.ORAL_EXAM_BANK = ' + json.dumps({'questions': questions, 'pictures': pictures}, ensure_ascii=False, indent=2) + ';\n', encoding='utf-8')
print(f'口语题 {len(questions)}，图片 {len(pictures)}；仅供审阅。')
