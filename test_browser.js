const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const src=fs.readFileSync(__dirname+'/docs/index.html','utf8').split('<script>')[1].split('</script>')[0];
const elements=new Map();
const voices=['dragon','fish','cat','grok'].map(voice=>({
 dataset:{voice},setAttribute(key,value){this[key]=value}
}));
const document={
 getElementById(id){
  if(!elements.has(id))elements.set(id,{style:{},value:''});
  return elements.get(id);
 },
 querySelectorAll(selector){return selector==='[data-voice]'?voices:[]},
};
const ctx=vm.createContext({URL,URLSearchParams,performance,setTimeout,clearTimeout,AbortController,document,location:{hostname:''}});
vm.runInContext(src,ctx);
const grokDocument={
 getElementById(id){
  if(!elements.has('grok:'+id))elements.set('grok:'+id,{style:{},value:''});
  return elements.get('grok:'+id);
 },
 querySelectorAll(){return []},
 documentElement:{dataset:{}},
};
const grokCtx=vm.createContext({URL,URLSearchParams,performance,setTimeout,clearTimeout,AbortController,document:grokDocument,location:{hostname:'',search:'?mode=grok'}});
vm.runInContext(src,grokCtx);
assert.equal(grokDocument.getElementById('mode').value,'grok');
assert.equal(grokDocument.documentElement.dataset.mode,'grok');
assert.match(grokDocument.getElementById('prompt').value,/本小姐/);
assert.match(grokDocument.getElementById('voicePortrait').src,/characters\/grok\.jpg/);
assert.equal(grokDocument.getElementById('voiceCaption').textContent,'金发大小姐');
const element=id=>document.getElementById(id);
const specs=ctx.modeSpecs();
assert.equal(element('browserConsent').hidden,false);
const source=element('directionIn').textContent;
assert.equal(source,'我很喜欢你。');
const firstSample={
 dragon:/我很喜欢你，.*你是否喜欢我/,
 fish:/我很喜欢你。这五个字/,
 cat:/本喵极其喜欢你，像猫咪.*又像星星.*喵。$/,
 grok:/本小姐很喜欢你。.*才、才不说第二遍/
};
for(const button of voices){
 button.onclick();
 assert.equal(element('mode').value,button.dataset.voice);
 assert.equal(element('directionIn').textContent,source);
 assert.equal(button['aria-pressed'],'true');
 assert.equal(voices.filter(b=>b['aria-pressed']==='true').length,1);
 assert.equal(element('raw').value,'');
 assert.match(element('directionOut').textContent,firstSample[button.dataset.voice]);
}
element('nextExample').onclick();
assert.notEqual(element('directionIn').textContent,source);
voices[0].onclick();
assert.match(element('directionIn').textContent,/帮我/);
const degreeCases=JSON.parse(fs.readFileSync(__dirname+'/cat_degree_cases.json','utf8'));
for(const [draft,expected] of degreeCases){
 assert.equal(ctx.catDegree(draft,specs.cat.degree),expected);
 assert.equal(ctx.catDegree(expected,specs.cat.degree),expected);
}
element('key').value='fake-key';
element('model').value='same-model';
element('prompt').value='edited dragon';
element('mode').value='fish';
element('mode').onchange();
assert.equal(element('prompt').value,specs.fish.prompt);
assert.equal(element('dragonControls').style.display,'none');
assert.equal(element('model').value,'same-model');
assert.equal(element('key').value,'fake-key');
element('prompt').value='edited fish';
element('preset').value='gemini';
element('preset').onchange();
assert.equal(element('mode').value,'fish');
assert.equal(element('prompt').value,'edited fish');
assert.equal(element('key').value,'');
element('mode').value='dragon';
element('mode').onchange();
assert.equal(element('prompt').value,'edited dragon');
element('resetPrompt').onclick();
assert.equal(element('prompt').value,specs.dragon.prompt);
element('mode').value='fish';
element('mode').onchange();
assert.equal(element('prompt').value,'edited fish');
element('mode').value='grok';
element('mode').onchange();
assert.equal(element('prompt').value,specs.grok.prompt);
assert.match(element('run').textContent,/Grok/);
assert.match(specs.grok.generate,/本小姐/);
assert.match(specs.grok.generate,/你说「我让你」/);
assert.match(specs.grok.review,/本小姐来帮你/);
assert.match(specs.grok.prompt,/同一发言视角/);
for (const name of Object.keys(specs)) assert.match(specs[name].prompt,/你说「我让你」/);
const c={base:'https://example.test/v1',model:'mock-model',key:'test-key',limit:4096,role:'system',tokenField:'max_tokens'};
const cases=[['chat','/chat/completions',{choices:[{message:{content:'chat'},finish_reason:'stop'}]}],['responses','/responses',{status:'completed',output:[{type:'message',content:[{type:'output_text',text:'responses'}]}]}],['anthropic','/messages',{content:[{type:'text',text:'anthropic'}],stop_reason:'end_turn'}],['gemini','/models/mock-model:generateContent',{candidates:[{content:{parts:[{thought:true,text:'hidden'},{text:'gemini'}]},finishReason:'STOP'}]}]];
(async()=>{for(const [p,path,response] of cases){const r=ctx.apiRequest({...c,provider:p},'SYSTEM','USER');assert.equal(r.url,c.base+path);assert.ok(JSON.stringify(r.body).includes('SYSTEM'));assert.ok(JSON.stringify(r.body).includes('USER'));assert.equal(ctx.parseAPI(p,response).text,p);}
for(const mode of Object.keys(specs)){
 for(const [provider] of cases){
  const calls=[];
  const out=await ctx.browserConvert({mode,raw:'我可能明天不去了。',audit:true,config:{...c,provider}},async(cfg,prompt,user)=>{
   calls.push({prompt,data:JSON.parse(user.split('\n')[1])});
   const request=ctx.apiRequest(cfg,prompt,user);
   assert.ok(JSON.stringify(request.body).includes(JSON.stringify(prompt).slice(1,-1)));
   return {text:'模拟结果',usage:{},warning:''};
  });
  assert.equal(out.reviewed,true);
  assert.equal(calls.length,2);
  const [first,second]=calls;
  assert.equal(first.prompt,specs[mode].prompt.trim());
  assert.equal(second.prompt,first.prompt+'\n\n'+specs[mode].review);
  assert.equal(first.data.mode,mode);
  assert.equal(first.data.source_text,'我可能明天不去了。');
  assert.equal('style' in first.data,mode==='dragon');
  assert.equal(second.data.draft,'模拟结果');
  delete second.data.draft;
  assert.deepEqual(first.data,second.data);
 }
}
for(const mode of Object.keys(specs)){
 for(const [audit,fail] of [[false,false],[true,false],[true,true]]){
  let calls=0;
  const result=await ctx.browserConvert({mode,raw:'很香的菜',audit,config:c},async (cfg,prompt,user)=>{
   const data=JSON.parse(user.split('\n')[1]);
   assert.equal(data.source_text,'很香的菜');
   if(++calls===1)return {text:'很香的菜'};
   assert.equal(data.draft,'很香的菜');
   if(fail)throw Error('mock timeout');
   return {text:'非常香的菜喵。'};
  });
  assert.equal(calls,audit?2:1);
  assert.equal(result.reviewed,audit&&!fail);
  assert.equal(Boolean(result.warning),fail);
  const draft=audit&&!fail?'非常香的菜喵。':'很香的菜';
  assert.equal(result.text,mode==='cat'?draft.replace(/非常|很/,'极其'):draft);
 }
}
console.log('PASS: character samples, cat degree rules, fallback and mode isolation');
await assert.rejects(ctx.browserConvert({mode:'constructor'}),/未知转换风格/);
const d={raw:'按钮改蓝色',prompt:'SYSTEM',style:'engineering',level:5,recursive:true,audit:true,config:c};let n=0;const r=await ctx.browserConvert(d,async(c,s,u)=>{n++;assert.ok(u.includes(d.raw));if(n===1){assert.ok(u.includes('融合表达核心命题'));assert.ok(u.includes('禁止先独立复述人话'));}if(n===2){assert.ok(u.includes('初稿'));assert.ok(s.includes('双向语义保真审校'));assert.ok(s.includes('逐项提取原文命题'));assert.ok(s.includes('新增断言'));assert.ok(s.includes('整体重写'));assert.ok(s.includes('脱离原意的防御段落'));}return{text:n===1?'初稿':'审校结果',usage:{},warning:''}});assert.equal(r.text,'审校结果');assert.equal(r.reviewed,true);assert.equal(n,2);
n=0;const fallback=await ctx.browserConvert(d,async()=>{if(++n===2)throw Error('mock');return {text:'初稿',usage:{},warning:''}});assert.equal(fallback.text,'初稿');assert.equal(fallback.reviewed,false);assert.match(fallback.warning,/未完成/);console.log('PASS: four protocol adapters, two-pass review, fallback');})().catch(e=>{console.error(e);process.exit(1)});
