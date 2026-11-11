#!/usr/bin/env python3
"""Create a review-only source-preserving A3 listening pack."""
import hashlib
import json
import re
import subprocess
from pathlib import Path
import fitz

root = Path('/Users/ssyan110/Development/vinh-uni-teaching-assistant').resolve()
out = root / 'course/offerings/2026-fall/assessment/y2-midterm-2026/tocfl-a3-50-review'
source = root / 'lessons/boya-elementary-i/lesson-15/10-design/assessment/w07-l04-l15-20261022/source/A3-en_s.pdf'
archive = root / '.agent/runs/w08-assessment-20261023/official/mock3_BandA_mp3_en.rar'
assert root in out.resolve().parents and source.is_file() and archive.is_file()
if out.exists():
    raise SystemExit('Output exists: refuse to overwrite')
audio_dir, picture_dir = out / 'audio-original', out / 'question-pictures'
audio_dir.mkdir(parents=True)
picture_dir.mkdir()
doc = fitz.open(source)
groups = [(0,1),(1,11),(2,26),(3,41)]
rows = []
for n in range(1,51):
    part = 1 if n <= 10 else 2 if n <= 25 else 3 if n <= 40 else 4
    member = f'mock3_BandA_mp3_en/mock3_BandA_mp3_en/{part}-{n:02d}.mp3'
    data = subprocess.run(['bsdtar','-xOf',str(archive),member], check=True, capture_output=True).stdout
    if len(data) < 1000:
        raise ValueError(f'Empty audio {n}')
    target = audio_dir / f'A3-Q{n:02d}.mp3'
    target.write_bytes(data)
    seconds = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1',str(target)]).strip())
    picture = None
    if n <= 40:
        pageindex = 3+(n-1)//5 if n<=10 else 7+(n-11)//5 if n<=25 else 11+(n-26)//5
        labels = sorted((int(m.group(1)), b[1]) for b in doc[pageindex].get_text('blocks') if (m := re.match(r'^\s*(\d+)\.', b[4])))
        labels.sort(key=lambda x:x[1])
        assert len(labels) == 5
        row = next(i for i, (number, _) in enumerate(labels) if number == n)
        top = labels[row][1] - 1
        bottom = labels[row + 1][1] - 1 if row < 4 else min(top + 137, 790)
        pix = doc[pageindex].get_pixmap(matrix=fitz.Matrix(2,2), clip=fitz.Rect(20,top,575,bottom), alpha=False)
        picture = picture_dir / f'A3-Q{n:02d}.png'
        pix.save(str(picture))
    rows.append({'number':n,'part':part,'source_id':f'TOCFL-A3-Q{n:02d}', 'audio':str(target.relative_to(out)), 'duration_seconds':round(seconds,2), 'audio_sha256':hashlib.sha256(data).hexdigest(),'source_member':member,'picture':str(picture.relative_to(out)) if picture else None, 'review':'pending_level_and_listening_review'})
(out/'manifest.json').write_text(json.dumps({'status':'review_only_unapproved','source':'TOCFL Band A set 3 mock examination','source_url':'https://tocfl.edu.tw/tocfl/index.php/teach/test/page/1','source_question_pdf':str(source.relative_to(root)),'original_audio_archive':str(archive.relative_to(root)), 'audio_note':'Original files may contain repeated playback and pauses; no trimming or prescribed playback count was applied.', 'items':rows},ensure_ascii=False,indent=2)+'\n', encoding='utf-8')
print(f'Prepared {len(rows)} original audio files, {sum(r["picture"] is not None for r in rows)} cropped source images. Original audio total: {sum(r["duration_seconds"] for r in rows):.2f} seconds.')
