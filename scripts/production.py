"""Original, deterministic IELTS Academic speaking and writing exercises."""
from datetime import date
from random import Random

_RECORDS = """
公共交通|How do you get around your neighbourhood?|I usually cycle to the shops because there is a quiet path behind my flat. On rainy days I take a bus instead, although it can be crowded by the time it reaches my stop.|a journey on public transport that you enjoyed|a bus route 公交线路,change trains 换乘火车,within walking distance 步行可达
What makes a bus service attractive to commuters?|How would free travel affect the way cities develop?|cities should make public transport free for everyone|improving service frequency is a better use of public money|used a bus or train|票价下降能否弥补偏远地区班次不足？
图书馆|Where do you usually go to read?|I like the window seats at our local library. There is a small garden outside, so I can rest my eyes every few pages. I normally go there on Saturday mornings.|a quiet place where you like to read|borrow a novel 借小说,a quiet corner 安静的角落,access to books 获取书籍的机会
Why do people still visit libraries when books are available online?|What other services could a public library provide?|libraries should spend more on electronic resources|maintaining physical collections should come first|visited a public library|考虑没有电子设备的读者和实体书存放成本。
家庭烹饪|What do you like to cook at home?|I often make vegetable soup on Sunday evenings. I can use whatever is left in the fridge, and I usually freeze a few portions so I have something ready after a long day at work.|a meal you learnt to prepare|cook from scratch 从头开始做饭,freeze a portion 冷冻一份,use up leftovers 吃完剩菜
Why do some young adults struggle to cook for themselves?|How have prepared meals affected family routines?|schools should teach all children basic cooking skills|families should be responsible for teaching children to cook|cooked a meal from scratch|比较家庭示范和学校课程的覆盖面。
运动锻炼|What do you do to stay active?|I go swimming before work twice a week. It took me a while to get used to the early start, but now I find that I can concentrate much better afterwards.|a physical activity you have tried|keep fit 保持健康,take up swimming 开始游泳,build stamina 增强耐力
Why do people sometimes give up exercise after a few weeks?|Should employers give staff time to exercise during the day?|governments should build more sports facilities|making everyday journeys more active would improve public health more|used a sports centre|分析建场馆和修步道分别能覆盖哪些人。
户外自然|Do you spend much time in green spaces?|There is a small wood near my office, and I walk through it at lunchtime whenever I can. Even ten minutes away from traffic makes the afternoon feel much less tiring.|a green space you have visited|native trees 本地树种,a shaded path 林荫小道,go for a stroll 散步
What makes urban parks useful for people of different ages?|How can planners balance new housing with access to nature?|cities should protect all existing green spaces|some urban parkland should be used for affordable housing|spent time in a public park|对比住房需求与居民可步行到达的绿地面积。
远程工作|What kind of place helps you concentrate?|I work best at a clear desk in a room with plenty of daylight. When I need to finish a difficult task, I put my phone in another room and close the door.|a place where you got a lot of work done|work remotely 远程办公,meet a deadline 赶上截止日期,flexible hours 弹性工作时间
How can new employees learn from colleagues who work from home?|Why do some managers prefer to see staff in the office?|office workers should choose where they work|employers should require regular attendance in person|worked from home|结合通勤成本与新人培养讨论岗位差异。
学习语言|Which part of learning English do you enjoy most?|I like listening to short interviews and trying to repeat a sentence with the same rhythm. It feels a bit like learning a song, and I often remember whole phrases without writing them down.|a conversation in another language that you remember|pick up a phrase 学会一个表达,speak fluently 流利表达,a language exchange 语言交换
Why do many learners understand more than they can say?|How might translation tools change language teaching?|foreign language lessons should begin in primary school|children should focus on their first language until secondary school|attended a language class|区分早期接触语音的好处与课业负担。
线上课程|Have you ever learnt a skill online?|Last winter I followed a short photography course on my phone. I could pause the videos to try each technique, which was useful because I had never used a proper camera before.|an online lesson you found useful|pause a video 暂停视频,learn at your own pace 按自己的进度学习,practical feedback 实操反馈
Which subjects are particularly difficult to teach online?|How can teachers tell whether learners are following an online lesson?|universities should offer most lectures online|students learn more effectively in a shared classroom|completed an online lesson|分别用理论讲座和实验课检验论点。
社区互助|How well do you know your neighbours?|I know the family next door quite well because we share a small courtyard. We often chat while watering the plants, and we look after each other's parcels when someone is away.|a time when you helped a neighbour|lend a hand 搭把手,run an errand 跑腿,a sense of belonging 归属感
What encourages strangers in a city to trust one another?|Why do some volunteer projects last longer than others?|teenagers should complete a period of community service|voluntary work should always be a personal choice|volunteered in their neighbourhood|说明强制参与如何影响服务机会与内在动机。
音乐现场|When do you usually listen to music?|I play music while making breakfast. I tend to choose something lively on weekdays, but on Sundays I put on a quieter album and spend a little longer over my coffee.|a live musical performance you enjoyed|a live audience 现场观众,play an instrument 演奏乐器,a memorable tune 难忘的曲调
What can a live concert offer that a recording cannot?|How has streaming changed the opportunities available to musicians?|public funds should support local musicians|musicians should rely on ticket sales and private sponsorship|attended a live concert|讨论小众音乐能否靠售票持续发展。
博物馆|What do you like to see in museums?|I am drawn to ordinary household objects, especially kitchen utensils. Seeing what people used every day helps me imagine their lives much more clearly than reading a list of important dates.|an exhibition you remember visiting|an interactive display 互动展品,a museum exhibit 博物馆展品,free admission 免费入场
Why do museums display objects from everyday life?|How could museums attract more local visitors?|all museums should offer free entry|charging an entrance fee is necessary to maintain collections|visited a museum|将入场费与文物维护资金的来源联系起来。
购物选择|Do you enjoy shopping online?|I do when I know exactly what I want. I can compare prices in a few minutes, but I still buy shoes in person because the sizes vary so much between brands.|a purchase that took you a long time to decide on|compare prices 比价,return an item 退货,value for money 性价比
How do customer reviews influence purchasing decisions?|What can small shops offer that online retailers cannot?|governments should help small neighbourhood shops survive|consumer demand should decide which shops remain open|ordered goods online|比较街区便利性和消费者对价格的选择。
垃圾回收|What do you normally recycle?|I separate paper and glass at home. We have colour-coded bins in the courtyard, so I take everything down on my way out rather than making a special trip each week.|a change you made to reduce household waste|sort rubbish 分类垃圾,reusable containers 可重复使用的容器,cut down on waste 减少浪费
What makes recycling inconvenient for some households?|How could manufacturers reduce the amount of packaging they use?|households should pay according to how much rubbish they produce|waste collection should be funded through general taxation|sorted household waste for recycling|考虑按量收费能否激励减量以及如何避免违规倾倒。
摄影记录|What do you usually take photos of?|I take pictures of small details when I travel, like painted doors or handwritten menus. Those images often bring back a particular afternoon more vividly than a photograph of a famous building.|a photograph you took that means a lot to you|capture a moment 记录瞬间,a candid shot 自然抓拍,keep a record 留下记录
How has phone photography changed the way we remember events?|When might taking photographs in public cause problems?|schools should allow families to photograph school events|schools should restrict photography to protect children's privacy|shared a photograph online|区分家长私人留念与公开传播照片。
新闻获取|How do you keep up with the news?|I listen to a short news bulletin on my way to work. If a story catches my attention, I read two different reports over lunch to see how they explain it.|a news story you discussed with someone|a reliable source 可靠来源,check the facts 核实事实,a news bulletin 新闻简报
Why do people sometimes share reports before checking them?|How does local journalism help a community?|news websites should provide free access to all reports|readers should pay for professional journalism|read an online newspaper|比较新闻可及性与调查报道的制作成本。
旅行住宿|What kind of accommodation do you prefer on holiday?|I usually stay in small guesthouses near the centre of town. The rooms can be quite simple, but I like being able to walk to a local market before breakfast.|a place you stayed during a trip|a family-run guesthouse 家庭旅馆,within easy reach 近在咫尺,book in advance 提前预订
How can tourism affect the cost of housing for local people?|What makes a town attractive for a longer stay?|cities should limit short-term holiday rentals|homeowners should be free to rent their homes to visitors|stayed in paid holiday accommodation|比较旅游收入和长期租客可选房源的变化。
睡眠习惯|Are you usually awake early in the morning?|I wake up early during the week because I like having breakfast before anyone else gets up. At weekends I sometimes sleep a little longer, especially after a busy Friday.|a time when you had to get up particularly early|an early start 早起,a bedtime routine 睡前习惯,catch up on sleep 补觉
Why do some people find it difficult to switch off after work?|How could travel times influence the amount of sleep people get?|secondary schools should start later in the morning|existing school hours fit family routines better|slept for at least eight hours on most nights|将学生作息与家庭接送时间联系起来。
家庭园艺|Do you keep any plants at home?|I grow mint on the kitchen windowsill. It needs very little attention, and I love having fresh leaves to put in my tea. I have even given a few cuttings to friends.|a plant you have looked after|grow herbs 种植香草,water the plants 给植物浇水,a sunny windowsill 阳光充足的窗台
What can children learn from growing their own food?|How can people without gardens get involved in gardening?|vacant land in cities should become community gardens|it should be reserved for public recreation facilities|grew herbs or vegetables at home|区分社区花园的参与者和公共游乐设施的使用者。
服装与修补|How do you choose what to wear?|I normally check the weather first and then think about where I am going. I prefer simple clothes that I can wear both at the office and when meeting friends afterwards.|a piece of clothing you have kept for a long time|a good fit 合身,mend a sleeve 缝补袖子,wear something out 穿坏衣服
Why do some people replace clothes that are still in good condition?|How could clothing companies make their products last longer?|governments should tax cheaply made clothing to reduce waste|consumers should decide how much to spend on clothes|had a garment repaired|讨论减少浪费的激励与低收入家庭的负担。
储蓄消费|What do you usually save money for?|I put a little money aside every month for short trips. Having a separate account helps because I can see exactly how much I have saved without confusing it with my everyday spending.|a time you saved up for something special|set money aside 存钱,stick to a budget 控制预算,an unexpected expense 意外开支
Why is it harder for some households to save regularly?|How have digital payments changed the way people think about spending?|financial education should be a compulsory school subject|young people learn to manage money best through personal experience|put money into a savings account|比较课堂理财练习与真实预算决策。
本地市场|Do you often shop at outdoor markets?|I go to a fruit market on Saturday mornings. The stallholders usually let me try something before I buy it, and I enjoy finding out which varieties are in season.|a market you have been to|a market stall 市场摊位,fresh produce 新鲜农产品,in season 当季
Why are street markets popular with visitors?|How can councils keep market areas clean without raising costs too much?|town centres should give priority to independent market traders|large retailers make shopping more convenient for residents|bought food at a local market|比较市场提供的就业与大型零售店的便利性。
童年游戏|What games did you play as a child?|My cousins and I played hide and seek in our grandparents' garden. We knew every possible hiding place, so the real challenge was getting there without making the gravel crunch under our feet.|a game you enjoyed when you were younger|take turns 轮流,follow the rules 遵守规则,make up a game 自创游戏
What can children learn from games without adult supervision?|Why might some parents prefer organised activities after school?|children should decide how to spend their free time|adults should plan activities that help children develop skills|played a board game|说明自由游戏和有组织活动怎样分别培养能力。
移动设备|What do you use your phone for most often?|Apart from sending messages, I use my phone mainly for directions. I am quite good at remembering landmarks, but I often forget street names, especially when I visit a new city.|a useful app you have used recently|check directions 查看路线,turn off notifications 关闭通知,screen time 屏幕使用时间
Why do notifications make it difficult to concentrate?|Which everyday tasks would be difficult without a smartphone?|schools should ban mobile phones throughout the school day|teachers should allow students to use phones for specific learning tasks|used a navigation app|对比课堂干扰和有目标的查阅任务。
动物陪伴|Did you have a pet when you were younger?|We had a rather noisy parrot when I was little. It could imitate the sound of the doorbell so accurately that visitors sometimes found us waiting at the door before they had even knocked.|an animal you have spent time with|look after a pet 照顾宠物,adopt an animal 领养动物,an animal shelter 动物收容所
What responsibilities come with keeping a pet in a city?|How can landlords respond to concerns about noise and damage?|tenants should have the right to keep pets in rented homes|landlords should be able to decide whether pets are allowed|cared for a pet|区分租户需求、邻居权益和房东维修成本。
图书阅读|What sort of books do you enjoy?|I love detective stories set in small towns. There are usually only a handful of characters to keep track of, and I enjoy guessing who is hiding something before the detective works it out.|a book you would recommend to a friend|a gripping story 引人入胜的故事,a plot twist 情节转折,read for pleasure 为乐趣阅读
How can teachers encourage children who rarely read for pleasure?|Why do certain novels remain popular for generations?|students should choose the books they study in literature classes|teachers should select a common set of books for everyone|finished reading a book|分析自由选书与全班共同讨论的关系。
电影与影院|Where do you prefer to watch films?|I usually watch films at home because I can pause them whenever I need a break. For a big adventure film, though, I think the cinema is worth the extra money.|a film you enjoyed watching with someone|on the big screen 在大银幕上,watch the trailer 看预告片,a memorable scene 难忘的场景
How does the presence of an audience change the experience of watching a film?|Why might smaller cinemas struggle to attract customers?|governments should subsidise films made in their own countries|film producers should compete without public support|went to a cinema|对比文化表达与公共资金使用效率。
夜间生活|How do you spend your evenings after work or study?|I normally go for a walk just after dinner. There is a pedestrian street nearby where people play chess outside, and sometimes I stop for a few minutes to watch a game.|an enjoyable evening you spent away from home|stay out late 在外待到很晚,public lighting 公共照明,night buses 夜班公交
What makes people feel comfortable walking through a town at night?|How can entertainment areas avoid disturbing nearby residents?|shops should be allowed to stay open all night|opening hours should be restricted to protect workers and residents|visited a shop after nine in the evening|比较延长营业时间对轮班者和居民的影响。
技能培训|Who taught you a useful practical skill?|My aunt showed me how to mend a torn shirt. At first my stitches were all different sizes, but after practising on an old towel I managed to repair a pocket by myself.|a practical skill you learnt from another person|hands-on training 实操培训,learn by doing 在实践中学习,pass on knowledge 传授知识
What makes someone effective at teaching a practical skill?|How can experienced workers help younger colleagues learn safely?|employers should pay the full cost of staff training|employees should contribute to courses that improve their career prospects|attended a practical workshop|区分岗位必需培训和可转移的个人技能。
城市骑行|How often do you ride a bicycle?|I borrow a bicycle about once a week to visit a friend across town. Most of the route follows a canal, which makes the ride much quieter than going along the main road.|a bicycle ride you remember|a cycle lane 自行车道,ride along a canal 沿运河骑行,secure parking 安全停车处
What prevents people from cycling to work in busy cities?|How do shared bicycles affect public transport use?|cities should replace some car parking spaces with cycle lanes|maintaining parking for local businesses is more important|rode a bicycle for transport|分析增加骑行安全和商铺装卸需求之间的冲突。
家乡建筑|What kinds of buildings do you notice in your hometown?|I always notice the older houses with wooden balconies. A few have been turned into cafés, but the owners have kept the original doors and windows, which gives the street a distinctive character.|an old building that interests you|restore a building 修复建筑,original features 原有特色,local heritage 地方遗产
What makes an old building worth preserving?|How can historic buildings be adapted for modern use?|public money should be used to restore historic buildings|building new facilities should take priority|visited a historic building|比较历史价值和设施使用效率，考虑改造再利用。
人际沟通|How do you keep in touch with old friends?|We have a group chat, but I prefer calling people individually when I have time. A short conversation on the phone usually tells me much more about how a friend is really doing.|a useful conversation you had with a friend|keep in touch 保持联系,catch up with friends 和朋友叙旧,face to face 面对面
Why are misunderstandings common in written messages?|When is a face-to-face conversation particularly important?|companies should replace most meetings with written updates|regular meetings are essential for teamwork|made a video call|结合例行通知与分歧处理分析沟通方式。
城市节庆|Which local celebrations do you enjoy?|I look forward to the lantern festival near the river. My favourite part is the walk home afterwards, when families carry their handmade lanterns through the narrow streets and compare the designs.|a local celebration you attended|a festive atmosphere 节日氛围,a street parade 街头游行,keep a tradition alive 延续传统
How can festivals help newcomers feel part of a community?|What problems can arise when a local celebration attracts many tourists?|local governments should pay for community festivals|organisers should cover costs through ticket sales and sponsorship|attended a community festival|讨论公共活动的开放程度和商业赞助可能带来的影响。
"""

_PERSONAL = """
How far is the nearest bus stop from your home?|What do you do while waiting for a train?
When did you last borrow a book?|Do you prefer reading at home or in a library?
Who does most of the cooking in your home?|Is there a dish you would like to learn to make?
Do you prefer exercising alone or with friends?|Is there a sport you would like to try?
Which season is best for walks near your home?|Would you like to live near a forest?
Do you prefer a tidy desk?|Where do you go when your home is noisy?
Do you practise speaking English outside class?|What other language would you like to learn?
Would you rather watch a lesson or read instructions?|Have you ever taught a friend a new skill?
Where do people in your area meet?|What could you do to welcome a new neighbour?
Which instrument do you like listening to?|Would you prefer a large concert or a small one?
Did you visit museums on school trips?|Would you enjoy working as a museum guide?
What was the last thing you bought?|Do you usually ask for advice before shopping?
Are recycling bins easy to find near your home?|Do you carry your own shopping bags?
How do you store your favourite pictures?|Do you like having your photograph taken?
Do you follow international news?|Who do you discuss the news with?
What matters most when you choose a hotel?|Would you enjoy camping?
Do you use an alarm clock?|What do you do before going to bed?
Which flowers do you like best?|Would you enjoy growing your own food?
What colours do you like to wear?|Have you ever repaired your own clothes?
Did you receive pocket money as a child?|Do you prefer to pay by card?
What would you buy from a market stall?|Do you enjoy shopping in crowded places?
Who did you usually play with?|Do you still enjoy playing games?
Do you switch off your phone at night?|Which app would you miss most?
Are there many pets where you live?|Would you ever volunteer at an animal shelter?
Do you read before going to bed?|How do you choose your next book?
Who do you usually watch films with?|Do you ever watch a film twice?
Do you prefer quiet evenings?|What places stay open late near your home?
Do you learn better by watching or trying?|What skill could you teach someone else?
Where did you learn to ride a bike?|Is there a good place to cycle near you?
Do you like modern buildings?|Which local building would you show a visitor?
Who do you call most often?|Do you enjoy writing long messages?
Do you usually celebrate with family or friends?|What food do you associate with festivals?
""".strip().splitlines()

_LINES = _RECORDS.strip().splitlines()
_TOPICS = [a.split('|') + b.split('|') for a, b in zip(_LINES[::2], _LINES[1::2])]


def make_practice(day: str) -> dict:
    """Build one calendar day's speaking drills and fictional, independent surveys."""
    n = (date.fromisoformat(day) - date(2026, 12, 26)).days
    cycle, i = divmod(n, len(_TOPICS))
    topic, q, example, cue, terms, a, b, left, right, activity, tip = _TOPICS[i]
    rng = Random('ielts-daily-v1-' + day)
    j = (i + 1 + (cycle * 5 + 2) % (len(_TOPICS) - 1)) % len(_TOPICS)
    first = [
        q, *_PERSONAL[i].split('|'), 'Why do you feel that way?',
        _TOPICS[j][1], *_PERSONAL[j].split('|'), 'Would your friends give a similar answer?',
    ]
    third = [
        a, b, 'How might the answer differ between a large city and a small town?',
        f'Some people say {left}. What do you think?',
        f'Others argue that {right}. What difficulties might that approach involve?',
    ]
    prompt = [
        f'Some people think {left}. Others believe {right}. Discuss both views and give your own opinion.',
        f'Some people believe {left}. To what extent do you agree or disagree?',
        f'It is sometimes argued that {right}. To what extent do you agree or disagree?',
    ][(cycle + i) % 3]
    year = rng.randint(2010, 2015)
    columns = ['Town', str(year), str(year + 5), str(year + 10)]
    towns = rng.sample(['Ashbury', 'Westford', 'Elmside', 'Brookfield', 'Clayton', 'Hillford'], 4)
    # Each row represents an independent denominator. Include a rise, a fall,
    # a reversal and a relatively flat series so the learner can group trends.
    profiles = [(0, 7, 17), (0, -6, -12), (0, 11, 4), (0, -2, 1)]
    rng.shuffle(profiles)
    rows = []
    for town, profile in zip(towns, profiles):
        base = rng.randint(18, 65)
        rows.append([town, *(f'{base + d + rng.randint(-1, 1)}%' for d in profile)])
    return {
        'topic': topic,
        'speaking': {
            'p1': first,
            'p2': {
                'topic': f'Describe {cue}.',
                'points': ['when this was', 'where you were', 'who else was involved',
                           'and explain why you remember it.'],
            },
            'p3': third,
            'expressions': terms.split(','),
            'example': example,
        },
        'writing': {
            'task1': (
                f'The table shows the percentage of adults in four towns who {activity} during '
                'the year shown. Summarise the information by selecting and reporting the main '
                'features, and make comparisons where relevant. Write at least 150 words.'
            ),
            'headers': columns,
            'rows': rows,
            'task2': prompt + ' Give reasons for your answer and include relevant examples '
                              'from your own knowledge or experience. Write at least 250 words.',
            'tips': ['模拟数据。先概括总体走势，再找出变化方向相反的两座城镇。', tip],
        },
    }
