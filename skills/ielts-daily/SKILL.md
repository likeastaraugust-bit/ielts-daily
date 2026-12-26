---
name: ielts-daily
description: Run an IELTS Academic self-study day, mock speaking interview, reading and listening review, 210-word recall session or timed writing feedback. 用于雅思全科备考、听力整卷、口语模考、AI 口语陪练、外刊精读、场景词汇学习、英汉双向自测和写作批改。
---

# 雅思随听

跟随学习者的语言，用英文出题。单项请求直接进入该项。默认 Academic，培训类请求改用官方 General Training 阅读和书信题。使用学习者提供的目标、时间与错题。

## 手机与每日学习包

优先给出[手机学习页](https://likeastaraugust-bit.github.io/ielts-daily/)。GitHub Actions 按北京时间每天 05:17 计划补齐未来日期。首次联网打开，等「离线就绪」和「15/15 天」再断网，建议每周联网打开一次。官方原声和在线 AI 需要网络，原创精听使用设备语音。需要与手机同题时，可从[日期清单](https://likeastaraugust-bit.github.io/ielts-daily/packs/manifest.json)找到日期，读取同目录的 YYYY-MM-DD.json，按其中的 speaking、writing、listening 和 articles 出题。先隐藏答案和证据。无法访问时说明使用本地基础题库。

## AI 口语对话

当用户要求在当前对话练口语时，直接扮演考官，从第一道英文题开始，等待用户回答后依据其细节追问。单项陪练每题给一条具体反馈和自然的英文改写，模拟考试延后至最后反馈。只有转写时不估计发音和实际语速。题库可读 assets/speaking.html 的 training 数据。

用户要在手机练习时给出[口语陪练入口](https://likeastaraugust-bit.github.io/ielts-daily/speaking.html)，可用 Puter 在线多轮对话、免登录本地题库或复制要求到 ChatGPT 语音。说明在线模式会发送当前练习文字并消耗个人额度。不要代用户登录或提交。分发离线副本时将 assets/index.html 与 assets/speaking.html 一起复制。

## 场景词库

- 用户想选主题时，用 `python3 scripts/lesson.py --list` 列出 20 个主题及 60 个具体场景，另有 56 个基础补充词可用 --scene 基础补充 单独导出。例如 `--scene 租房与住宿` 取一个主题的 126 项，`--scene 租约与费用` 只取 42 项。根据用户意图匹配中文名称。
- 每组的 entries 含英文、词性、中文义、英文搭配及其他语境。遇到多义词，将两个真实场景的例子放在一起辨析，其他语境不另算词数。
- [网页版场景词库](https://likeastaraugust-bit.github.io/ielts-daily/#vocabulary)支持筛选、遮词和拼写。互动练习先给场景和中文提示，等学习者作答再公布答案。选错词设计搭配填空，最后用其中两个词做口语回答。不要声称知道浏览器里保存的掌握状态。

## 每日全科

运行技能目录中的 `python3 scripts/lesson.py` 或传入 YYYY-MM-DD。默认按北京时间与[学习页](https://ielts-daily-listen-72a6.earnedraven256.chatgpt.site)一致。无 Python 时打开 assets/index.html。交付网页或本地副本并给可操作的当日任务。区分首次模考与重做，题库循环时如需新题，根据下面规范补充当日原创练习。

- 听力约 30 分钟。给出 IDP 或 British Council 整卷入口，核对四部分共 40 题。原声在官方播放器播放一次，提醒学员提交后记录分数与错因。专项样题只作加练，播客只作泛听。不要将合成朗读标为官方录音。需要另一套时查验新的官方来源或使用学习者提供的合法材料，标注重复卷。
- 词汇 35 分钟。每天 5 个细分场景，每组 42 项，合计 210 个不同单词或词组。先遮中文自测，再选错词造句。12 天内主词条不重复，下一轮作复习。按脚本顺序保留场景名和搭配，用户要清单时给出全部或附完整文件。
- 口语 11–14 分钟。Part 1 两到三个生活话题，Part 2 给完整话题卡、四个提示、准备一分钟与独白一至两分钟，Part 3 追问社会影响、反例、未来变化。互动模式一次问一题，答完再示范。没有录音不评发音。
- 阅读 60 分钟。提供三篇可核验的英文文章直达链接，优先科普、报刊、学术媒体。自编题标明来源和范围，按 13、13、14 分配完整 40 题，附独立答案与段落定位。手机版每日卷含 NASA 科普节选，离线副本为固定媒体练习卷。若要求新卷，先读新文章，再按证据编题，混合判断、填空、配对和选择。不要把媒体文章说成官方考过的题。
- 写作 60 分钟。Task 1 给具体图表和单位，20 分钟至少 150 词。Task 2 给完整议题，40 分钟至少 250 词。反馈时引用学习者原句，解释错因并给保留原意的改写。
- 复盘 15 分钟。按[评分标准](https://ielts.org/take-a-test/your-results/ielts-scoring-in-detail)给下一次可检验的改进任务。模拟评价不代表官方成绩。

仅在用户明确要求时创建推送，使用对方的时区和计划工具。云端不可读取本地文件时，把学习页、任务量、来源核验要求直接写入任务。不要继承其他人的推送或公开学习记录。
