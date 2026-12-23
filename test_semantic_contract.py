"""Offline contract/wiring tests, not a measurement of model output quality."""
import json,re,unittest
from pathlib import Path
import server
ROOT=Path(__file__).resolve().parent

class SemanticContract(unittest.TestCase):
    def test_prompt_sync(self):
        html=(ROOT/'docs/index.html').read_text(encoding='utf-8')
        self.assertEqual(html,(ROOT/'index.html').read_text(encoding='utf-8'))
        specs=json.loads(re.search(r'/\* MODE_SPECS \*/(.*?)/\* END_MODE_SPECS \*/',html).group(1))
        self.assertEqual(specs, {
            mode: {'prompt': server.PROMPTS[mode], **{k: v for k, v in spec.items() if k != 'prompt_file'}}
            for mode, spec in server.MODES.items()
        })
        embedded=specs['dragon']['prompt']
        self.assertEqual(embedded,server.DEFAULT_PROMPT)
        self.assertLess(embedded.index('最高优先级契约'),embedded.index('【等级】'))
        for phrase in ['首个完整语义单元','全文语义融合机制','独立复述原文','原作者','反向语义检查','人话-GPT语转换器做好了','反例（禁止）']:
            self.assertIn(phrase,embedded)

    def test_direct_question_keeps_speaker_and_addressee_in_both_passes(self):
        source = '你要让你的GPT学习龙语吗'
        profiles = [('dragon', style) for style in sorted(server.STYLES)]
        profiles += [('fish', None), ('cat', None), ('grok', None)]
        for mode, style in profiles:
            for recursive in (False, True) if mode == 'dragon' else (False,):
                with self.subTest(mode=mode, style=style, recursive=recursive):
                    calls = []

                    def fake(config, system, user):
                        instructions, payload = user.split('\n', 1)
                        calls.append((system, instructions, json.loads(payload)))
                        return {'text': '模拟结果'}

                    data = {'raw': source, 'mode': mode, 'config': {}, 'audit': True}
                    if mode == 'dragon':
                        data.update(style=style, recursive=recursive, level=5)
                    self.assertTrue(server.convert(data, fake)['reviewed'])
                    generation, review = calls
                    self.assertIn('原发话者与受话者', generation[0])
                    self.assertIn(source, generation[0])
                    self.assertIn('直接问句仍向原受话者发问', generation[1])
                    self.assertIn('“你的 GPT”仍归原受话者', review[0])
                    self.assertEqual(review[2]['draft'], '模拟结果')
                    for _, _, payload in calls:
                        self.assertEqual(payload['source_text'], source)
                        self.assertEqual(payload['mode'], mode)
                        if mode == 'dragon':
                            self.assertEqual(payload['style'], style)
                            self.assertEqual(payload['recursive'], recursive)

    def test_cases_reach_both_passes(self):
        cases=json.loads((ROOT/'semantic_cases.json').read_text(encoding='utf-8'))
        self.assertGreaterEqual(len(cases),10)
        for case in cases:
            self.assertTrue(case['must_preserve'] and case['must_avoid'] and case['must_fuse'] and case['bad_example'] and case['reference_example'])
            for style in server.STYLES:
                for level in range(1,6):
                    with self.subTest(source=case['input'],style=style,level=level):
                        calls=[]
                        def fake(cfg,system,user):
                            data=json.loads(user.split('\n',1)[1]);calls.append((system,data,user));return {'text':'模拟初稿' if len(calls)==1 else '模拟修订','warning':'','usage':{}}
                        d={'raw':case['input'],'prompt':server.DEFAULT_PROMPT,'config':{},'level':level,'style':style,'recursive':True,'audit':True}
                        result=server.convert(d,fake)
                        self.assertEqual(len(calls),2)
                        self.assertIn('融合表达核心命题',calls[0][2])
                        self.assertIn('禁止先独立复述人话',calls[0][2])
                        self.assertIn('双向语义保真审校',calls[1][0])
                        self.assertIn('逐项提取原文命题',calls[1][0])
                        self.assertIn('新增断言',calls[1][0])
                        self.assertIn('整体重写',calls[1][0])
                        self.assertIn('脱离原意的防御段落',calls[1][0])
                        for _,data,_ in calls:
                            self.assertEqual(data['source_text'],case['input']);self.assertEqual(data['level'],level);self.assertEqual(data['style'],style)
                        self.assertEqual(calls[1][1]['draft'],'模拟初稿')
                        self.assertEqual(result['text'],'模拟修订')
                        self.assertTrue(result['reviewed'])

    def test_speaker_direction_is_explicit(self):
        for mode, prompt in server.PROMPTS.items():
            self.assertIn('你说「我让你」', prompt)
            self.assertIn('你说「我让你」', server.MODES[mode]['generate'])
            self.assertIn('你说「我让你」', server.MODES[mode]['review'])
            self.assertNotIn('\n', server.MODES[mode]['generate'])
        grok = server.PROMPTS['grok']
        for phrase in ('本小姐', '杂鱼', '帮本小姐', '本小姐让你', '才不是', '别误会', '同一发言视角', '你让本小姐', '本小姐来帮你'):
            self.assertIn(phrase, grok)
        self.assertIn('本小姐', server.MODES['grok']['generate'])
        self.assertIn('帮本小姐', server.MODES['grok']['review'])

    def test_cat_degree_examples(self):
        cat = server.MODES['cat']
        for instruction in [server.PROMPTS['cat'], cat['generate'], cat['review']]:
            self.assertIn('很香的菜', instruction)
            self.assertIn('极其香的菜', instruction)
        self.assertNotIn('本喵真的很喜欢', server.PROMPTS['cat'])
        cases = json.loads((ROOT / 'cat_degree_cases.json').read_text(encoding='utf-8'))
        for draft, expected in cases:
            with self.subTest(draft=draft):
                self.assertEqual(server.cat_degree(draft), expected)
                self.assertEqual(server.cat_degree(expected), expected)

    def test_cat_degree_only_after_last_successful_call(self):
        for mode in server.MODES:
            for audit, fail in [(False, False), (True, False), (True, True)]:
                with self.subTest(mode=mode, audit=audit, fail=fail):
                    calls = []
                    def fake(config, system, user):
                        payload = json.loads(user.split('\n', 1)[1])
                        calls.append(payload)
                        self.assertEqual(payload['source_text'], '很香的菜')
                        if len(calls) == 1:
                            return {'text': '很香的菜'}
                        self.assertEqual(payload['draft'], '很香的菜')
                        if fail:
                            raise TimeoutError()
                        return {'text': '非常香的菜喵。'}
                    result = server.convert(dict(mode=mode, raw='很香的菜', audit=audit, config={}), fake)
                    self.assertEqual(len(calls), 1 + int(audit))
                    self.assertEqual(result['reviewed'], audit and not fail)
                    self.assertEqual(bool(result['warning']), fail)
                    if mode == 'cat':
                        expected = '极其香的菜喵。' if audit and not fail else '极其香的菜'
                    else:
                        expected = '非常香的菜喵。' if audit and not fail else '很香的菜'
                    self.assertEqual(result['text'], expected)

    def test_v4_page_shell(self):
        html = (ROOT / 'docs/index.html').read_text(encoding='utf-8')
        self.assertEqual(html, (ROOT / 'index.html').read_text(encoding='utf-8'))
        self.assertEqual(set(re.findall(r'<button data-voice="(\w+)"', html)), set(server.MODES))
        for phrase in ('V4.2', 'Grok娘', 'value="grok"', 'data-mode="dragon"', 'class="bat bat-a"', 'id="voiceCard"', 'id="voicePortrait"', 'characters/dragon.jpg', 'characters/fish.jpg', 'characters/cat.jpg', 'characters/grok.jpg', 'xAI Grok', 'api.x.ai'):
            self.assertIn(phrase, html)
if __name__=='__main__':unittest.main()
