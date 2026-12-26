// Shared helpers use the same date and local answer store as the original study page.
function calendarCard(){
  return `<details id="calendar">
    <summary><b id="dayTopic">两周学习日历</b><small id="coverage" role="status">正在检查本机学习包…</small></summary>
    <div class="spread"><b>今天和未来 14 天</b><button id="syncNow" class="soft" onclick="StudyPacks.sync(true)">立即同步</button></div>
    <div class="daterow"></div>
    <p id="syncInfo"></p>
    <small>按北京时间换题。联网打开或切回页面时自动补齐。离线可看文章节选、练习题、听力文本和词表。官方录音、外部链接和在线 AI 需联网。清理网站数据会删除下载和作答。</small>
    </details>`
}
function updateCalendar(){
  const cal=$('#calendar'), pack=StudyPacks.get(date), info=StudyPacks.status()
  if(cal){
    const full=info.count===15
    cal.dataset.full=String(full && window.shellReady===true)
    $('#dayTopic').textContent=pack?'口语与写作 · '+pack.topic:info.busy?'正在读取学习日历…':'本日使用基础题库'
    const summary=info.through?'已存至 '+info.through.slice(5):'今天尚未缓存'
    $('#coverage').textContent=full && window.shellReady?'离线就绪 · '+summary+'　15/15 天':
      (full?'学习包已存 · 正在检查离线页面':info.busy?'同步中 · '+info.count+'/15 天':summary+' · '+info.count+'/15 天')
    $('#syncNow').disabled=info.busy || !navigator.onLine
    $('#syncNow').textContent=info.busy?'同步中…':navigator.onLine?'立即同步':'等待联网'
    const saved=StudyPacks.saved(date)
    $('#syncInfo').textContent=[!navigator.onLine?'已离线。':info.error,
      saved?date+' 已保存。':pack?'所选日期仅当前页面可用。':'所选日期暂无学习包，可练基础题库。',
      window.shellReady?'':'尚未确认页面可离线打开，请联网刷新。',
      info.asOf?'云端版本 '+info.asOf:''].filter(Boolean).join(' ')
    $('.daterow').innerHTML=info.days.map((d,i)=>{
      const p=StudyPacks.get(d)
      return `<button data-saved="${StudyPacks.saved(d)}" aria-current="${d===date?'date':'false'}" onclick="selectDay('${d}')">${i?d.slice(5):'今天'}<span>${esc(p?.topic||'基础题库')}</span><span>${StudyPacks.saved(d)?'✓ 已存':'未缓存'}</span></button>`
    }).join('')
    const listenLabel=$('#listenLabel')
    if(listenLabel)listenLabel.textContent=pack?'官方原声 + 每日精听 40 题':'官方原声 · 4 部分 40 题'
    const readingLabel=$('#readingLabel')
    if(readingLabel)readingLabel.textContent=pack?'3 篇节选 · 40 题 · 60 分钟':'在线媒体 · 40 题 · 60 分钟'
  }
  const root=$('#contextWords')
  if(root && pack?.context.length && !root.childElementCount){
    root.innerHTML=`<details class="passageWords"><summary>在当天阅读中学词 · ${pack.context.length} 个例句</summary>
      ${pack.context.map(([word,pos,meaning,sentence,n,k])=>`<p><b>${esc(word)}</b>　${esc(pos)} ${esc(meaning)}<br><span lang="en">${esc(sentence)}</span>
      <small>${esc(pack.articles[n-1].source)} · 第 ${n} 篇第 ${k} 段 · ${link(esc(pack.articles[n-1].url),'原文')}</small></p>`).join('')}</details>`
  }
}
function dailyList(items){
  return '<ol>'+items.map(item=>'<li>'+esc(item)+'</li>').join('')+'</ol>'
}
function packSpeaking({speaking:s}){
  return `<a class="primary" style="margin-top:14px" href="./speaking.html?date=${date}">用这套题练对话</a>`+
    bar(14)+`<h3>Part 1 · 日常问答</h3>${dailyList(s.p1)}
    <div class="box"><h3>Part 2 · 准备 1 分钟，讲 1–2 分钟</h3><b>${esc(s.p2.topic)}</b><p>You should say</p>${dailyList(s.p2.points)}</div>
    <h3>Part 3 · 深入讨论</h3>${dailyList(s.p3)}
    <details><summary>参考表达与第一题示范</summary><p>${s.expressions.map(esc).join(' · ')}</p><p>${esc(s.example)}</p>${link(score,'官方评分说明')}</details>
    ${area('packDraft','口语笔记 · 写下想改进的表达')}`
}
function packWriting({writing:w}){
  return bar(60)+`<h3>Task 1 · 20 分钟 · 至少 150 词</h3><p>${esc(w.task1)}</p>
    <table><thead><tr>${w.headers.map(h=>'<th>'+esc(h)+'</th>').join('')}</tr></thead>
    <tbody>${w.rows.map(row=>'<tr>'+row.map(v=>'<td>'+esc(v)+'</td>').join('')+'</tr>').join('')}</tbody></table>
    <small>原创模拟数据</small>${area('packW1','Task 1 答题区')}
    <h3>Task 2 · 40 分钟 · 至少 250 词</h3><p>${esc(w.task2)}</p>${area('packW2','Task 2 答题区')}
    <details><summary>写完后自查</summary>${dailyList(w.tips)}${link(score,'官方评分说明')}</details>`
}
function packItems(p,kind){
  return kind==='R'?p.questions:p.listening.flatMap(part=>part.items.map(([prompt,answer])=>({prompt,answer,type:'笔记填空'})))
}
function matchesAnswer(q,kind,i){
  const clean=s=>String(s??'').trim().toLowerCase().replace(/\s+/g,' ').replace(/[.。]$/,'')
  return clean(state['pack'+kind+i])===clean(q.answer)
}
function dailyField(q,kind,i){
  const key='pack'+kind+i, checked=state['pack'+kind+'Score']!=null, good=matchesAnswer(q,kind,i)
  return `<div class="line"><label class="dailyquestion"><small>${i+1} / 40 · ${esc(q.type)}</small><span lang="en">${esc(q.prompt)}</span><input autocomplete="off" autocapitalize="none" spellcheck="false" value="${esc(state[key])}" oninput="storeVal('${key}',this.value)" ${checked?'readonly':''}></label>
    ${checked?`<div class="answer ${good?'good':''}"><b>${good?'✓ 正确':'答案'} · ${esc(q.answer)}</b>${q.evidence?`<p>第 ${q.paragraph} 段 · ${esc(q.evidence)}</p>`:''}</div>`:''}</div>`
}
function packScore(kind){
  const count=state['pack'+kind+'Score']
  return count==null?'':`<div class="box"><b>本卷答对 ${count} / 40</b>　${btn('清空重练',"gradePack('"+kind+"',true)")}</div>`
}
function packSubmit(kind){
  return state['pack'+kind+'Score']!=null?'':`<p><button class="primary" onclick="gradePack('${kind}')">提交 40 题并核对</button></p>`
}
function gradePack(kind,reset=false){
  const questions=packItems(StudyPacks.get(date),kind),prefix='pack'+kind
  if(reset){
    if(!confirm('清空这套题的作答和分数？'))return
    questions.forEach((_,i)=>delete state[prefix+i])
    delete state[prefix+'Score']
  }else{
    const missing=questions.filter((_,i)=>!String(state[prefix+i]||'').trim()).length
    if(missing && !confirm('还有 '+missing+' 题空着，确定提交？'))return
    state[prefix+'Score']=questions.filter((q,i)=>matchesAnswer(q,kind,i)).length
  }
  save()
  study(kind==='R'?4:0)
  if(kind==='L')$('#dailyListening').open=true
}
function packReading(p){
  return bar(60)+`<p>3 篇英文节选 · 40 道自动编制的精读练习。匹配题填段落编号，选择题填字母，填空题按原文填写。交卷后显示原句，分数仅供自测。</p>
    <div class="reader-actions">${link(bc,'官方整卷 · 联网')}${btn('原有媒体卷','study(4,true)')}</div>${packScore('R')}`+
    p.articles.map((a,n)=>`<section class="sourcepiece">
      <h3>Passage ${n+1} · ${esc(a.title)}</h3>
      <small>${esc(a.source)} · ${link(esc(a.url),'原文')} · ${link('https://www.nasa.gov/nasa-brand-center/images-and-media/','教学节选说明')}</small>
      <details open><summary>展开或收起文章</summary>
        ${a.paragraphs.map((para,k)=>`<p lang="en"><b>${k+1}</b>${esc(para)}</p>`).join('')}</details>
      ${p.questions.map((q,i)=>q.passage===n+1?dailyField(q,'R',i):'').join('')}</section>`).join('')+packSubmit('R')
}
let readingRun=0, playingVoice=null
function stopDailyAudio(){
  readingRun++
  if(playingVoice && window.speechSynthesis)window.speechSynthesis.cancel()
  playingVoice=null
  const status=$('#voiceStatus')
  if(status)status.textContent=''
}
function readDailyPart(n){
  stopDailyAudio()
  const run=readingRun, synth=window.speechSynthesis, status=$('#voiceStatus')
  const fail=()=>{if(run===readingRun)status.textContent='朗读不可用，请安装本机英语语音或展开文稿。'}
  if(!synth || !window.SpeechSynthesisUtterance)return fail()
  const voices=synth.getVoices().filter(v=>/^en[-_]/i.test(v.lang) && (v.localService||navigator.onLine))
    .sort((a,b)=>Number(b.localService)-Number(a.localService)||Number(b.lang==='en-GB')-Number(a.lang==='en-GB'))
  const script=StudyPacks.get(date).listening[n].script
  const lines=script.split('\n').flatMap(line=>line.replace(/^[AB]:\s*/,'').replace(/([.!?])\s+/g,'$1\n').split('\n').filter(Boolean).map(text=>[text,line.startsWith('B:')?1:0]))
  let pos=0
  function next(){
    if(run!==readingRun)return
    if(pos>=lines.length){status.textContent='Part '+(n+1)+' 朗读结束';playingVoice=null;return}
    const [text,who]=lines[pos++]
    status.textContent='正在朗读 Part '+(n+1)+' · '+pos+'/'+lines.length
    const speech=playingVoice=new SpeechSynthesisUtterance(text)
    const voice=voices[who]||voices[0]
    if(voice)speech.voice=voice
    speech.lang=voice?.lang||'en-GB'
    speech.onend=next;speech.onerror=fail
    try{synth.speak(speech)}catch{fail()}
  }
  next()
}
window.addEventListener('pagehide',stopDailyAudio)
function packListening(p){
  const items=packItems(p,'L')
  return `<details id="dailyListening" class="box" ${!navigator.onLine||state.packLScore!=null?'open':''} ontoggle="if(!this.open)stopDailyAudio()">
    <summary>每日精听加练 · 4 部分 40 题</summary>
    <p>原创笔记填空，每空填一个词或数字。手机合成朗读，离线播放需要本机英语语音。官方原声模考见下方。</p>
    ${packScore('L')}<div class="bar"><button class="soft" onclick="stopDailyAudio()">停止朗读</button><small id="voiceStatus" role="status"></small></div>
    ${p.listening.map((part,n)=>`<h3>Part ${n+1} · ${esc(part.title)}</h3>
      ${btn('朗读 Part '+(n+1),'readDailyPart('+n+')')}<details><summary>查看文稿</summary><p class="packText" lang="en">${esc(part.script)}</p></details>
      ${items.slice(n*10,n*10+10).map((q,i)=>dailyField(q,'L',n*10+i)).join('')}`).join('')}
    ${packSubmit('L')}</details><h3>官方原声模考 · 需联网</h3>`+listen()
}
