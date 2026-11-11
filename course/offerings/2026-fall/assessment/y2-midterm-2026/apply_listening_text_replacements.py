#!/usr/bin/env python3
"""Make four tentative, traceable text-option substitutions in the review pack."""
import hashlib,json,re,shutil,subprocess
from pathlib import Path
root=Path('/Users/ssyan110/Development/vinh-uni-teaching-assistant').resolve()
base=root/'course/offerings/2026-fall/assessment/y2-midterm-2026/tocfl-a3-50-review'
source=root/'lessons/boya-elementary-i/lesson-15/10-design/assessment/w07-l04-l15-20261022'
snapshot=json.loads((root/'.agent/runs/w07-l15-dialogue-50q-20261023/staging/snapshot/items.json').read_text(encoding='utf8'))['items']
originals={x['audio_id']:x for x in snapshot}
replace={42:('TOCFL-A5-Q42','旅行及遗失钱包；4句日常对话取代筷子文化推断，仍须核对旅行等词'),43:('TOCFL-A5-Q46','海边活动及穿着；取代医院网络挂号，仍须核对沙滩等词'),48:('TOCFL-A4-Q45','认识新朋友及聊天；取代修课与教师身份推断，舞会等词待核'),49:('TOCFL-A4-Q46','迟到和约会；取代登山季节及安全判断，态度推断仍需复核')}
m=json.loads((base/'manifest.json').read_text(encoding='utf8')); s=(base/'听力50题-学生候选卷.md').read_text(encoding='utf8'); t=(base/'听力50题-教师候选答案.md').read_text(encoding='utf8')
for n,(tag,reason) in replace.items():
 item=m['items'][n-1]; assert item['source_id']==f'TOCFL-A3-Q{n:02d}'
 orig=originals[tag]; choices=orig['options']; assert len(choices)==4
 src=source/'audio-single'/f'{tag}.wav'; dst=base/'audio-original'/f'{tag}.wav'; assert src.exists() and not dst.exists();shutil.copy2(src,dst)
 dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1',str(dst)]).strip())
 item.update({'source_id':tag,'source_member':None,'source_question_pdf':str((source/'source'/f'{tag.split("-")[1]}-en_s.pdf').relative_to(root)), 'audio':str(dst.relative_to(base)), 'audio_sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),'duration_seconds':round(dur,2),'previous_source_id':f'TOCFL-A3-Q{n:02d}','review':'tentative_replacement_needs_listening_and_language_review','replacement_reason':reason+'；W07历史快照出现，暴露情况待核'})
 body='\n'.join(f'{c}. {v}' for c,v in zip('ABCD',choices))
 pat=rf'(?ms)(^## 第{n}题\n\n).*?(?=^## 第\d+题\n|\Z)'; s,count=re.subn(pat,lambda k:k.group(1)+body+'\n\n',s);assert count==1
 lines=t.splitlines(); ix=[i for i,x in enumerate(lines) if x.startswith(f'| {n} | ')]; assert len(ix)==1
 lines[ix[0]]=f'| {n} | {orig["answer"]} | {item["audio"]} | {tag}原题本第{orig["source_pdf_page"]}页 | {reason}；W07历史快照出现，暴露及音频待核 |';t='\n'.join(lines)+'\n'
t=t.replace('第18、28、33题暂分别替换为第四辑第21题、第四辑第16题、第五辑第34题，题图、原音和答案对应其原卷。','第18、28、33、42、43、48、49题暂以第四、五辑题目替换，具体来源逐题见下表；原音和答案对应原卷。')
t=t.replace('三个替代题音频', '七个替代题音频')
m['source']='TOCFL Band A set 3 mock examination with 7 tentative substitutions from sets 4 and 5'
(base/'manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf8'); (base/'听力50题-学生候选卷.md').write_text(s,encoding='utf8'); (base/'听力50题-教师候选答案.md').write_text(t,encoding='utf8')
print('Installed 4 tentative source-traceable text-option replacements')
