# 雅思随听 · IELTS Daily

[安装手机网页版](https://likeastaraugust-bit.github.io/ielts-daily/) · [打开原版学习页](https://ielts-daily-listen-72a6.earnedraven256.chatgpt.site) · [下载项目 ZIP](https://github.com/likeastaraugust-bit/ielts-daily/archive/refs/heads/main.zip)

面向在职自学者的雅思学术类练习页与 Codex Skill。可直接使用网页，也可以下载 ZIP 并在浏览器中打开 `skills/ielts-daily/assets/index.html`。无需安装依赖。联网访问第三方原文与音频，部分网站可能要求登录或订阅。进度和作答保存在当前浏览器，清除浏览器数据会丢失记录。

## 手机使用

[下载离线学习手册 EPUB](https://likeastaraugust-bit.github.io/ielts-daily/ielts-daily.epub) · [备用下载](https://github.com/likeastaraugust-bit/ielts-daily/raw/refs/heads/main/docs/ielts-daily.epub)

用 Safari 或 Chrome 打开[雅思随听手机版](https://likeastaraugust-bit.github.io/ielts-daily/)，轻点「添加到桌面」查看操作说明。iPhone 可以在 Safari 的共享菜单中添加到主屏幕，安卓可以在 Chrome 菜单中添加或安装。

首次从桌面图标打开时请保持联网。看到「离线就绪」和「15/15 天」后，今天及未来 14 天的学习包已下载到这个浏览器。点开首页日期卡片，可查看逐日状态和手动同步。切换设备或使用其他浏览器须重新下载。浏览器清除数据或回收存储空间会导致已下载内容和个人记录丢失。

- 断网后按北京时间换题。已下载的英文节选、精读题与原句定位、精听文稿、口语题与本地跟练、写作、词表、自测和笔记可用。超过已缓存日期可用内置基础题库。
- 官方听力原声、在线 AI、查词与站外全文需联网。精听加练由设备朗读，离线播放需本机英语语音。建议首次下载后用飞行模式重开一次，测试自己的设备。
- 联网打开、从后台返回或恢复连接时，页面会检查更新并补齐缺失日期。手机关闭网页期间不保证后台下载。建议每周联网打开一次。个人作答保存在本机，不上传至 GitHub。使用在线口语服务的说明见下方。

## 每日更新如何运行

[GitHub Actions 工作流与最近记录](https://github.com/likeastaraugust-bit/ielts-daily/actions/workflows/daily.yml)计划在北京时间每天 05:17 运行，实际开始时间受排队影响。无需电脑开机、Codex 在线或单独配置模型密钥。仓库更新和手动运行也可触发。手机通知与这项定时发布相互独立。

1. 读取已发布日期，保留原题。常规每天追加一套，补齐到第 15 天，给凌晨和排队多留一天。发布目录保留近 14 天旧题方便回顾。
2. 从 [NASA 公开新闻订阅](https://www.nasa.gov/feed/) 筛选科学报道。新素材不足时从历史报道和备用节选补充。每套 3 篇，附署名、原文链接和 40 道自动编制的精读题。文章可能早于练习日期。文字节选仅供教育使用，见 [NASA 使用说明](https://www.nasa.gov/nasa-brand-center/images-and-media/)。本项目独立制作。
3. 按日期组合原创听力精听脚本和 40 题、口语三部分及写作双任务。题型模板和主题会复现。每天另有 5 个场景共 210 个词条，并从当日文章提取词库例句。合成语音与自动编题只供练习，正式模考使用官方入口。
4. 运行自动测试并验证学习包，写入 docs/packs 和清单，再将 docs 部署到 GitHub Pages。生成或测试失败时保留上一次成功发布的网页。客户端按清单校验新包，下载失败保留旧包。已安装的旧版本首次联网后可能需要关闭再打开。

两周滚动更新适用于 GitHub Pages 手机版。原版学习页、下载的 Skill 自带 HTML 和 EPUB 为静态备用内容。

手机网页托管在本仓库的 docs 目录，部署新版本时同步更新 docs/index.html 和 docs/sw.js 的 VERSION。

## [AI 口语陪练](https://likeastaraugust-bit.github.io/ielts-daily/speaking.html)

选一个话题后可单练 Part 1、Part 2、Part 3，或三部分连练。每次听一题，用英语作答，核对文字再提交。单练逐题反馈，连练结束后集中复盘。题目为原创模拟题。

- **在线 AI**　点「启用 Puter 在线陪练」后才加载第三方 SDK。登录 Puter 并提交后，当前练习的题目和对话文字会发给 Puter 和模型提供方，使用个人 AI 额度，可能产生费用。默认使用 GPT-4.1 mini。无需在网页里填写 API 密钥。
- **本地跟练**　无需登录，可用每日题包和基础题库，提供规则提示。题目和打字练习可离线使用。
- **ChatGPT 语音**　展开「用 ChatGPT 语音陪练」，复制所选话题的练习要求，发到自己的 ChatGPT 对话，打开语音。需自行切换应用。

读题和听写由浏览器提供，可能需要网络。听写可能由设备的语音识别服务处理音频，页面不保存录音。识别有误时可修改或使用键盘。文字反馈不用于评判发音。结束后可选择保存文字至本机「复盘」。离线使用 Skill 时请将 assets/index.html 和 assets/speaking.html 放在同一目录。

## 每天怎么练

| 时段 | 任务 |
| --- | --- |
| 早晨 | [IDP 整卷](https://ielts.idp.com/about/ielts-familiarisation-tests) 或 [British Council 模考](https://takeielts.britishcouncil.org/prepare/ielts-free-practice-mock-tests/ielts-familiarisation-test)，在官方播放器做四部分 40 题，回到网页记录分数 |
| 通勤及午休 | 每天 5 个场景 × 42 个词条，遮词回想或拼写自测 |
| 晚间 | 口语三部分、学术阅读 60 分钟、图表与议论文 60 分钟 |
| 睡前 | 复盘定位错误和拼写，重做错题 |

基础题库包含 8 组官方听力专项入口、10 组口语写作主题和一套 40 题媒体阅读自测。固定材料会重复，建议区分初测和重做分数。媒体阅读使用 National Geographic、Smithsonian 和 NASA Science 原文链接，自编题与模拟数据仅供训练。项目独立制作，未收录第三方录音或付费题库，与 IELTS 官方和雅思哥无隶属关系。

## [场景词库](https://likeastaraugust-bit.github.io/ielts-daily/#vocabulary)

2,520 个不同的英文词条，分成 20 个主题、60 个场景。每天 210 个单词和词组，每 12 天循环一次。另有 56 个旧版基础词可在「基础加练」中按场景复习，不占当日名额。按北京时间切换日期，同一天网页与脚本选取相同的词条。学习进度在浏览器本地保存。

- **按场景学**　打开「词库」，选择「租房与住宿」后，可单独练看房与房型、租约与费用、家具与报修。
- **查搭配**　英文、中文和搭配都能搜。例词 contract 放在租约、求职和物理语境中，分别比较 renew a contract、sign a contract 和 materials contract as they cool。
- **拼写复习**　点开一组，选择遮中文、遮英文或拼写自测。每次最多出 10 题，优先抽取未标记掌握的词，拼错的自动加入生词本。按本词库拼写判定，其他正确变体也可能被标成错词。

主题编排参考 [Pauline Cullen《Cambridge Vocabulary for IELTS》出版社目录](https://assets.cambridge.org/97805217/09767/toc/9780521709767_toc.pdf)。中英文词条与例子由本项目独立整理，词性和释义只标当前语境。

## 安装 Skill

在 Codex 中发送以下请求。

> 请用 $skill-installer 安装 https://github.com/likeastaraugust-bit/ielts-daily/tree/main/skills/ielts-daily

也可将解压后的 `skills/ielts-daily` 目录复制到 `~/.codex/skills/`，重启 Codex 后试试以下指令。

- `$ielts-daily 开始口语全真模拟，一次问一题，最后再点评。`
- `$ielts-daily 用三篇新的英文媒体文章出一套40题阅读，答案放最后。`
- `$ielts-daily 我今天听力做错了第12、18题，请根据我发的原文分析干扰项。`

### 导出词表

在仓库根目录运行下面的命令，分别查看目录、导出整个主题和单个场景。脚本从网页读取数据，无需联网。每日 JSON 的 vocabulary 字段按场景分组，每组包含 chapter、scene 和 entries。主词按英文词头去重，其他用法记录在 other_contexts。

```sh
python3 skills/ielts-daily/scripts/lesson.py --list
python3 skills/ielts-daily/scripts/lesson.py --scene 租房与住宿
python3 skills/ielts-daily/scripts/lesson.py --scene 租约与费用
```

安装不会自动创建推送。支持定时任务的客户端可另行要求每日推送并指定时区。命令行用户可从仓库根目录运行 `python3 skills/ielts-daily/scripts/lesson.py 2027-01-05` 导出指定日期词表和学习链接。需要 Python 3.8 或以上版本。
