# DragonLang Engine V4.1 · 同一视角

在转换区选择 **龙语 GPT、鱼八股、极其猫或 Grok娘**，在模型连接区选择 API 协议与模型。两项设置独立，四种协议均可使用四种风格。默认选择龙语 GPT，保留五种龙语流派、防御等级和递归开关。项目无需第三方运行依赖。

| 风格 | 默认写法 |
|---|---|
| 龙语 GPT | 将原命题与相关限定、双向对冲和最小反例织在一起 |
| 鱼八股 | 从单字硬切、认错官腔、总结拔高、穿帮自述、口癖复读和固定句式中选用贴合原意的套路 |
| 极其猫 | “本喵”自称、句尾接“喵”、多个贴题比喻，轻松语境里善于具体夸赞 |
| Grok娘 | “本小姐”自称，短句、先刺后答、傲娇收尾；“杂鱼”只是称呼，动作方向不变 |

“鱼八股”来自网友整理的说话套路清单，用来辨认蓝色大肥鱼一类 DeepSeek 拟人账号发言里的 AI 痕迹。V3.1 从清单中取材做风格模仿。[鱼八股社区样本](https://github.com/Nozzi2455/fishtalk)

“极其猫”是中文圈对 Gemini 的二创昵称，也常见“彩虹猫娘”的叫法。“极其猫”把口癖“极其”（jí qí）接上“猫”，与“机器猫”（jī qì māo）近谐，声调不同，最早出处未明。社区模仿文本常以华丽长句、宏大比喻和排比逐层加码，末尾突然卡在反复的“极其”上。连发“极其”是可选的夸张收尾。[极其猫社区词条](https://cnmeme.wiki/entry/%E6%9E%81%E5%85%B6%E7%8C%AB)

极其猫默认沿用原作者的人称与语法角色，例如“帮我”改为“帮本喵”；“喵”直接接在句末标点前。适合时用多个比喻展开同一重点，轻松语境可把原文已有的认可或赞赏说得更具体，严肃语境则收敛修辞。

“Grok娘”是中文社区给 Grok 的二创形象，也叫小 G 娘、xAI 娘。页面采用的画像是金发双马尾、蓝眼、小王冠、黑金哥特长裙配红里、蝙蝠发饰，以及一把 X 形巨斧。说话是大小姐的架子、短句挑衅，先把事情损一遍再认真说完，最后用“才不是”“别误会”撇清。这是社区约定，不是官方人设。转换时只换原发话者的口气：原文的“我”落到“本小姐”上，“我让你”仍是本小姐让对方，不能写成“你说「我让你」”，也不能把“我”和“你”对调。“帮我”改成“帮本小姐”，不改成“本小姐来帮你”。没写主语的完成声明保持施事未明。中二狠话和直球调戏只在原文已经有厌烦、拒绝或亲近玩笑时轻轻带过，不往通知和任务里加道具、自我介绍或新的威胁。

四种风格都是 DragonLang 可编辑的社区风格设计。切换风格时，页面换成对应的社区画像和配色：龙语 GPT 是白发龙娘与银白浅紫，鱼八股是蓝发鲸女仆与海军蓝金边，极其猫是星彩猫娘与蓝紫渐变，Grok娘是黑金红里。画像只作展示，不进入转换文本。供应商预设里增加了 xAI，基址为 `https://api.x.ai/v1`，协议用 Chat Completions，模型预填 `grok-4.7`，以控制台当前模型 ID 为准。风格和模型彼此独立，用其他模型也可以转成 Grok 腔。

## 全文语义融合与审校

四种风格都从首个完整语义单元开始表达原意，并保留全文的命题、原作者视角、情绪、确定程度和交际目的。龙语延续 V2.3 的针对性限定；鱼八股以原文已有关系展开，极其猫以原文已有重点展开，Grok娘把原命题嵌进短句和傲娇收尾。可选审校从原文逐项查遗漏、从草稿反查新增断言，同时按所选风格检查全文融合。开启审校额外调用一次，失败时保留初稿并提示。

V4 继续守住发话者、受话者、施事和归属，并写明一个具体禁例：输入“我让你”时，输出仍是原发话者在让原受话者，禁止包成“你说「我让你」”，也禁止把“我”和“你”对调。四种风格的直接问句都继续由原发话者问原受话者，“你的 GPT”仍指受话者的 GPT。龙语的五种流派与递归防御都适用这条规则，二次审校也会检查发话方向。

根目录与 docs 下的 HTML 保持一致。现有仓库若已配置 Pages Actions，请保留原有工作流及发布配置，不必重新配置。

## 双击启动（推荐长期 API 密钥使用本地模式）

解压 ZIP，安装 Python 3.9+（如果尚未安装）。
- macOS：双击 `启动龙语转换机.command`。若系统拦截，使用 Finder 右键打开；若解压器丢失执行权限，运行 `chmod +x 启动龙语转换机.command` 一次。
- Windows：双击 `Start DragonLang.bat`（Windows 英文文件名避免批处理编码问题）。
- Linux：执行 `./启动龙语转换机.sh`，桌面文件管理器支持执行脚本时也可双击。
- 通用备选：`python3 server.py`（Windows `py -3 server.py`）。

本地后端让操作系统分配空闲端口并自动打开浏览器。也可指定 `--port 8765`，若已占用则自动换端口。关闭启动窗口或 Ctrl+C 停止服务。终端显示真实访问地址。服务仅监听 127.0.0.1，不开放 CORS。

## 不装 Python / GitHub Pages

双击 `docs/index.html` 可打开独立静态网页（系统提示词已内置）。模型请求仍需要可访问的 API；file:// 来源的 CORS 限制可能更严格。

将项目内容上传至 GitHub 新仓库（例如 dragonlang），在 Settings → Pages → Build and deployment 选择 Deploy from a branch，选 main 和 /docs，保存。GitHub Pages 发布后使用其显示的 Visit site 链接。无需 Actions 或构建。只有 docs 会作为网站发布；不要上传密钥。GitHub Pages 网站通常公开，先确认你愿意公开代码和提示词。

静态网页没有 Python 后端。只有允许浏览器跨域访问的可信 API/网关才可直连；推荐由网关保管长期供应商密钥，网页只使用短期受限访问凭据或无需密钥的受信任本地服务。**不要把长期生产 API Key 放进网页或仓库。** 如果供应商不支持 CORS，或浏览器阻止从 HTTPS 页面访问本地 HTTP，使用本地启动器。不要通过关闭浏览器安全策略或公开无鉴权代理解决问题。项目不内置公共代理，不发送数据给第三方中转。静态模式请求只发往用户填写的端点。

官方部署文档：https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site

## API 配置

| 协议 | Base URL 示例 | 自动追加 |
|---|---|---|
| Chat Completions | https://api.openai.com/v1 | /chat/completions |
| Responses | https://api.openai.com/v1 | /responses |
| Anthropic Messages | https://api.anthropic.com/v1 | /messages |
| Gemini generateContent | https://generativelanguage.googleapis.com/v1beta | /models/{model}:generateContent |
| Ollama Chat 兼容 | http://127.0.0.1:11434/v1 | /chat/completions |
| xAI Grok（预设） | https://api.x.ai/v1 | /chat/completions |

实际模型 ID、协议、限制字段及 CORS 策略由供应商决定。API Key 不主动写入磁盘或浏览器存储；静态模式凭据仍可被浏览器脚本、扩展或调试器访问。本地模式通过受同源和会话令牌保护的本地后端发送请求。模型调用可能收费；二次审校额外调用一次，失败会保留初稿。

## 系统提示词

默认提示词分别在 `system_prompt.txt`、`system_prompt_fish.txt`、`system_prompt_cat.txt` 和 `system_prompt_grok.txt`。网页按风格加载默认值，可编辑、复制、导出或恢复；切换时保留当前页面内各自的编辑，刷新后恢复默认。维护者修改默认提示词或 `modes.json` 后，运行 `python3 sync_prompts.py` 同步两份独立 HTML。工程龙语只生成文字。所有转换均通过所选 API 执行。

本地 `POST /api/convert` 接受 `mode`（`dragon`、`fish`、`cat`、`grok`），省略时使用龙语 GPT。传入 `prompt` 可覆盖当前风格的默认提示词。`GET /api/prompt?mode=grok` 可读取指定风格的默认提示词，省略参数时返回龙语提示词。

## 测试

运行 `python3 -m unittest -v` 和 `node test_browser.js`。两套模拟测试均覆盖四种风格与四种 API 协议的组合及二次审校，并检查“我让你”不会被写成引语旁白。Python 还检查本地 HTTP 接口与双入口提示词同步，JS 检查切换风格、供应商和恢复提示词。

`semantic_cases.json` 可用于真实模型的人工验收。对四种风格都检查首句与全文融合、命题完整、原作者视角和言语行为，以及有无新增事实。`must_fuse`、`bad_example` 和 `reference_example` 中的龙语写法主要用于龙语验收。参考文本为示意，模拟测试只验证请求、提示词与审校流程。
