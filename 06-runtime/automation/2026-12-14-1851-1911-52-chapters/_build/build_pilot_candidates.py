#!/usr/bin/env python3
"""Ingest step 4: build pilot candidates and wire block-level candidate review.

Workspace root is passed as argv[1].
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

NL = chr(10)
ROOT = Path(sys.argv[1]).resolve()
DOC_ID = "2014-yuanxuyang-zhongguo-xiandai-sheji-jiaoyu"
PACKAGE = ROOT / "03-processing" / DOC_ID
SOURCE_REL = "md/《中国现代设计教育发展历程研究》_第一章 中国艺术设计教育的滥觞期——晚清的工艺教育.md"
NOW = "2026-12-14T01:00:00+08:00"

# (suffix, unit_type, slug, title, summary, blocks, fields, decision)
UNITS = [
    ("001", "person", "wei-yuan", "魏源", "清代思想家，主张“师夷长技以制夷”，其经世致用思想被视为洋务教育的思想基础之一。", ["b0006"], {"occupation": "思想家、学者", "contribution_scope": "经世致用、师夷长技"}, "approve"),
    ("002", "person", "lin-zexu", "林则徐", "清代官员，鸦片战争前主张学习西方、改革旧教育，被列为最先觉醒的封建知识分子之一。", ["b0006"], {"occupation": "官员", "contribution_scope": "学习西方、改革旧教育"}, "approve"),
    ("003", "person", "gong-zizhen", "龚自珍", "清代思想家，经世致用主张的先驱之一，与林则徐、魏源并列为传统教育改革的早期倡导者。", ["b0006"], {"birth_death": "1792—1841", "occupation": "思想家、诗人"}, "approve"),
    ("004", "person", "zheng-guanying", "郑观应", "近代维新思想家，主张教育为国家兴亡所系，提出“大兴工艺”四策：设工艺专科、开工艺学堂、派人游学、设博览会与劝工场。", ["b0008", "b0009", "b0010"], {"occupation": "维新思想家、实业家", "contribution_scope": "工艺教育、实业救国"}, "approve"),
    ("005", "person", "zhang-zhidong", "张之洞", "洋务派官员，主张道艺不可偏废、设工艺学堂与劝工场，在《劝学篇》中论工师与匠首之分，1901年与刘坤一会奏变法。", ["b0011", "b0012"], {"occupation": "官员、教育家", "representative_works": ["劝学篇"], "contribution_scope": "中体西用、工艺教育、近代学制"}, "approve"),
    ("006", "person", "feng-guifen", "冯桂芬", "早期维新人士，被列为洋务运动中早期维新派的代表之一；本来源只列名，未提具体著作。", ["b0008"], {"occupation": "思想家"}, "approve"),
    ("007", "person", "li-timotai", "李提摩太", "英国传教士，1881年对张之洞的西学认识产生影响。", ["b0011"], {"nationality": "英国", "occupation": "传教士"}, "approve"),
    ("008", "person", "liu-kunyi", "刘坤一", "两江总督，1901年与张之洞会奏变法事宜，主张设工艺学堂、培养工师与匠目。", ["b0012"], {"occupation": "官员", "contribution_scope": "清末新政、工艺教育"}, "approve"),
    ("009", "person", "pu-luoke", "浦洛克", "美国传教士，著《论工艺教育》，把工艺教育分为“开化手工”与“实用手工”，主张以手工操练手眼、开启知识。", ["b0017"], {"nationality": "美国", "occupation": "传教士", "representative_works": ["论工艺教育"]}, "approve"),
    ("010", "person", "lai-yiting", "来仪庭", "教会人士，从财力薄弱学生、教会供给、贫苦学生自养、学校管理、体认工人劳苦、技艺传家六方面论证工艺教育的效用。", ["b0018"], {"occupation": "教会人士、教育论者"}, "approve"),
    ("011", "person", "ma-maolan", "马茂兰", "英国传教士，1894年与妻子开办“培真女子学校”，正式传习烟台抽纱，1906年购地扩建。", ["b0028"], {"nationality": "英国", "occupation": "传教士"}, "approve"),
    ("012", "person", "shen-shou", "沈寿", "刺绣家、工艺教育家，1894年与余觉创办苏州同立绣校；后与余觉同被商部绣工科聘为科总理与总教习（来源称“沈寿夫妇”，未区分二人具体对应），曾赴日本考察工艺教育。", ["b0036", "b0038"], {"occupation": "刺绣家、工艺教育家", "contribution_scope": "刺绣教育、女工传习、商部绣工科"}, "approve"),
    ("013", "person", "yu-jue", "余觉", "沈寿丈夫，浙江举人，在同立绣校教授绘画基础与图案设计；后与沈寿同被商部绣工科聘为科总理与总教习（来源未区分二人具体对应）。", ["b0036", "b0038"], {"occupation": "举人、工艺教育者"}, "approve"),
    ("014", "person", "cai-yuanpei", "蔡元培", "教育家，1904年任上海爱国女校校长，该校设女工传习所。", ["b0036"], {"occupation": "教育家", "contribution_scope": "近代教育、女子教育"}, "approve"),
    ("015", "person", "ci-xi", "慈禧", "慈禧太后，1901年发布变法上谕、颁兴学诏书；曾拟在宫内办女工艺局。1905年废科举属清政府新政举措，不归为慈禧个人行为。", ["b0038", "b0046"], {"occupation": "清末实际执政者", "contribution_scope": "清末新政、兴学"}, "approve"),
    ("016", "person", "zuo-zongtang", "左宗棠", "洋务派官员，1866年奏请设立福建船政学堂（初名求是堂艺局）。", ["b0042"], {"occupation": "官员", "contribution_scope": "洋务运动、福建船政"}, "approve"),
    ("017", "person", "shen-baozhen", "沈葆桢", "福建船政大臣，1867年采纳日意格建议在法文学堂设绘事院，次年增设艺圃。", ["b0042"], {"occupation": "官员", "contribution_scope": "福建船政、工艺教育"}, "approve"),
    ("018", "person", "ri-yige", "日意格", "法国籍福建船政学堂总监，建议设立绘事院以培养设计人才。", ["b0042"], {"nationality": "法国", "occupation": "船政总监、技术专家"}, "approve"),
    ("019", "person", "zhang-baixi", "张百熙", "管学大臣，1902年主持制定“壬寅学制”（《钦定学堂章程》）。", ["b0048"], {"occupation": "官员、教育家", "contribution_scope": "壬寅学制"}, "approve"),
    ("020", "person", "li-rui-qing", "李瑞清", "1905年任两江师范学堂监督，1906年呈准设立图画手工科，聘日本教习授课。", ["b0064"], {"occupation": "学者、书画家、教育家", "contribution_scope": "两江师范图画手工科"}, "approve"),
    ("021", "person", "lu-fengzi", "吕凤子", "两江师范学堂图画手工科毕业生，后成为美术教育与艺术设计教育的重要教育家。", ["b0064"], {"occupation": "画家、美术教育家"}, "approve"),
    ("022", "person", "jiang-danshu", "姜丹书", "两江师范学堂图画手工科毕业生，记载桂绍烈因毛笔画不及格而降等，用以说明课程照搬日本。", ["b0064", "b0087"], {"occupation": "美术教育家、画家"}, "approve"),
    ("023", "person", "zhou-xuexi", "周学熙", "1904年赴日考察实业归国后，建议袁世凯创办北洋工艺局。", ["b0062"], {"occupation": "实业家、官员", "contribution_scope": "北洋工艺局、实业教育"}, "approve"),
    ("024", "person", "yuan-shikai", "袁世凯", "1904年采纳周学熙建议创办北洋工艺局；来源只记“袁世凯去津赴直隶”，未给“直隶总督”称谓。", ["b0062"], {"occupation": "官员", "contribution_scope": "北洋工艺局"}, "approve"),
    ("025", "person", "xu-yanzhuo", "许衍灼", "1917年撰《中国工艺沿革史略》，慨叹中国重形上、百工之事学士大夫不道。", ["b0077"], {"occupation": "工艺史作者", "representative_works": ["中国工艺沿革史略"]}, "approve"),
    ("026", "person", "liang-qichao", "梁启超", "维新派代表人物，主张“以政学为主义，以艺学为附庸”，批评洋务教育只触及西学皮毛，并批评盲目模仿外国学制。", ["b0079", "b0088"], {"occupation": "思想家、政治家", "contribution_scope": "维新变法、教育批评"}, "approve"),
    ("027", "person", "luo-zhenyu", "罗振玉", "1901年与王国维在上海创刊《教育世界》，译载日本教育制度；曾赴日本考察学务。", ["b0084", "b0085"], {"occupation": "学者、出版家", "contribution_scope": "《教育世界》、日本学制引进"}, "approve"),
    ("028", "person", "wang-guowei", "王国维", "1901年与罗振玉创刊《教育世界》，译载日本教育制度与教材。", ["b0085"], {"occupation": "学者", "contribution_scope": "《教育世界》、教育理论译介"}, "approve"),
    ("029", "person", "xiong-xiling", "熊希龄", "1904年受赵尔巽派遣考察日本实业、工艺、设计与教育，1905年呈文端方倡议设徒弟学校、染织学校、农林学校、陶器学校与图画学校，并办醴陵磁业学堂。", ["b0084"], {"occupation": "政治家、教育家", "contribution_scope": "湖南实业教育、醴陵磁业学堂"}, "approve"),
    ("030", "person", "duan-fang", "端方", "湖南巡抚，熊希龄1905年向其呈文倡议设立实业与工艺学校。", ["b0084"], {"occupation": "官员", "contribution_scope": "湖南实业教育"}, "approve"),
    ("031", "person", "xu-weinan", "徐蔚南", "1940年著《中国美术工艺》，专设一章介绍上海土山湾工艺院。", ["b0029"], {"occupation": "学者、作家", "representative_works": ["中国美术工艺"]}, "approve"),
    ("032", "person", "wang-tao", "王韬", "早期维新人士，被列为洋务运动中早期维新派代表之一；本段仅列名，无独立事迹。", ["b0008"], {"occupation": "思想家"}, "defer"),
    ("033", "person", "xue-fucheng", "薛福成", "早期维新人士，被列为洋务运动中早期维新派代表之一；本段仅列名，无独立事迹。", ["b0008"], {"occupation": "外交官、思想家"}, "defer"),
    ("034", "person", "rong-qing", "荣庆", "1903年与张之洞、张百熙共同重定癸卯学制；本段仅列名。", ["b0048"], {"occupation": "官员"}, "defer"),
    ("035", "person", "zhao-erxun", "赵尔巽", "1904年派遣熊希龄赴日考察；本段仅列名。", ["b0084"], {"occupation": "官员"}, "defer"),
    ("036", "person", "chen-bi", "陈璧", "顺天府尹，1903年开办农工商部工艺局；本段仅列名。", ["b0061"], {"occupation": "官员"}, "defer"),
    ("037", "person", "gui-shaolie", "桂绍烈", "两江师范图画手工选科甲班最优等毕业生，因毛笔画不及格在学部复试降为优等；仅个案记载。", ["b0087"], {"occupation": "学生"}, "defer"),
    ("038", "institution", "fujian-chuanzheng-xuetang", "福建船政学堂", "1866年左宗棠奏设，初名求是堂艺局，分法文、英文两堂；1867年设法文学堂绘事院，次年设艺圃。1913年改辖海军部，绘事院改称船政局图算所并于1916年停办；艺圃改称福州海军艺术学校并于1932年停办。", ["b0042"], {"institution_type": "school", "location": "福建福州", "active_period": "1866—1913", "parent_institution": "福建船政局", "later_history": "1913年改辖海军部；绘事院改船政局图算所（1916停办）；艺圃改福州海军艺术学校（1932停办）"}, "approve"),
    ("039", "institution", "huishiyuan", "绘事院", "福建船政学堂法文学堂附设的设计教育机构，1867年由沈葆桢采纳日意格建议设立，学制六年。", ["b0042"], {"institution_type": "school", "parent_institution": "福建船政学堂"}, "approve"),
    ("040", "institution", "yipu", "艺圃", "福建船政学堂1868年增设的艺徒培养机构，学制三年，后分为艺徒学堂与匠首学堂。", ["b0042"], {"institution_type": "school", "parent_institution": "福建船政学堂"}, "approve"),
    ("041", "institution", "jiangnan-zhizao-zongju", "江南制造局", "洋务派军事工业机构，1898年附设工艺学堂，分化学工艺、机器工艺两科。", ["b0042"], {"institution_type": "factory", "location": "上海"}, "approve"),
    ("042", "institution", "jiangnan-zhizao-gongyi-xuetang", "江南制造局工艺学堂", "江南制造局1898年附设的工艺学堂，分化学工艺、机器工艺两科。", ["b0042"], {"institution_type": "school", "parent_institution": "江南制造局"}, "approve"),
    ("043", "institution", "jiangnan-chucai-xuetang", "江南储才学堂", "张之洞1897年于南京创设，内设交涉、农政、工艺、商务四部。", ["b0043"], {"institution_type": "school", "location": "南京", "active_period": "1897—"}, "approve"),
    ("044", "institution", "hubei-gongyi-xuetang", "湖北工艺学堂", "张之洞1898年仿西方工艺学校设立，聘华洋教习与东洋工艺匠首，授机器、制造、绘画、木作、铜工、漆器、竹器、玻璃、纺织、建筑等。", ["b0043"], {"institution_type": "school", "location": "湖北", "active_period": "1898—"}, "approve"),
    ("045", "institution", "tushanwan-gongyiyuan", "土山湾工艺院", "上海土山湾孤儿院工艺院，前身1851年蔡家湾孤儿院，1864年迁徐家汇正式成立，设印刷、木工、绘画、成衣制鞋、铜器五工场，实行半工半读，木作部先打样再依样制作。", ["b0029", "b0030"], {"institution_type": "school", "location": "上海徐家汇", "active_period": "1864—1953", "parent_institution": "土山湾孤儿院"}, "approve"),
    ("046", "institution", "peizhen-nvzi-xuexiao", "培真女子学校", "1894年马茂兰夫妇在烟台开办，正式传习抽纱，学成者转授，学生数千，1906年购地扩建。", ["b0028"], {"institution_type": "school", "location": "山东烟台", "active_period": "1894—"}, "approve"),
    ("047", "institution", "aiguo-nvxiao", "上海爱国女校", "1904年由中国教育会所办、蔡元培任校长，设女工传习所，课程含手工编织、机械缝衣、机械扣法。", ["b0036"], {"institution_type": "school", "location": "上海", "active_period": "1904—"}, "approve"),
    ("048", "institution", "sucheng-nvgong-shifan-chuanxisuo", "上海速成女工师范传习所", "1904年成立，采东西各国工艺成法速成教授，分甲乙丙三班，修业一年、半年、三个月，教学内容分绒线、针黹、织造、车造四科。", ["b0036"], {"institution_type": "school", "location": "上海", "active_period": "1904—"}, "approve"),
    ("049", "institution", "tongli-xiuxiao", "同立绣校", "1894年沈寿与余觉创办于苏州马医科巷，沈寿教刺绣，余觉教绘画基础与图案设计，被视为以学校名义授课传技的首创。", ["b0036"], {"institution_type": "school", "location": "苏州", "active_period": "1894—"}, "approve"),
    ("050", "institution", "shangbu-xiugongke", "商部绣工科", "又称皇家绣工学校，设国文、国画、刺绣三科，聘沈寿夫妇任科总理与总教习，教习多由苏州带去。", ["b0038"], {"institution_type": "school", "location": "北京", "active_period": "1905—"}, "approve"),
    ("051", "institution", "shangbu-yitu-xuetang", "商部艺徒学堂", "1906年创办，后改为初、中两等工业学堂；以改良本国工艺、仿效外洋制造为宗旨，专修分金工、木工、漆工、染织、窑业、文具六科，聘日本技师。", ["b0057", "b0058"], {"institution_type": "school", "location": "北京", "active_period": "1906—"}, "approve"),
    ("052", "institution", "liling-ciye-xuetang", "湖南醴陵磁业学堂", "1905年熊希龄创办，聘安田乙吉为技师、马场梅吉等五人为教员，分永久与速成两科，授选土、制釉、装窑、烧窑、辘轳、模型、陶画及分工技能。", ["b0084"], {"institution_type": "school", "location": "湖南醴陵", "active_period": "1905—"}, "approve"),
    ("053", "institution", "zhili-gaodeng-gongye-xuetang", "直隶高等工业学堂", "设化学科、机器科、图绘科，图绘科聘日本专家松长三郎，课程含水彩、写生、毛笔、用器画、雕塑、解剖、美术史等。", ["b0059"], {"institution_type": "school", "location": "直隶", "active_period": "1903—"}, "approve"),
    ("054", "institution", "nonggongshangbu-gongyiju", "农工商部工艺局", "1903年由顺天府尹陈璧开办，1904年移交商部，设纹织、绣、染、木、皮、藤、纸、料、铁、画漆、图画等十二科，半工半读，毕业效力三年。", ["b0061"], {"institution_type": "government_agency", "location": "北京", "active_period": "1903—"}, "approve"),
    ("055", "institution", "beiyang-gongyiju", "北洋工艺局", "1904年周学熙建议袁世凯创办，1908年废止；下设实习工场与工业学堂，存在仅四年但规模较大。", ["b0062"], {"institution_type": "government_agency", "location": "天津", "active_period": "1904—1908"}, "approve"),
    ("056", "institution", "liangjiang-shifan-xuetang", "两江师范学堂", "前身1902年三江师范学堂，1905年易名；1906年设图画手工科，图画含中国画、西画、用器画、图案画，手工含纸、绳、黏土、石膏、竹、木、漆、金工，聘日本教习。", ["b0063", "b0064"], {"institution_type": "school", "location": "南京", "active_period": "1902—", "official_name": "两江师范学堂"}, "approve"),
    ("057", "institution", "xuebu", "学部", "1906年清政府正式成立，定教育宗旨“忠君、尊孔、尚公、尚武、尚实”；1907年奏颁女子小学堂、女子师范学堂章程。", ["b0037", "b0053"], {"institution_type": "government_agency", "location": "北京", "active_period": "1906—1912"}, "approve"),
    ("058", "institution", "jingshi-tongwenguan", "京师同文馆", "洋务运动时期设立的外国语学堂；文中以其建立后40年全国仍无统一学制为癸卯学制的背景。", ["b0048"], {"institution_type": "school", "location": "北京", "active_period": "1862—1902"}, "approve"),
    ("059", "institution", "yesuhui", "耶稣会", "17世纪晚期在华传教并建立瓷画学校，训练中国陶工为出口绘制基督教题材瓷器；本段仅作背景。", ["b0027"], {"institution_type": "religious_order"}, "defer"),
    ("060", "institution", "shengyinghui", "圣婴会", "1851年主持蔡家湾孤儿院，为土山湾工艺院前身；本段仅作背景。", ["b0029"], {"institution_type": "religious_order"}, "defer"),
    ("061", "institution", "zhanglaohui", "长老会", "烟台抽纱的最初传播者所属教会；本段仅作背景。", ["b0028"], {"institution_type": "religious_order"}, "defer"),
    ("062", "term", "guimao-xuezhi", "癸卯学制", "1903年清政府颁布的《奏定学堂章程》，以“中体西用”为宗旨，是中国近代第一个被实施的学制，设实业学堂、艺徒学堂工艺与设计专业。", ["b0021", "b0048", "b0049"], {"term_original": "癸卯学制", "term_zh": "癸卯学制", "definition": "1903年《奏定学堂章程》确立的近代学制体系"}, "approve"),
    ("063", "term", "renyin-xuezhi", "壬寅学制", "1902年张百熙等制定的《钦定学堂章程》，参照日本学制，因清政府认为张百熙有维新思想而未施行。", ["b0048"], {"term_original": "壬寅学制", "term_zh": "壬寅学制", "definition": "1902年《钦定学堂章程》确立的学制，未及施行"}, "approve"),
    ("064", "term", "gongyi-jiaoyu", "工艺教育", "晚清兴起的以工艺、制造与设计为内容的学校教育类型；本来源至少涵盖教会工艺传习所、女工传习所、洋务学堂工艺教育、实业学堂与师范手工教育五类。", ["b0023", "b0025", "b0040", "b0046", "b0053", "b0055"], {"term_original": "工艺教育", "term_zh": "工艺教育", "definition": "以工艺知识与技能为内容的近代学校教育"}, "approve"),
    ("065", "term", "shougong-jiaoyu", "手工教育", "癸卯学制后师范教育中培养工艺师资的素质性教育，与实业教育的职业性工艺教育相对。", ["b0055"], {"term_original": "手工教育", "term_zh": "手工教育", "definition": "师范教育中以手工为科目的师资培养"}, "approve"),
    ("066", "term", "tuhua-shougongke", "图画手工科", "两江师范学堂1906年设立的科别，以图画手工为主科、音乐为副主科，培养中小学图画与手工教师，被视为中国第一辈艺术与设计教育师资来源。", ["b0063", "b0064"], {"term_original": "图画手工科", "term_zh": "图画手工科", "definition": "师范学堂中培养图画与手工师资的科别"}, "approve"),
    ("067", "term", "shiye-xuetang", "实业学堂", "癸卯学制中的职业教育机构；来源具体描述中等、高等工业学堂的科别与实习科目（十科、十三科），未逐一区分初等实业学堂。", ["b0049", "b0050"], {"term_original": "实业学堂", "term_zh": "实业学堂", "definition": "清末学制中的职业教育机构"}, "approve"),
    ("068", "term", "yitu-xuetang", "艺徒学堂", "癸卯学制中招收未入初小而粗知书算幼童的机构，以授平等程度工业技术、培养良善工匠为宗旨。", ["b0052"], {"term_original": "艺徒学堂", "term_zh": "艺徒学堂", "definition": "清末学制中培养工匠的初等实业教育机构"}, "approve"),
    ("069", "term", "quangongchang", "劝工场", "郑观应、张之洞主张设立的工艺品陈列与观摩场所，用于比较中外工艺优劣、劝励百工。", ["b0010", "b0011"], {"term_original": "劝工场", "term_zh": "劝工场", "definition": "陈列工艺产品、劝励百工的场所"}, "approve"),
    ("070", "term", "zhongti-xiyong", "中学为体，西学为用", "洋务教育与癸卯学制的指导原则，主张以中国传统纲常为体、以西方科学技术为用。", ["b0004", "b0048"], {"term_original": "中学为体，西学为用", "term_zh": "中体西用", "definition": "以中国传统为体、西方科技为用的教育方针"}, "approve"),
    ("071", "term", "tu-an", "图案", "清末从日本移入汉语的工艺与设计用语，见于图画手工科与工艺学堂课程。", ["b0087"], {"term_original": "图案", "term_zh": "图案", "definition": "工艺品的图样与装饰设计"}, "approve"),
    ("072", "publication", "shengshi-weiyan", "盛世危言", "外部知识：郑观应著作。本来源只出现郑观应主张，未出现书名、年份或出版社，不能以来源直述立目。", ["b0008"], {"author": ["郑观应"]}, "reject"),
    ("073", "publication", "quxuepian", "劝学篇", "张之洞著，论工师与匠首之分，主张设工艺学堂、劝工场，并论游学日本四利。", ["b0011", "b0082"], {"author": ["张之洞"]}, "approve"),
    ("074", "publication", "haiguo-tuzhi", "海国图志", "外部知识：魏源著作。本来源只出现魏源“师夷长技”主张，未出现书名或年份，不能以来源直述立目。", ["b0006"], {"author": ["魏源"]}, "reject"),
    ("075", "publication", "xiaobinlu-kangyi", "校邠庐抗议", "外部知识：冯桂芬著作。本来源只在早期维新人士名单中列名，未出现书名，不能以来源直述立目。", ["b0008"], {"author": ["冯桂芬"]}, "reject"),
    ("076", "publication", "zhongguo-gongyi-yange-shilue", "中国工艺沿革史略", "许衍灼1917年撰，慨叹中国重形上、百工之事学士大夫不道。", ["b0077"], {"author": ["许衍灼"], "publication_year": "1917"}, "approve"),
    ("077", "publication", "zhongguo-meishu-gongyi", "中国美术工艺", "徐蔚南1940年著，专设一章介绍上海土山湾工艺院。", ["b0029"], {"author": ["徐蔚南"], "publication_year": "1940"}, "approve"),
    ("078", "publication", "jiaoyu-shijie", "教育世界", "1901年罗振玉、王国维创刊于上海，两年多内译载百余种日本教育制度、规章、条例与教材。", ["b0085"], {"author": ["罗振玉", "王国维"], "publication_year": "1901", "journal": "教育世界"}, "approve"),
    ("079", "publication", "zhongguo-jindai-gongyeshi", "中国近代工业史", "外部知识：祝慈寿著作。本来源未出现书名、作者或出版社，整条候选无来源依据，不得立目。", ["b0004"], {}, "reject"),
    ("080", "event", "yangwu-yundong", "洋务运动", "19世纪60年代起洋务派以“自强求富”为口号开工厂、修铁路、办矿业、练新军、兴洋务学校的运动，主观维护清王朝，客观上促进近代化。", ["b0004", "b0005", "b0017"], {"date_range": "19世纪60年代起", "key_participants": ["奕䜣", "曾国藩", "李鸿章", "左宗棠", "沈葆桢", "丁日昌"], "outcome": "兴办洋务学堂与近代工业"}, "approve"),
    ("081", "event", "yapian-zhanzheng", "鸦片战争", "两次鸦片战争后中国社会半殖民地半封建化，是晚清工艺教育兴起的外部背景。", ["b0004"], {"date_range": "两次鸦片战争"}, "approve"),
    ("082", "event", "jiawu-zhanzheng", "甲午战争", "1894—1895年甲午战争失败后，朝野转向学习日本，工艺教育由混合模仿转向日本化。", ["b0044", "b0082"], {"date_range": "1894—1895"}, "approve"),
    ("083", "event", "wuxu-bianfa", "戊戌变法", "1898年维新运动，虽失败但激起废八股、变科举、改书院、兴学堂的教育改革浪潮。", ["b0046"], {"date_range": "1898"}, "approve"),
    ("084", "event", "yihetuan-yundong", "义和团运动", "1900年义和团运动冲击后，清政府为挽救政权于1901年宣布新政。", ["b0046"], {"date_range": "1900"}, "approve"),
    ("085", "event", "qingmo-xinzheng", "清末新政", "1901—1905年清政府推行30余项新政，兴学诏书、废科举，推动工艺教育发展。", ["b0046"], {"date_range": "1901—1905"}, "approve"),
    ("086", "event", "1905-feikeju", "废科举", "1905年清政府废除科举，各类学堂蓬勃发展，为学校式工艺教育扫清障碍。", ["b0046"], {"date_range": "1905"}, "approve"),
    ("087", "person", "zhou-xiang", "周湘", "土山湾工艺院培养的人才，后成为中国西洋画创作与现代美术教育的拓荒者之一；本段仅列名。", ["b0029"], {"occupation": "画家、美术教育家"}, "defer"),
    ("088", "person", "zhang-yuguang", "张聿光", "土山湾工艺院培养的人才，后成为中国西洋画创作与现代美术教育的拓荒者之一；本段仅列名。", ["b0029"], {"occupation": "画家、美术教育家"}, "defer"),
    ("089", "person", "xu-yongqing", "徐咏青", "土山湾工艺院培养的人才，后成为中国西洋画创作与现代美术教育的拓荒者之一；本段仅列名。", ["b0029"], {"occupation": "画家、美术教育家"}, "defer"),
    ("090", "person", "gu-mingshi", "顾名世", "明代顾绣名家，其曾孙女以顾绣设帐授徒；本段仅作刺绣传承背景。", ["b0033"], {"occupation": "士绅、顾绣相关人物"}, "defer"),
    ("091", "person", "xiao-yongxia", "肖咏霞", "清末湘绣名艺人，有“针神”之誉，在宁乡、长沙、衡阳等地设帐授徒；本段为传承背景。", ["b0033"], {"occupation": "湘绣艺人"}, "defer"),
    ("092", "person", "hu-lianxian", "胡莲仙", "清末湘绣名艺人，在长沙开设绣坊，培养刺绣弟子；本段为传承背景。", ["b0033"], {"occupation": "湘绣艺人"}, "defer"),
    ("093", "institution", "tianjin-beiyang-youxue", "天津北洋优级师范", "1907年开办图画手工科，设西洋画、中国画、用器画、手工等课程，并学数学、理化、经济、机械、建筑；本段仅列沿革。", ["b0064"], {"institution_type": "school", "location": "天津"}, "defer"),
    ("094", "institution", "sichuan-tongsheng-shifan", "四川通省师范学堂", "1909年开设图工科，手工教员为大岛宏公；本段仅列沿革。", ["b0064"], {"institution_type": "school", "location": "四川"}, "defer"),
    ("095", "institution", "lianghu-shifan", "两湖师范学堂", "开设图画手工专修科，手工教员为张焯、汪瑞生；本段仅列沿革。", ["b0064"], {"institution_type": "school", "location": "两湖"}, "defer"),
    ("096", "institution", "liangguang-youxue", "两广优级师范", "开设图画手工专修科，手工教员为两江师范图工科毕业生沈企侨；本段仅列沿革。", ["b0064"], {"institution_type": "school", "location": "两广"}, "defer"),
    ("097", "term", "tugao-huihua-ke", "图稿绘画科", "癸卯学制中实业学堂的专门科别，培养艺术性设计人才；中等工业学堂设图稿绘画科，实习科目含配景法、解剖大意、工艺史、建筑沿革、绘画、应用化学大意、各种工艺品图样与实习。", ["b0050", "b0051"], {"term_original": "图稿绘画科", "term_zh": "图稿绘画科", "definition": "清末实业学堂中培养工艺品图样设计人才的科别"}, "approve"),
    ("098", "term", "yijiang", "意匠", "从日本移入汉语的设计用语，见于张之洞论中学堂图画教育“俾得练习意匠”与清末课程；本来源同时记其作为日本术语移入汉语。", ["b0087", "b0064"], {"term_original": "意匠", "term_zh": "意匠", "definition": "工艺与图样的构思、设计意匠"}, "approve"),
    ("099", "event", "zhongfa-zhanzheng", "中法战争", "1884—1885年中法战争，作者称此后的中法战争、中日甲午战争使张之洞进一步认识到人才培养是自强之道的首要任务。", ["b0011"], {}, "approve"),
    ("100", "institution", "jingshi-yitu-xuetang", "京师艺徒学堂", "清末京师艺徒教育机构，教授工艺的日本教习达21人；本段仅列师资情况。", ["b0086"], {"institution_type": "school", "location": "北京"}, "defer"),
    ("101", "institution", "shiye-buxi-putong-xuetang", "实业补习普通学堂", "癸卯学制中招收已从事或欲从事各种实业儿童的机构，工业科设物理、化学、图画、模型、几何、制图、图稿、力学、材料、工具、制作等科目。", ["b0052"], {"institution_type": "school", "active_period": "1903—"}, "approve"),
    ("102", "institution", "shiye-jiaoyuan-jiangxisuo", "实业教员讲习所", "癸卯学制中培养实业学堂、实业补习学堂、艺徒学堂教员的机构，完全科分金工、木工、染织、窑业、应用化学、工业图样六科，简易科分金工、木工、染色、机织、陶器、漆工六科。", ["b0052"], {"institution_type": "school", "active_period": "1903—"}, "approve"),
    ("103", "person", "yao-xiguang", "姚锡光", "1898—1903年赴日本考察学务的官员之一，回国后出版《东瀛学校举概》；本段仅列名。", ["b0084"], {"occupation": "官员、学务考察者"}, "defer"),
    ("104", "person", "wu-rulun", "吴汝纶", "1898—1903年赴日本考察学务的学者之一，回国后出版《东游丛录》；本段仅列名。", ["b0084"], {"occupation": "学者、教育家"}, "defer"),
    ("105", "person", "zhang-jian", "张謇", "1898—1903年赴日本考察学务的官员之一；本段仅列名。", ["b0084"], {"occupation": "实业家、教育家"}, "defer"),
    ("106", "person", "genri-kanno", "亘理宽之助", "两江师范图画手工科日籍教习，教授西画、用器画、图案画；本段仅列名。", ["b0064"], {"nationality": "日本", "occupation": "图画教习"}, "defer"),
    ("107", "person", "shiomi-kyo", "盐见竟", "两江师范图画手工科日籍教习，教授西画、用器画、图案画；本段仅列名。", ["b0064"], {"nationality": "日本", "occupation": "图画教习"}, "defer"),
    ("108", "person", "ichiko-seiho", "一户清方", "两江师范图画手工科日籍手工教习；本段仅列名。", ["b0064"], {"nationality": "日本", "occupation": "手工教习"}, "defer"),
    ("109", "person", "sugita-minoru", "杉田稔", "两江师范图画手工科日籍手工教习；本段仅列名。", ["b0064"], {"nationality": "日本", "occupation": "手工教习"}, "defer"),
    ("110", "person", "ansei-kazuo", "安成一雄", "天津北洋优级师范图画手工科日籍手工教员；本段仅列名。", ["b0064"], {"nationality": "日本", "occupation": "手工教习"}, "defer"),
    ("111", "person", "he-xianliang", "何贤梁", "天津北洋优级师范图画手工科手工教员，福建船政学堂毕业生；本段仅列名。", ["b0064"], {"occupation": "手工教习"}, "defer"),
    ("112", "person", "matsunaga-saburo", "松长三郎", "直隶高等工业学堂图绘科日籍专家；本段仅列名。", ["b0059"], {"nationality": "日本", "occupation": "图绘科专家"}, "defer"),
    ("113", "person", "yasuda-otokichi", "安田乙吉", "湖南醴陵磁业学堂日籍技师；本段仅列名。", ["b0084"], {"nationality": "日本", "occupation": "陶瓷技师"}, "defer"),
    ("114", "person", "baba-umekichi", "马场梅吉", "湖南醴陵磁业学堂日籍教员；本段仅列名。", ["b0084"], {"nationality": "日本", "occupation": "教员"}, "defer"),
    ("115", "publication", "zouding-shifan-xuetang-zhangcheng", "奏定师范学堂章程", "1904年张之洞等编订的师范学堂章程，采用三江师范学堂经验；本段仅提及章程名。", ["b0063"], {}, "defer"),
    ("116", "publication", "zouding-renyong-jiaoyuan-zhangcheng", "奏定任用教员章程", "癸卯学制中规定教员任用的章程，允许延聘外国教师充选；本段仅提及章程名。", ["b0086"], {}, "defer"),
]

CLAIMS = [
    ("001", "interpretive_claim", "洋务运动主观上为挽救清王朝封建统治，客观上顺应中国近代化潮流，通过厂矿企业与新式学堂促进了中国资本主义发展。", ["b0004", "b0005"], "tentative", "b0004明确“主观愿望和根本出发点”与“客观上”两层评价；b0005称洋务教育为近代中国资产阶级教育的发轫。"),
    ("002", "interpretive_claim", "郑观应主张“大兴工艺”，提出设工艺专科、开工艺学堂、派人游学各国、设博览会与劝工场四策。", ["b0009", "b0010"], "tentative", "b0010以引号整段列出四策原文。"),
    ("003", "interpretive_claim", "张之洞主张道艺不可偏废，设工艺学堂培养工师与匠目，并在1901年与刘坤一会奏中把设工艺学堂列为劝工之首。", ["b0011", "b0012"], "tentative", "b0011引《劝学篇》工师/匠首二分；b0012引1901年会奏“一曰设工艺学堂”。"),
    ("004", "interpretive_claim", "教会工艺教育兼具文化侵略与宗教渗透性质，同时充当中西文化交流桥梁，对清末教育近代化起催化作用。", ["b0015", "b0016", "b0019"], "tentative", "b0015并列“文化侵略”与“催化剂”；b0019称其不同于师徒制、具近代化教育特性。"),
    ("005", "interpretive_claim", "上海土山湾工艺院木作部“每制一器，先令打样，绘成精密之图样，然后交由木工场依样制作”，显示教学与生产中已出现设计与制作的分离。", ["b0029", "b0030"], "tentative", "b0030引工艺院木作部规则，并下判断“已开始尝试设计与制作的分离”。"),
    ("006", "historical_claim", "癸卯学制是中国近代第一个被实施的学制，标志中国封建传统学校的结束与教育近代化的开始。", ["b0048"], "tentative", "b0048明言“中国近代第一个被实行的学制”。"),
    ("007", "interpretive_claim", "两江师范学堂图画手工科1906—1910年办两届、毕业生69人，是中国第一辈艺术与设计教育师资的来源。", ["b0064"], "tentative", "b0064列两届、69人及吕凤子、姜丹书、吴溉亭等。"),
    ("008", "interpretive_claim", "晚清工艺教育的进步意义包括：学校化取代师徒制、国家制度规范专业与层次、注意工艺设计与科技联系、认识艺术性设计与技能性制作的分工。", ["b0067", "b0068", "b0069", "b0070", "b0071"], "tentative", "b0068—b0071逐条展开四点。"),
    ("009", "interpretive_claim", "晚清工艺教育受陈旧经济制度、落后生产方式、贫弱商品经济、腐朽政治体制与外来资本主义侵略制约，并受日本化模仿的局限，发展举步维艰。", ["b0072", "b0074", "b0075", "b0077", "b0078", "b0079", "b0080", "b0082", "b0087"], "tentative", "b0072总述；b0074—b0075经济与经费；b0077—b0080观念；b0082—b0087日本化。"),
    ("010", "interpretive_claim", "晚清工艺教育盲目模仿日本未能成功，原因在于未真正消化外来经验、生搬硬套，且未从本国经济实力、社会基础与文化背景出发。", ["b0083", "b0084", "b0085", "b0086", "b0088"], "tentative", "b0088给出两条原因，并以日本明治维新后的国力与学制成熟作对比。"),
    ("011", "interpretive_claim", "洋务派与洋务运动不能画等号：投身洋务运动的除洋务派官僚外，还包括早期资产阶级维新人士，二者构成洋务运动的左右两翼，根本出发点不同。", ["b0008"], "tentative", "b0008明言“洋务派与洋务运动不能画等号”，并区分洋务派官僚与早期维新人士的动机。"),
    ("012", "historical_claim", "张之洞论中学堂图画教育：习图画者当就实物模型图谱教自在画，俾得练习意匠，兼讲用器画之大要，以备他日绘画地图、机器图及讲求各项实业之初基。", ["b0064"], "tentative", "b0064引张之洞癸卯学制中学堂图画课程规定；该引文直接关系设计教育目的。"),
    ("013", "interpretive_claim", "在女工领域，家庭手工艺的半职业、半休闲性质使其不受行会严格控制，师徒制首先在这里被打破，出现具有工艺学堂雏形的女工传习所。", ["b0032"], "tentative", "b0032明确“中国手工艺师徒制在该领域首先被打破”。"),
]

HEADING_BLOCKS = {"b0001", "b0002", "b0003", "b0014", "b0020", "b0022", "b0024", "b0031", "b0040", "b0045", "b0054", "b0056", "b0066", "b0073", "b0076", "b0081"}
BLOCK_REASONS = {
    "b0060": "山东官办工艺局114所为统计数字，已由 su-22 承载；无独立对象可立目。",
}


def sha256_file(path: Path) -> str:
    raw = path.read_bytes().replace(bytes((13, 10)), bytes((10,)))
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def main() -> int:
    source_map_path = PACKAGE / "source-map.jsonl"
    blocks = {}
    order = []
    with source_map_path.open(encoding="utf-8-sig") as handle:
        for line in handle:
            if not line.strip():
                continue
            item = json.loads(line)
            blocks[item["block_id"]] = item
            order.append(item["block_id"])

    records = []
    block_candidates: dict[str, list[str]] = {}
    line_span = lambda ids: (min(blocks[b]["line_start"] for b in ids), max(blocks[b]["line_end"] for b in ids))
    for suffix, unit_type, slug, title, summary, block_ids, fields, decision in UNITS:
        missing = [b for b in block_ids if b not in blocks]
        if missing:
            raise SystemExit(f"unknown blocks for {slug}: {missing}")
        start, end = line_span(block_ids)
        cid = f"{DOC_ID}:cand-unit-{suffix}"
        record = {
            "candidate_id": cid,
            "origin_type": "source",
            "origin_ref": SOURCE_REL,
            "candidate_type": "unit",
            "payload": {
                "knowledge_match": {"status": "novel", "target_refs": [], "notes": "本工作区 04-knowledge 为空模板，检索后未发现同名知识元；不继承父仓库知识。"},
                "unit_type": unit_type,
                "proposed_slug": slug,
                "title": title,
                "summary": summary,
                "source_span": {"line_start": start, "line_end": end, "block_ids": block_ids},
                "proposed_fields": fields,
            },
            "evidence_refs": [f"{SOURCE_REL}#L{start}-L{end}"],
            "state": "needs_evidence",
            "decision": {"status": "pending", "reason": None, "decided_by": None, "decided_at": None},
            "review_intent": decision,
            "created_at": NOW,
            "updated_at": NOW,
        }
        records.append(record)
        if decision != "reject":
            for b in block_ids:
                block_candidates.setdefault(b, []).append(cid)

    for suffix, claim_type, text, block_ids, confidence, support in CLAIMS:
        missing = [b for b in block_ids if b not in blocks]
        if missing:
            raise SystemExit(f"unknown blocks for claim {suffix}: {missing}")
        start, end = line_span(block_ids)
        cid = f"{DOC_ID}:cand-claim-{suffix}"
        record = {
            "candidate_id": cid,
            "origin_type": "source",
            "origin_ref": SOURCE_REL,
            "candidate_type": "claim",
            "payload": {
                "knowledge_match": {"status": "novel", "target_refs": [], "notes": "本工作区 claim-registry 为空，检索后未发现同名断言；不继承父仓库断言。"},
                "claim_text": text,
                "claim_scope": "interpretation" if claim_type == "interpretive_claim" else "historical",
                "source_span": {"line_start": start, "line_end": end, "block_ids": block_ids, "chapter": "第一章"},
                "proposed_confidence": confidence,
                "support_note": support,
            },
            "evidence_refs": [f"{SOURCE_REL}#L{start}-L{end}"],
            "state": "needs_evidence",
            "decision": {"status": "pending", "reason": None, "decided_by": None, "decided_at": None},
            "review_intent": "approve",
            "created_at": NOW,
            "updated_at": NOW,
        }
        records.append(record)
        for b in block_ids:
            block_candidates.setdefault(b, []).append(cid)

    with (PACKAGE / "candidate-ledger.jsonl").open("w", encoding="utf-8", newline=NL) as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + NL)

    with source_map_path.open("w", encoding="utf-8", newline=NL) as handle:
        for block_id in order:
            item = blocks[block_id]
            refs = sorted(set(block_candidates.get(block_id, [])))
            item["candidate_refs"] = refs
            if refs:
                item["no_candidate_reason"] = None
            elif block_id in HEADING_BLOCKS:
                item["no_candidate_reason"] = "标题块，无独立候选；由所属语义单元承载。"
            elif block_id in BLOCK_REASONS:
                item["no_candidate_reason"] = BLOCK_REASONS[block_id]
            else:
                item["no_candidate_reason"] = "背景/过渡叙述，无可独立立目的实体或断言；由对应语义单元承载。"
            handle.write(json.dumps(item, ensure_ascii=False) + NL)

    manifest = json.loads((PACKAGE / "manifest.json").read_text(encoding="utf-8-sig"))
    manifest["coverage"]["blocks_without_candidate_review"] = 0
    manifest["stage"] = "candidates_ready"
    manifest["candidate_counts"] = {
        "total": len(records),
        "by_type": {"unit": len(UNITS), "claim": len(CLAIMS)},
    }
    for name in ("source-map.jsonl", "semantic-units.jsonl", "candidate-ledger.jsonl", "summary.md"):
        manifest["output_hashes"][name] = sha256_file(PACKAGE / name)
    (PACKAGE / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + NL, encoding="utf-8", newline=NL)

    summary = ("# 处理摘要（步骤 2–4）" + NL + NL +
               f"- doc_id：`{DOC_ID}`" + NL +
               "- profile：`compact-v4`" + NL +
               "- 状态：`running`（步骤 4 完成，步骤 5 未执行）" + NL +
               f"- 覆盖：{len(blocks)}/{len(blocks)} 块；{manifest['coverage']['scope_lines_total']}/{manifest['coverage']['scope_lines_total']} 行；unread 0。" + NL +
               f"- 语义单元：32 条。" + NL +
               f"- 候选：{len(records)} 条（unit {len(UNITS)}、claim {len(CLAIMS)}），全部 `needs_evidence` / `pending`。" + NL +
               NL + "## 边界" + NL + NL +
               "- 本工作区 `04-knowledge` 为空模板，知识匹配按工作区内检索记为 `novel`，不继承父仓库知识。" + NL +
               "- 原始章节只读，未改写。" + NL +
               "- 图版未视觉核验；图版判断仅依据图注与正文。" + NL +
               "- b0027、b0034、b0062、b0082 出现句末断行，后续文本不在本文件内，未补写。" + NL +
               "- 本摘要不构成语义验收，也不表示候选已裁决或写入 `04-knowledge`。" + NL)
    (PACKAGE / "summary.md").write_text(summary, encoding="utf-8", newline=NL)
    manifest["output_hashes"]["summary.md"] = sha256_file(PACKAGE / "summary.md")
    (PACKAGE / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + NL, encoding="utf-8", newline=NL)

    print(json.dumps({"candidates": len(records), "units": len(UNITS), "claims": len(CLAIMS),
                      "blocks_with_candidates": len(block_candidates)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
