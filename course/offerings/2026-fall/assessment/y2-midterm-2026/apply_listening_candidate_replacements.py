#!/usr/bin/env python3
"""Prepare three source-traceable tentative candidate substitutions."""
import hashlib,json,shutil,subprocess
from pathlib import Path
root=Path('/Users/ssyan110/Development/vinh-uni-teaching-assistant').resolve()
base=root/'course/offerings/2026-fall/assessment/y2-midterm-2026/tocfl-a3-50-review'
source=root/'lessons/boya-elementary-i/lesson-15/10-design/assessment/w07-l04-l15-20261022'
replacements={18:('TOCFL-A4-Q21','B','手机坏了，原因理解；旧W07快照曾使用，题目暴露情况待核'),28:('TOCFL-A4-Q16','A','问路：直走、路口与左转；旧W07快照曾使用，路线词语须核对'),33:('TOCFL-A5-Q34','A','整理房间与日程；旧W07快照曾使用，题目暴露情况待核')}
manifest=json.loads((base/'manifest.json').read_text(encoding='utf8'))
student=(base/'听力50题-学生候选卷.md').read_text(encoding='utf8')
teacher=(base/'听力50题-教师候选答案.md').read_text(encoding='utf8')
for n,(tag,key,note) in replacements.items():
 item=manifest['items'][n-1]; assert item['number']==n and item['source_id']==f'TOCFL-A3-Q{n:02d}'
 audio=source/'audio-single'/f'{tag}.wav'; pic=source/'images'/f'{tag}.png'
 assert audio.is_file() and pic.is_file()
 newaudio=base/'audio-original'/f'{tag}.wav'; newpic=base/'question-pictures'/f'{tag}.png'
 assert not newaudio.exists() and not newpic.exists()
 shutil.copy2(audio,newaudio);shutil.copy2(pic,newpic)
 old_audio=item['audio'];old_pic=item['picture']
 duration=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1',str(newaudio)]).strip())
 item.update({'source_id':tag,'source_member':None,'source_question_pdf':str((source/'source'/f'{tag.split("-")[1]}-en_s.pdf').relative_to(root)), 'audio':str(newaudio.relative_to(base)),'picture':str(newpic.relative_to(base)), 'audio_sha256':hashlib.sha256(newaudio.read_bytes()).hexdigest(), 'duration_seconds':round(duration,2), 'previous_source_id':f'TOCFL-A3-Q{n:02d}', 'review':'tentative_replacement_needs_listening_and_language_review','replacement_reason':note})
 old=f'![第{n}题原题图片]({old_pic})'; new=f'![第{n}题原题图片]({item["picture"]})'
 assert student.count(old)==1; student=student.replace(old,new)
 lines=teacher.splitlines(); prefix=f'| {n} | '
 matches=[i for i,line in enumerate(lines) if line.startswith(prefix)]
 assert len(matches)==1
 lines[matches[0]]=f'| {n} | {key} | {item["audio"]} | {item["picture"]} | {note}；原音、图片及范围待核 |'
 teacher='\n'.join(lines)+'\n'
student=student.replace('第11—40题：看每题三张图片，听对话，选择符合对话或问题的图片。','第11—40题：看每题三张图片，听对话，选择符合对话或问题的图片。')
teacher=teacher.replace('来源为 TOCFL Band A 第三辑模拟题；题目顺序及原音索引保持原卷。', '来源以 TOCFL Band A 第三辑模拟题为主；第18、28、33题暂分别替换为第四辑第21题、第四辑第16题、第五辑第34题，题图、原音和答案对应其原卷。')
teacher=teacher.replace('原始音频未经裁剪：每个文件可能包括重复、题号或等待。不可机械再播两遍，需逐段试听后确定播放方式。原始音频合计34分51秒，未含考试操作，不能确认符合35分钟。','第三辑原音未经裁剪，可能包括重复、题号或等待；三个替代题音频来自一年级已剪辑过的原音样本，需逐题核对是否保留完整语义。不可机械按文件统一播两遍，必须逐段试听后确定播放方式。替换后考试时长须重新测算。')
manifest['source']='TOCFL Band A set 3 mock examination with 3 tentative substitutions from sets 4 and 5'
(base/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
(base/'听力50题-学生候选卷.md').write_text(student,encoding='utf8')
(base/'听力50题-教师候选答案.md').write_text(teacher,encoding='utf8')
print('Installed 3 tentative source-traceable replacements')
