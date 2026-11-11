import { createRequire } from 'node:module';
import { readFile } from 'node:fs/promises';
import path from 'node:path';
const require = createRequire('/Users/ssyan110/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/package.json');
const { Workbook, SpreadsheetFile } = await import(require.resolve('@oai/artifact-tool'));
const root = '/Users/ssyan110/Development/vinh-uni-teaching-assistant';
const dir = path.join(root, 'course/offerings/2026-fall/assessment/y2-midterm-2026');
const source = JSON.parse(await readFile(path.join(dir, 'tocfl-a3-50-review/manifest.json'), 'utf8'));
const items = JSON.parse(await readFile(path.join(root, '.agent/runs/y2-midterm-audio-review-20261029/staging/items.json'), 'utf8')).items;
if (items.length !== 50 || source.items.length !== 50) throw new Error('候选题数不等于50');
const wb = Workbook.create();
const names = ['测验总表', '题库', '组卷明细', '音频库', '成绩总览', '作答入口', '使用说明'];
const sheets = Object.fromEntries(names.map(name => [name, wb.worksheets.add(name)]));
const exam = 'Y2-MIDTERM-2026';
const bank = [['question_id','版本','教材范围','题型','题干','A','B','C','D','候选答案','原题编号','图片路径','内容状态']];
const detail = [['exam_id','题序','question_id','题目版本','分值','audio_id','播放次数','原题号','题型','题干','A','B','C','D','候选答案']];
const audio = [['audio_id','来源','音频位置（项目相对路径）','时长秒','音频SHA-256','技术核验','原音完整性','教师亲听','播放次数','题号']];
for (let i = 0; i < 50; i++) {
  const q = items[i], a = source.items[i];
  if (q.number !== i + 1 || a.number !== i + 1 || q.audio_id !== a.source_id) throw new Error(`第${i+1}题映射不一致`);
  const options = [...q.options]; while (options.length < 4) options.push('');
  const answer = 'ABCD'[q.answer_index];
  bank.push([q.id,1,'初级I–II、准中级I已教范围待核','单选',q.prompt,...options,answer,a.source_id,a.picture || '','待审阅']);
  detail.push([exam,i+1,q.id,1,2,q.audio_id,'待核',a.source_id,'单选',q.prompt,...options,answer]);
  audio.push([q.audio_id,'TOCFL模拟题','course/offerings/2026-fall/assessment/y2-midterm-2026/tocfl-a3-50-review/'+a.audio,a.duration_seconds,a.audio_sha256,'可解码','待逐段核验','待教师亲听','待核',i+1]);
}
const tabs = {
 '题库': bank, '组卷明细': detail, '音频库': audio,
 '测验总表': [['exam_id','测验名称','周次／日期','教材与课次','选择题数','总分','测验状态','学生作答','本卷题目','教师音频','成绩／答卷','音频核验','备注'],[exam,'二年级期中听力','2026-11-09至11-15','初级I–II、准中级I已教范围待核',50,100,'审阅中・未发布','未发布','见组卷明细','见音频库及本地试听台','见作答入口','50音频可解码；逐段试听待完成','40张题图未导入Form；考试时长待试跑']],
 '成绩总览': [['测验编号','测验名称','正式答卷数','平均分','状态'],[exam,'二年级期中听力','','','未发布；不预填成绩']],
 '作答入口': [['项目','链接／状态','说明'],['教师编辑表单','https://docs.google.com/forms/d/1ovcDfEHqSEvksPlF6YR5JyRBR2y7vMWL_oGFqdCyyhs/edit','未发布，40张题图未导入'],['原始答卷表','https://docs.google.com/spreadsheets/d/13aR7v1ScT08OjaAdIZF3TPp-2z9Sl-XRQfPihDGKhAY/edit','独立回应表；未测试实际答卷'],['教师试听台','项目内 .agent/runs/y2-midterm-audio-review-20261029/staging/index.html','本地HTTP启动后使用；未完成逐段试听']],
 '使用说明': [['操作','具体做法','完成标准'],['查看考试','从测验总表找到测验，检查审阅状态','未批准或缺图不得施测'],['核对题库','按question_id核对题干、选项、候选答案及原题图','逐题核实已教范围和答案'],['检查音频','从音频库按题号核对原音与原题','逐段听审并记录播放次数'],['查看作答','在作答入口打开独立回应表','答卷写入和计分需实际测试'],['调整时间','完整试跑后调整第六课及考试时间','当天不能完成的实体教学安排后续补足']]
};
for (const [name, rows] of Object.entries(tabs)) {
  const sh=sheets[name];
  sh.getRangeByIndexes(0,0,rows.length,rows[0].length).values=rows;
  sh.freezePanes.freezeRows(1);
  sh.getRangeByIndexes(0,0,1,rows[0].length).format={fill:'#17324D',font:{bold:true,color:'#FFFFFF',size:11}};
  sh.getRangeByIndexes(0,0,rows.length,rows[0].length).format.columnWidth=160;
}
wb.recalculate();
await (await SpreadsheetFile.exportXlsx(wb)).save(path.join(dir,'二年级综合测验中心-审阅稿.xlsx'));
console.log(JSON.stringify({sheets:names,questions:bank.length-1,audio:audio.length-1}));
