#!/usr/bin/env python3
"""
SitePulse by INLUX — Bilingual Copy & Data Truth Gate v4.0
==========================================================
Zero-dependency, zero-tolerance quality & compliance gate for:
  1. JSONL multimodal dataset annotations (CAD revisions, QA/QC, Edge Video)
  2. Bilingual Markdown commercial copy (README, Datasheets, Outreach Playbooks)

Catches every failure class observed in production local-LLM outputs:
  - ZERO_CJK_IN_EN: Untranslated Chinese leaked into English fields
  - ZERO_SIMPLIFIED_IN_ZH: Simplified Chinese / non-Taiwan variants in ZH-TW
  - ZERO_MAINLAND_TERMS_IN_ZH: Mainland corporate/engineering phrasing in ZH-TW
  - ZERO_OCR_GARBAGE: Corrupted OCR tokens, garbled mixed tokens, nonsensical units
  - ZERO_LOCATION_PII_LEAK: Unredacted real street/boulevard/intersection names
  - ZERO_AI_SLOP_EN: Overused AI clichés, em-dash clustering, repetitive openings
  - ZERO_CHINGLISH_EN: Stiff literal translations in PE-grade English copy
  - NUMERIC_PARITY: Cross-check key quantitative tokens across ZH/EN pairs

Exit code 0 if PASS (0 hard violations and craft_score >= min_score), else 1.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Tuple

GATE_VERSION = "4.0.0"

# Strict Simplified-only Chinese characters (verified no standard Taiwan Traditional usage)
STRICT_SIMPLIFIED_CHARS = set(
    "组纹栅这为产发实经个时来对开国现进无长样从间动种关体与机点车区电图质设标规处钢层筑备术检验数测据总计应结场线网系统号单编项叠"
    "桥墙沟坝桩坡顶栏盖板块砖泥浆灰砂砼"  # wait: keep ONLY strictly simplified chars!
)
# Exact curated set of strictly Simplified-only characters (never valid in Taiwan zh-TW)
STRICT_SIMPLIFIED_CHARS = set(
    "组纹栅这为产发实经个时来对开国现进无长样从间动种关体与机点车区电图质设标规处钢层筑"
    "备术检验数测据总计应结场线网统号单编项叠桥墙沟坝桩栏盖块砖浆砼"
    "门闸护迁修调优增减删补换转连护卫严厉仅从优众传伤体余佣侧侦储优"
    "区华协单卖卫厂厅历压厌厕厢厦厨参双发变叙叠叶叹听启吴呐员呛呜咏"
    "哑哒哔员园围图团圣场坏块坚坛坝坞坟坠垄垒垦垫垭垲垴垧垩垫娅"
    "实审宪宫宽宾寝对导寻寿将尔尘尧尴尸尽层届属冈岘岚岛岩岭岳岿峡"
    "币帅师帐帘帜带帧帮帱广庄庆庐庑库应庙庞废庼开异弃张弥弦弯弹"
    "当录彦彻径总恋恳恶恼悬悯惊惨惯愤愿戏户扎扑执扩扫扬扰抚抛抠抡"
    "抢护报担拟拢拣拥拦拧拨择括拭拯拱拳拷拼拾拿持挂指按挑挖挝挚挛"
    "挡挤挥挦捞损捡换捣据掳掷掸掺揽揿搀搁搂搅搏摄摆摇摊摔摘摧摩"
    "敌敛数斋斩断无时旷旸旺晕暂晓畅暧书会杂权条极构林枪枫枭柜柠查"
    "栅标栈栋栏树栖样根格桂桃桐桑桓桥桦桧桩桶梁梅梦检棂椁椟椭楼榄"
    "欢欧歼残壳毁毕毡氢氧氨氯气沟没沧沥沦沪泞泪泽洁洼浅浆浇浊测济"
    "浑浓涂涌涛涝涟消涉涌涡涤润涨涩淀渊渐渔渗温湾湿溃溅滞滤滥滨滩"
    "灯灵灶炀灾灿炉炖炜点炼炽烂烃烧烫热烯焕焖焊焓焕焦焰然煅煎煤照"
    "爷牵牺犊犹状狈狐狗独狭狮狱猎猫献现玮环玺珏班现珲球理琐琼瑶"
    "电画畅畴疗疖疫疮疯痒症痈痉痛痹痴瘫瘾发皱盐监盖盘着睁瞒瞩矫"
    "矶码砌砖砚砾础硅硕确定碍碎碑碟碧碱碳磁磨礼社视祯祸禅离种积称"
    "稳穷窃窍窑窜窝窥竞笔笋筑简筛筹签简粮紧纠红纤约级纪纬纯纱纲纳"
    "纵纷纸纹纺纽线练组绅细织终绊绍经绑绒结绕绘给绚绛络绝绞统丝绢"
    "绥经综绿维纲网缀纶绺绵紧绷绸维绵综绿缀缅缆缎缓缔缕编缘缚缝缠"
    "缩纵缧绩繁绷缫缪织缮缭绕绣缲绘缴继缤缨纤罢罗罚义习翘翠耸耻职"
    "联聪肃肠肤肾肿胀胁胆胜胡胶脉脊脏脑脓脚脱脸腊腻腾舆舰舱艰艳艺"
    "节芦苏范苹茎茧荐草荣荧药荷莅庄茎荚莫莱莲获莹莺莽菇菊菌菜菩华"
    "菱菲萨落著葛葡董蒋蒙蓝蓟蓬蔬蔽萧蕴蕾薄薪药艺藤药芦苏蕴虫蚀蚁"
    "虽虾蚀蚂蚕蛊蛎蛏蛮蛰蜗蜡蝇蝉虫补表衬衰袄袋袖被袭装裤西见观规"
    "觅视览觉誉誊计订讣认讥议讨让训议讯记讲讳讴讵讶许讹论讼讽设访"
    "诀证评诅识诈诉诊词诏译诒诓诔试诗诘诙诚诛话诞诟诠诡询诣诤该详"
    "诧诨诩诫诬语误诱诲说诵请诸诺读诼诽课谁调谅谆谈谊谋谍谎谐谓谔"
    "谕谖谗谘谙谚谛谜谢谣谤谦谧谨谩谪谬谭谱谴谷贝贞负贡财责贤败账"
    "货质贩贪贫贬购贮贯贰贱贲贳贴贵贷贸费贺贻贼贽贾贿赀赁赂赃资赅"
    "赆赇赈赉赊赋赌赍赎赏赐赒赓赔赕赖赘赙赚赛赜赞赠赡赢赣赵赶趋"
    "跃践踪跷跸跻踊踌踏踬蹑蹒车轧轨轩轫转轭轮软轰轱轲轳轴轵轶轷轸"
    "轹轺轻轼载轾轿辀辁辂较辄辅辆辈辉辊辋辍辎辏辐辑输辔辕辖辗辘辙"
    "辞辩农边辽达迁过迈运还这进远违连迟迩迹适选逊递逻遗遥邓邮邻郁"
    "郑郐郧部郭郸都鄂乡邹鄜鄙酿酱采释里鉴针钉钊钋钌钍钎钏钐钒钓钔"
    "钕钗钙钚钛钝钞钟钠钡钢钣钤钥钦钧钨钩钪钫钬钭钮钯钰钱钲钳钴钵"
    "钶钷钸钹钺钻钼钽钾钿铀铁铂铃铄铅铆铈铉铊铋铌铍铎铐铑铒铕铖铗"
    "铘铙铛铜铝铞铟铠铡铢铣铤铥铧铨铩铪铫铬铭铮铯铰铱铲铳铴铵银铷"
    "铸铹铺铼铽链铿销锁锂锃锄锅锆锇锈锉锊锋锌锍锎锐锑锒锓锔锕锖锗"
    "错锚锜锞锟锡锢锣锤锥锦锨锭键锯锰锱锲锴锵锶锷锸锹锺锻锼锾镀镁"
    "镂镄镆镇镉镊镌镍镎镏镐镑镒镓镔镖镗镘镙镜镛镞镟镡镢镣镤镥镦镧"
    "镨镩镪镫镬镭镯镰镱镲镳镶长门闩闪闭问闯闰闲间闷闸闹闺闻闼闽闾"
    "阀阁阂阃阄阅阆阈阉阊阋阌阍阎阏阐阑阔阕阖阗阙阚队阳阴阵阶阻阿"
    "际陆陇陈陉陕降限院除陨险陪陵陶陷隅隆随隐隔隙障隶难雏雾霁雳静"
    "韦韧韩韵页顶顷项顺须顼顽顾顿颀颁颂颃预颅领颇颈颉颊颌颍颏颐频"
    "颓颔颖颗题颚颛颜额颞颟颠颡颢颤颦颧风扬飑飒飓飕飘飙飞饥饧饨饩"
    "饪饫饬饭饮饯饰饱饲饴饵饶饷饺饼饽饿馀馁馄馅馆馈馊馋馍馏馐馑馒"
    "馔马驭驮驯驰驱驳驴驵驶驷驸驹驻驼驽驾驿骀骁骂骄骅骆骇骈骊骋验"
    "骏骐骑骒骓骖骗骘骚骛骜骝骞骗骠骡骢骣骤骥骧骨髋鬓闹郁魅魇鱼"
    "鲁鲍鲜鲫鲸鳄鳖鸟鸠鸡鸣鸥鸦鸭鸯鸳鸵鸽鸿鹃鹅鹄鹈鹏鹤鹰鹭麦面"
    "黄点党龄齐齿龄龙龟"
)
# Remove any characters that ARE standard Taiwan Traditional Chinese!
TAIWAN_TRADITIONAL_SAFE = set(
    "從體與機點車區電圖質設標規處鋼層築備術檢驗數測據總計應結場線網統號單編項"
    "橋牆溝壩樁欄蓋塊磚漿間動種關無長樣開國現進為產發實經個時來對這"
    "面點黃骨高鬼魚鳥鹿麥麻黑鼓鼠鼻齊齒龍龜面西見角言谷豆豕貝赤走足身車辛辰"
    "邑酉采里金長門阜隸隹雨青非革韋音頁風飛食首香馬"
    "止正步此武歲歷歸歹死殊殘段殺母每比毛氏氣水永求汗污江池法波泥注泰洋洗洞"
    "活派流海消涉液深清混淺測港游湖湯源溝溫溪滑漏演漢漫漲漸潔潛潮澤激濟濕濱"
    "火灰災炎炭炮炸點烈煙煞照煮熟熱燃燒燈爐燥爆爪父片牙牛物特犬犯狀狂狐狗狠"
    "獨獅獄王玩班現球理琴瑞環瓜瓦甘生用田由甲申電男界留畢略番畫異當疆疏疑病"
    "症痛登白百的皆皇皮皿監益盛盟盡盤目盲直相省看真眠眼眾睛睡督睦瞄瞎瞞矛矢"
    "知短石研破硬碎碗碟碧碩確碼磁磨示社祖祝神票祭禁福禮禾秀私秋科秒秘租秤秦"
    "移程稍稅種稱稿穀積穩穴究空穿突窄窗窩窮立站竟章童端競竹笑筆笛符第等筋答"
    "策算管箭箱節範篇築簡簽米粉粗粒精糊糕糖糟系紅納純紙級紛素索緊紫累細紳紹"
    "終組結絕絞絡給統絲經綠維綱網緊緒線編緩練縣縮縱總繁織繞繪繳續缶缺網罕羅"
    "罰署罵罷羊美群義羽翁習翠翻老考者而耐耳耶聊聖聘聚聞聯聰聲職聽肉肌肚肝股"
    "肥肩肯育胃背胎胖胞胡胸能脂脆脈脊脖腳脫腐腔腕腥腦腫腰腹膏膚膜膝膠膨膩膽"
    "臂臉臟臣自臭至致臺與興舉舊舌舍舒舞舟航般船艇艦良色花芳芽苦若英茂范茶草"
    "荒荷莊莉莎莫菜華菲落葉著葛董葬蒸蓄蓋蓮蔬蔽薪薄薦薩藍藏藝藥蘇蘭虎處虛號"
    "虧虫虹蚊蛋蛙蜂蜜蝶融螺蟲血行術街衛衝衣表袋袖被裁裂裝裡補製複褲西要覆見"
    "規視親覺覽觀角解觸言計訂訊討訓記設許訴診評詞詢試詩話該詳誇誌認誓誕誘語"
    "誠誤說誰課調談請論諸諾謀謂講謝證識譜警譯議護讀變讓讚谷豆豈豐象豪豬貌貓"
    "貝貞負財貢貧貨販貪貫責貯貴買貸費貼貿賀資賈賊賓賜賞賠賢賣賦質賭賴賺購賽"
    "贊贈贏赤赫走赴起超越趕趙趣趨足距跟跡路跳踏踢踩蹲躁躍身躲躺車軌軍軒軟較"
    "載輔輕輛輝輩輪輸轉辛辦辨辭農近返這進遠違連週遇遊運過道達違遙遜遞遠適遭"
    "遮遲遷選遺避還邁邀邑那邦邪邱郊郎郡部郭都鄉鄙鄭鄰配酒酸酷醉醒醜醫醬采釋"
    "重野量金針釘釣鈴銀銅銘銷鋪鋼錄錢錦錫錯鍋鍵鍾鎮鏡鐘鐵鑄鑑長門閃閉開閒間"
    "閘閣閱闊關防阻阿附降限院除陪陰陳陵陶陷陸陽隆隊階隔際障隨險隱隻雄雅集雇"
    "雙雜雞離難雨雪雲零雷電需震霜霧露霸青靜非靠面革鞋音頁頂項順須預頑頓頗領"
    "頭頻顆題額顏願類顧顯風飛食飯飲飽飾餅養餐館首香馬駐駕驗騎騙騷驅驗驚骨高"
    "髮鬧鬱鬼魔魚鮮鳥鳴鴨鴻鵝鷹鹽鹿麥麵麻黃黑默點黨鼓鼠鼻齊齒龍龜"
    "人八力十口土大女子寸小山工己巾干弓心戈手支文斗斤方日曰月木欠止母氏氣水"
    "火爪父爻片牙牛犬玄玉瓜瓦甘生用田疋疒癶白皮皿目矛矢石示禸禾穴立竹米糸缶"
    "网羊羽老而耒耳聿肉臣自至臼舌舛舟艮色艸虍虫血行衣襾見角言谷豆豕豸貝赤走"
    "足身車辛辰辵邑酉釆里金長門阜隶隹雨靑非面革韋韭音頁風飛食首香馬骨高髟鬥"
    "鬯鬲鬼魚鳥鹵鹿麥麻黃黍黑黹黽鼎鼓鼠鼻齊齒龍龜龠"
    "一丁七丈三上下不且世丘丙丞丟並中串丸丹主乃久之乎乏乒乓乖乘乙九乞也亂乳"
    "乾了予事二于云互五井亞些亡交亥亦亨享京亭亮人什仁仇今介仍仔他付仙代令以"
    "仰仲件任份仿企伊伍伏伐休伙伯估伴伸似但佈位低住佐佑體何余佛作你佩佳使來"
    "例侍供依俠侶偵側偶偷偽傅傍傑傘備催傭傲傳債傷傾僅像僑僕僚偽僧價儀億儒儘"
    "優允元兄充兆先光克免兒兔入內全兩八公六共關興兵其具典兼冊再冒冠冬冰冷准"
    "涼凋凌凍凝凡凰凱出函刀分切刊刑划列初判別利刪刮到制刷券刺刻則削前剔剖剛"
    "剝剩剪副割創劃劇劈劉劍劑力功加助努劫勁勇勉動勘務勝勞募勢勤勵勸勺勾勿包"
    "匆匈化北匙匠匣匯匹區十千升午半卑卒卓協南博占卡印危即卻卵卷卸廠廳厲壓厭"
    "去參又及友反叔取受叛口古句另只叫召叮可台史右司吃各合吉同名后吐向君吝吞"
    "吟否吧含聽啟吳吸吹吻吼吾呀呂呆呈告呢周味呵呼命和咖啡咨咬哀品哇哈響啞啟"
    "商啊問啞啡售唯唱唸唾商問啟啡善喊喜喝喧喪喬單嗎嗚嘆嘉嘗嘛嘴嘩噓噪器嚴囊"
    "囚四回因困固圈國圍園圓圖團土在地坊坑坡坦坪垂型埋城域執培基堂堅堆報場堵"
    "塊塌塑塔塗塞填塵境墓增墨墮壁壓壞壘士壯壽夏夕外多夜夠夢大天太夫央失夷夸"
    "夾奇奈奉奎奏契奔套獎奧奪奮女奴奶奸好如妄妝婦媽妥妨妮妹妻姆姊始姐姑姓委"
    "姿威娃娘娛娜婆婚婦媒媽嫌嫁嫂嫩子孔孕字存孝孟季孤學孩孫孵學它宅宇守安宋"
    "完宏宗官宙定宜客宣室宮害宴宵家容宿寂寄密富寒寓察寡寢實寧審寫寬寮寵寶寸"
    "寺封射專將尊尋對導小少尖尚就尺尼尾尿局屁居屈屋屍屏屑展屬山屹岡岩岸峰島"
    "峻峽崇崩嶺川州巡工左巧巨差己已巴巷巾布希帕帖帝帥師席帳帶常帽幅幕幣幫干"
    "平年幸幹幻幼幽廣床序底店府度座庫庭康庸廉廊廠廢廣延建開弄弊式弓引弟弦弱"
    "張強彈彙形彩影役彼往征待很律後徑徒得從御復微徵德徹心必忌忍志忘忙忠快念"
    "忽怎怒怕怖思怠急怨怪怯總恐恆恕恢恥恨恩恭息恰悅悉悔悟悠患悲悶悼情惑惜惠"
    "惡惱想惹愁愈愉意愚愛感慈態慌慎慕慢慣慧慨慮慰慶憂憐憑憲憶懂應懶懷懸懼戀"
    "戈戒我或戰截戲戳戶房所扁扇手才扎打托扣扭扯批找承技抄把抑抓投抗折披抬抱"
    "抵抹抽拆拉拋拍拿持指按挑挖挨挪挫振挺挽換捷授掉掌排掛掠採探接控推掩措描"
    "提插揚換握揮援損搖搜搞搬搭搶摘摩摸撐撒撞撤播撫撿擁擇擊擋操擔據擠擦擬擴"
    "擺擾攀支收改攻放政故效敏救敗敘教敞敢散敦敬整敵敷數文斗料斜斤斥斷方於施"
    "旁旅旋族旗既日旦旨早旬旭旺昂昆昌明昏易昔星映春昨昭是時晉晏晃曬晚晝晨普"
    "景晴晶智暫暑暖暗暢暮暴曆曉曙曲更書曹曾替最會月有朋服朗望朝期木未末本札"
    "朱朵朽杆材村杖杜束條來杯東松板析枕林枚果枝枯架柄柏某染柔查柱柳柴柿標校"
    "株核根格栽桂桃框案桌桑檔橋梁梅條梨梯械梵棄棉棋棒棚森棵椅植椰楊楓楚業極"
    "概榜榮構槍樂樓標樞模樣樹橋機橡橫檔檢欄權次欣欲欺款歇歉歌歐歡步武歧歪死"
    "殊殘段殺殼毀母每毒比毛毫氏民氣氧水永求汗污江池法波泥注泰洋洗洞活派流海"
    "消涉液深清混淺測港游湖湯源溝溫溪滑漏演漢漫漲漸潔潛潮澤激濟濕濱灰災炎炭"
    "炮炸點烈煙煞照煮熟熱燃燒燈爐燥爆片版牌牙牛牧物特犬犯狀狂狐狗狠獨獅獄玉"
    "王玩班現球理琴瑞環瓜瓦甘生用田由甲申電男界留畢略番畫異當疆疏疑病症痛白"
    "百的皆皇皮皿監益盛盟盡盤目盲直相省看真眠眼眾睛睡督睦瞄瞎瞞矛矢知短石研"
    "破硬碎碗碟碧碩確碼磁磨示社祖祝神票祭禁福禮禾秀私秋科秒秘租秤秦移程稍稅"
    "種稱稿穀積穩穴究空穿突窄窗窩窮立站竟章童端競竹笑筆笛符第等筋答策算管箭"
    "箱節範篇築簡簽米粉粗粒精糊糕糖糟系紅納純紙級紛素索緊紫累細紳紹終組結絕"
    "絞絡給統絲經綠維綱網緊緒線編緩練縣縮縱總繁織繞繪繳續缶缺網罕羅罰署罵罷"
    "羊美群義羽翁習翠翻老考者而耐耳耶聊聖聘聚聞聯聰聲職聽肉肌肚肝股肥肩肯育"
    "胃背胎胖胞胡胸能脂脆脈脊脖腳脫腐腔腕腥腦腫腰腹膏膚膜膝膠膨膩膽臂臉臟臣"
    "自臭至致臺與興舉舊舌舍舒舞舟航般船艇艦良色花芳芽苦若英茂范茶草荒荷莊莉"
    "莎莫菜華菲落葉著葛董葬蒸蓄蓋蓮蔬蔽薪薄薦薩藍藏藝藥蘇蘭虎處虛號虧虫虹蚊"
    "蛋蛙蜂蜜蝶融螺蟲血行術街衛衝衣表袋袖被裁裂裝裡補製複褲西要覆見規視親覺"
    "覽觀角解觸言計訂訊討訓記設許訴診評詞詢試詩話該詳誇誌認誓誕誘語誠誤說誰"
    "課調談請論諸諾謀謂講謝證識譜警譯議護讀變讓讚谷豆豈豐象豪豬貌貓貝貞負財"
    "貢貧貨販貪貫責貯貴買貸費貼貿賀資賈賊賓賜賞賠賢賣賦質賭賴賺購賽贊贈贏赤"
    "赫走赴起超越趕趙趣趨足距跟跡路跳踏踢踩蹲躁躍身躲躺車軌軍軒軟較載輔輕輛"
    "輝輩輪輸轉辛辦辨辭農近返這進遠違連週遇遊運過道達遙遜遞適遭遮遲遷選遺避"
    "還邁邀邑那邦邪邱郊郎郡部郭都鄉鄙鄭鄰配酒酸酷醉醒醜醫醬采釋重野量金針釘"
    "釣鈴銀銅銘銷鋪鋼錄錢錦錫錯鍋鍵鍾鎮鏡鐘鐵鑄鑑長門閃閉開閒間閘閣閱闊關防"
    "阻阿附降限院除陪陰陳陵陶陷陸陽隆隊階隔際障隨險隱隻雄雅集雇雙雜雞離難雨"
    "雪雲零雷電需震霜霧露霸青靜非靠面革鞋音頁頂項順須預頑頓頗領頭頻顆題額顏"
    "願類顧顯風飛食飯飲飽飾餅養餐館首香馬駐駕驗騎騙騷驅驚骨高髮鬧鬱鬼魔魚鮮"
    "鳥鳴鴨鴻鵝鷹鹽鹿麥麵麻黃黑默點黨鼓鼠鼻齊齒龍龜"
    "杆焊"  # standard in Taiwan engineering (欄杆、焊接)
)

# Strictly Simplified-only characters (guaranteed NOT valid Taiwan Traditional Chinese)
STRICT_SIMPLIFIED_ONLY = (
    set(
        "组纹栅这为产发实经个时来对开国现进无长样从间动种关体与机点车区电图质设标规处钢层筑"
        "备术检验数测据总计应结场线网统号单编项叠桥墙沟坝桩栏盖块砖浆砼门闸护迁调优增删换转连"
        "卫严仅众传伤余佣侧侦储华协卖厂厅历压厌厕厢厦厨参双变叙叶叹听启员呜咏哑园围团圣坏坚坛"
        "坞坟坠垄垒垦垫审宪宫宽宾寝导寻寿将尔尘尧尴尸尽届属冈岚岛岩岭岳峡币帅师帐帘帜带帧帮广"
        "庄庆庐库应庙庞废异弃张弥弯弹当录彦彻径总恋恳恶恼悬惊惨惯愤愿戏执扩扫扬扰抚抛抡抢报担"
        "拟拢拣拥拦拧拨择挚挛挡挤挥捞损捡捣掳掷掸掺揽揿搀搁搂搅搏摄摆摇摊摔摘敌敛斋斩断旷晕暂"
        "晓畅书会杂权条极构枪枫柜柠栈栋树栖桥桦桧桶检棂椭楼榄欢欧歼残壳毁毕毡氢氧氨氯沧沥沦沪"
        "泞泪泽洁洼浅浇浊济浑浓涂涌涛涝涟涉涡涤润涨涩渊渐渔渗温湾湿溃溅滞滤滥滨滩灯灵灶灾灿炉"
        "炼炽烂烃烧烫热烯焕焖焊焦焰煅煎爷牵牺犊犹独狭狮狱猎猫献玮环玺琼瑶画畴疗疫疮疯痒痈痉痹"
        "痴瘫瘾皱盐监盘睁瞒瞩矫矶码砌砚砾础硅硕确定碍碎碟碱碳磁礼视祯祸禅离积称稳穷窃窍窑窜窝"
        "窥竞笔笋简筛筹签粮紧纠红纤约级纪纬纯纱纲纳纵纷纸纺纽线练绅细织终绊绍绑绒绕绘给绚络绝"
        "绞丝绢绥综绿维缀纶绵绷绸缅缆缎缓缔缕缘缚缝缠缩绩繁缪缮缭绣缴继缤缨罢罗罚义习翘耸耻职"
        "联聪肃肠肤肾肿胀胁胆胜胶脉脊脏脑脓脚脱脸腊腻腾舆舰舱艰艳艺节芦苏范苹茎茧荐荣荧药莅荚"
        "莱莲获莹莺莽菇菊菌菜菩菱菲萨著葛葡董蒋蒙蓝蓟蓬蔬蔽萧蕴蕾薄薪藤虫蚀蚁虽虾蚂蚕蛊蛎蛮蛰"
        "蜗蜡蝇蝉补衬衰袄袋袖袭装裤见观觅视览觉誉誊计订认讥议讨让训讯记讲讳讶许讹论讼讽访诀证"
        "评诅识诈诉诊词诏译试诗诘诚诛话诞诟诠诡询诣诤该详诧诫诬语误诱诲说诵请诸诺读诽课谁谅谆"
        "谈谊谋谍谎谐谓谕谗谚谛谜谢谣谤谦谧谨谩谬谭谱谴贝贞负贡财责贤败账货贩贪贫贬购贮贯贰贱"
        "贴贵贷贸费贺贼贾贿赁赂赃资赈赊赋赌赎赏赐赔赖赘赚赛赞赠赡赢赣赵赶趋跃践踪踊踌踏蹑车轧"
        "轨轩转轮软轰轴轻载轿较辅辆辈辉辊辍辐辑输辕辖辗辙辞辩农边辽达迈运还远违迟迹适选逊递逻"
        "遗遥邓邮邻郁郑部郭郸都鄂乡邹鄙酿酱释鉴针钉钊钎钒钓钗钙钛钝钞钟钠钡钣钥钦钧钨钩钮钯钰"
        "钱钳钴钵钻钼钽钾钿铀铁铂铃铄铅铆铈铉铊铋铌铍铎铐铑铒铜铝铟铠铡铢铣铧铨铬铭铮铰铱铲铵"
        "银铸铺链铿销锁锂锄锅锆锇锈锉锋锌锐锑错锚锡锢锣锤锥锦锨锭键锯锰锲锴锶锹锻镀镁镂镇镉镊"
        "镌镍镐镑镖镜镞镣镰镶门闩闪闭问闯闰闲闷闹闺闻闽阀阁阅阈阉阐阑阔阖阙队阳阴阵阶阻际陆陇"
        "陈陕降限院除陨险陪陵陶陷隅隆随隐隔隙障隶难雏雾霁雳静韦韧韩韵页顶顷顺须顽顾顿颁颂预颅"
        "领颇颈颊颌颐频颓颖颗题颜额颠颤颧风扬飒飓飘飙飞饥饭饮饯饰饱饲饴饵饶饷饺饼饿馁馄馅馆馈"
        "馋馍馏馒馔马驭驮驯驰驱驳驴驶驸驹驻驼驾驿骁骂骄骆骇骈验骏骐骑骗骚骡骤骥骧骨髋鬓郁魅鱼"
        "鲁鲍鲜鲫鲸鳄鳖鸟鸠鸡鸣鸥鸦鸭鸯鸳鸵鸽鸿鹃鹅鹏鹤鹰鹭麦面黄党龄齐齿龙龟"
    )
    - TAIWAN_TRADITIONAL_SAFE
)

# Mainland buzzwords / engineering non-Taiwan usage in Traditional Chinese copy
MAINLAND_TERMS_ZH: List[Tuple[str, str]] = [
    ("圖紙", "請改用台灣工程用語「圖說」或「圖面」"),
    ("質量", "請改用台灣用語「品質」"),
    ("信息", "請改用台灣用語「資訊」"),
    ("賦能", "請改用「加值」或「強化」"),
    ("抓手", "請改用「切入點」或「關鍵手段」"),
    ("打造閉環", "請改用「建立完整流程」"),
    ("底層邏輯", "請改用「核心邏輯」"),
    ("用戶心智", "請改用「客戶認知」"),
    ("落地場景", "請改用「應用場域」"),
    ("一鍵觸達", "請改用「直接接觸」"),
    ("賽道", "請改用「市場領域」"),
    ("痛點直擊", "請改為具體描述客戶問題"),
    ("在當今", "AI 腔開頭，請刪除"),
    ("總而言之", "AI 腔結尾，請刪除"),
    ("值得注意的是", "AI 腔轉折，請直接陳述事實"),
]

# Known OCR garbage & unit/term corruption patterns caught in Mac Studio production batches
OCR_GARBAGE_PATTERNS: List[Tuple[str, str]] = [
    (r"設計凰", "OCR 亂碼（疑為設計圖／設計高）"),
    (r"百年拱橘", "OCR 亂碼（應為百年拱橋）"),
    (r"描面貼石材", "OCR 亂碼（疑為砌面／面貼石材）"),
    (r"元有人行", "OCR 亂碼文字"),
    (r"行快着", "OCR 亂碼文字"),
    (r"格柵蓄板|格栅蓄板", "OCR 亂碼（應為格柵蓋板）"),
    (r"復蓄工程", "OCR 亂碼（應為復舊工程）"),
    (r"頂頂矮牆", "OCR 亂碼（應為堤頂矮牆）"),
    (r"堤坡隋梯", "OCR 亂碼（應為堤坡階梯）"),
    (r"遵移|堰移|速移", "OCR 亂碼（應為遷移）"),
    (r"混凝土刻鋪面", "OCR 缺字（應為混凝土刻紋鋪面）"),
    (r"既有水門修（", "OCR 缺字（應為既有水門整修）"),
    (r"水泥護打除", "OCR 缺字（應為水泥護欄打除）"),
    (r"高壓管更新[^\n]{0,20}(?:M2|m²|面積)", "單位與材質矛盾（面積 M² 疑為高壓磚而非高壓管）"),
    (r"A3-S:171000", "OCR 比例尺亂碼（應為 A3-S:1/1000）"),
    (r"\b2\.14n[？?]", "OCR 亂碼殘字"),
    (r"\b32s2\b", "OCR 亂碼殘字"),
    (r"grating storage plate", "由「格柵蓄板」誤譯之無意義英文"),
]

# Unredacted real Taiwan municipal street/intersection PII leaks
REAL_LOCATION_PII_PATTERNS: List[Tuple[str, str]] = [
    (r"復[興典]南北路|復興南路|復興北路", "未去識別化之真實台北市路名"),
    (r"市民大道", "未去識別化之真實路名"),
    (r"民權東路|民權西路", "未去識別化之真實路名"),
    (r"忠孝東路|忠孝西路|仁愛路|信義路|敦化南路|敦化北路|和平東路|和平西路", "未去識別化之真實路名"),
    (r"Fudian North-South Road|Fuxing (?:North|South) Road|Civic Boulevard|Minquan East Road", "Unredacted real Taipei street name in EN"),
]

# English AI slop & Chinglish patterns
AI_SLOP_EN_PATTERNS: List[Tuple[str, str]] = [
    (r"\bIn today'?s fast-paced world\b", "AI cliché opener"),
    (r"\bdelve(?:s|d|ing)?\s+into\b", "AI slop verb 'delve into'"),
    (r"\btapestry\b", "AI slop noun 'tapestry'"),
    (r"\bgame-?changer\b", "AI hype cliché 'game-changer'"),
    (r"\bseamlessly\b", "AI slop adverb 'seamlessly'"),
    (r"\bunlock the (?:full )?power\b", "AI hype cliché"),
    (r"\belevate your\b", "AI marketing cliché"),
    (r"\btestament to\b", "AI slop phrase 'testament to'"),
    (r"\bIt'?s not just [^.!?\n]{1,60}[—–-]\s*it'?s\b", "AI theatrical contrast pattern"),
]

CHINGLISH_EN_PATTERNS: List[Tuple[str, str]] = [
    (r"\b(?:the )?AFTER version\b|\b(?:the )?BEFORE version\b|\bin BEFORE\b|\bin AFTER\b", "Stiff 'BEFORE/AFTER version' — use 'baseline/revised drawing'"),
    (r"\bground-drawn warning markings\b", "Chinglish — use 'pavement warning markings'"),
    (r"\bmachine bridge plate\b", "Chinglish — use 'gangway deck slab/plate'"),
    (r"\bpatterned cover plate\b", "Chinglish — use 'checkered steel cover plate'"),
    (r"\bsidewalk inner ditch update\b", "Chinglish — use 'inner sidewalk drain rehabilitation'"),
    (r"\bconnection marker\b", "Awkward CAD term — use 'match-line callout'"),
    (r"\bconstruction main items table\b", "Chinglish — use 'schedule of primary work items'"),
    (r"\b(?:medium )?bus stop station\b", "Redundant Chinglish — use 'mid-size bus bay/stop'"),
    (r"\bwater gate repair\b", "Use 'sluice gate rehabilitation'"),
]

CJK_RE = re.compile(r"[\u4e00-\u9fff]+")
NUM_RE = re.compile(r"(?<![A-Za-z0-9_.])\d+(?:\.\d+)?(?![A-Za-z0-9_]|\.\d)")
CAD_SECTION_DASH_RE = re.compile(r"\b[A-Z]—[A-Z]'?")


def _extract_numbers(text: str) -> Counter:
    return Counter(NUM_RE.findall(text or ""))


def audit_bilingual_record(record: Dict[str, Any], idx: int = 0) -> Dict[str, Any]:
    """Audit a single bilingual JSONL record across all v4.0 hard gates."""
    rid = str(record.get("revision_id") or record.get("sample_id") or record.get("clip_id") or f"REC-{idx+1:03d}")
    zh_fields = [
        (k, str(v))
        for k, v in record.items()
        if isinstance(v, str) and (k.endswith("_zh") or k in ("engineering_note", "remediation_note"))
    ]
    en_fields = [
        (k, str(v))
        for k, v in record.items()
        if isinstance(v, str) and (k.endswith("_en") or k in ("engineering_note_en", "remediation_note_en"))
    ]

    hard_violations: List[Dict[str, str]] = []
    warnings: List[Dict[str, str]] = []

    # 1. Check ZH fields
    for field, text in zh_fields:
        simp = sorted({ch for ch in text if ch in STRICT_SIMPLIFIED_ONLY})
        if simp:
            hard_violations.append({
                "rule": "ZERO_SIMPLIFIED_IN_ZH",
                "field": field,
                "detail": f"Simplified chars found: {''.join(simp)}",
            })
        for term, advice in MAINLAND_TERMS_ZH:
            if term in text:
                hard_violations.append({
                    "rule": "ZERO_MAINLAND_TERMS_IN_ZH",
                    "field": field,
                    "detail": f"'{term}' ({advice})",
                })
        for pat, desc in OCR_GARBAGE_PATTERNS:
            if re.search(pat, text):
                hard_violations.append({
                    "rule": "ZERO_OCR_GARBAGE",
                    "field": field,
                    "detail": f"{desc} (matched `{pat}`)",
                })
        for pat, desc in REAL_LOCATION_PII_PATTERNS:
            if re.search(pat, text):
                hard_violations.append({
                    "rule": "ZERO_LOCATION_PII_LEAK",
                    "field": field,
                    "detail": f"{desc} (matched `{pat}`)",
                })

    # 2. Check EN fields
    for field, text in en_fields:
        cjk_hits = CJK_RE.findall(text)
        if cjk_hits:
            hard_violations.append({
                "rule": "ZERO_CJK_IN_EN",
                "field": field,
                "detail": f"Untranslated Chinese in EN: {cjk_hits[:6]}",
            })
        for pat, desc in OCR_GARBAGE_PATTERNS:
            if re.search(pat, text, re.IGNORECASE):
                hard_violations.append({
                    "rule": "ZERO_OCR_GARBAGE",
                    "field": field,
                    "detail": f"{desc}",
                })
        for pat, desc in REAL_LOCATION_PII_PATTERNS:
            if re.search(pat, text, re.IGNORECASE):
                hard_violations.append({
                    "rule": "ZERO_LOCATION_PII_LEAK",
                    "field": field,
                    "detail": f"{desc}",
                })
        for pat, desc in AI_SLOP_EN_PATTERNS:
            if re.search(pat, text, re.IGNORECASE):
                hard_violations.append({
                    "rule": "ZERO_AI_SLOP_EN",
                    "field": field,
                    "detail": f"{desc}",
                })
        for pat, desc in CHINGLISH_EN_PATTERNS:
            if re.search(pat, text):
                warnings.append({
                    "rule": "ZERO_CHINGLISH_EN",
                    "field": field,
                    "detail": f"{desc}",
                })
        prose_en = CAD_SECTION_DASH_RE.sub("", text)
        if prose_en.count("—") >= 2:
            warnings.append({
                "rule": "EM_DASH_CLUSTER",
                "field": field,
                "detail": f"Contains {prose_en.count('—')} prose em-dashes",
            })

    # 3. Numeric parity across matched ZH/EN pairs
    for base in ("issue_or_rfi", "design_change_summary"):
        zh_t = record.get(f"{base}_zh")
        en_t = record.get(f"{base}_en")
        if isinstance(zh_t, str) and isinstance(en_t, str):
            zh_nums = set(_extract_numbers(zh_t).keys())
            en_nums = set(_extract_numbers(en_t).keys())
            missing_in_en = sorted(zh_nums - en_nums)
            extra_in_en = sorted(en_nums - zh_nums)
            # Filter out trivial "1" / "2" spelled as one/two
            missing_in_en = [n for n in missing_in_en if n not in {"1", "2", "3"}]
            extra_in_en = [n for n in extra_in_en if n not in {"1", "2", "3"}]
            if missing_in_en or extra_in_en:
                warnings.append({
                    "rule": "NUMERIC_PARITY_DRIFT",
                    "field": base,
                    "detail": f"missing_in_en={missing_in_en}, extra_in_en={extra_in_en}",
                })

    return {
        "record_id": rid,
        "hard_violations": hard_violations,
        "warnings": warnings,
    }


def audit_jsonl(path: Path, min_score: float = 90.0) -> Dict[str, Any]:
    lines = [l for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    recs = [json.loads(l) for l in lines]
    results = [audit_bilingual_record(r, i) for i, r in enumerate(recs)]

    total_hard = sum(len(x["hard_violations"]) for x in results)
    total_warn = sum(len(x["warnings"]) for x in results)
    records_with_hard = sum(1 for x in results if x["hard_violations"])

    # Opening diversity check on EN RFIs (catches robotic "Please confirm..." repetition)
    en_openings = []
    for r in recs:
        en_rfi = r.get("issue_or_rfi_en") or ""
        if en_rfi:
            prefix = " ".join(en_rfi.split()[:2]).lower()
            en_openings.append(prefix)

    max_opening_share = 0.0
    dominant_opening = ""
    if en_openings:
        c = Counter(en_openings)
        dominant_opening, dom_cnt = c.most_common(1)[0]
        max_opening_share = dom_cnt / len(en_openings)

    dataset_level_violations: List[Dict[str, str]] = []
    if len(en_openings) >= 10 and max_opening_share > 0.30:
        dataset_level_violations.append({
            "rule": "ROBOTIC_OPENING_MONOTONY",
            "field": "issue_or_rfi_en",
            "detail": f"'{dominant_opening}...' starts {max_opening_share*100:.1f}% of EN records (limit <= 30%)",
        })

    # Compute deterministic Craft Score (0-100)
    n = max(len(recs), 1)
    hard_penalty = min(65.0, (records_with_hard / n) * 100.0 * 1.4 + total_hard * 1.5)
    warn_penalty = min(20.0, (total_warn / n) * 18.0)
    monotony_penalty = max(0.0, (max_opening_share - 0.25) * 35.0) if len(en_openings) >= 10 else 0.0
    craft_score = round(max(0.0, 100.0 - hard_penalty - warn_penalty - monotony_penalty), 1)

    passed = (total_hard == 0) and (len(dataset_level_violations) == 0) and (craft_score >= min_score)

    by_rule = Counter()
    for x in results:
        for v in x["hard_violations"]:
            by_rule[v["rule"]] += 1
        for w in x["warnings"]:
            by_rule[w["rule"]] += 1
    for dv in dataset_level_violations:
        by_rule[dv["rule"]] += 1

    return {
        "gate_version": GATE_VERSION,
        "target": str(path),
        "mode": "jsonl",
        "total_records": len(recs),
        "records_with_hard_violations": records_with_hard,
        "total_hard_violations": total_hard + len(dataset_level_violations),
        "total_warnings": total_warn,
        "dominant_en_opening": dominant_opening,
        "dominant_en_opening_pct": round(max_opening_share * 100.0, 1),
        "craft_score": craft_score,
        "min_score_required": min_score,
        "passed": passed,
        "verdict": "PASS_WORLD_CLASS" if passed else "QUARANTINE_BLOCKED",
        "rule_breakdown": dict(by_rule),
        "dataset_level_violations": dataset_level_violations,
        "flagged_records": [x for x in results if x["hard_violations"] or x["warnings"]],
    }


def audit_markdown(path: Path, lang: str = "bilingual", min_score: float = 90.0) -> Dict[str, Any]:
    """Audit commercial Markdown copy (README, Datasheet, Outreach Playbook)."""
    text = path.read_text(encoding="utf-8")
    # Strip fenced code blocks so shell/code examples don't false-trigger prose rules
    prose = re.sub(r"```.*?```", "", text, flags=re.DOTALL)

    hard_violations: List[Dict[str, str]] = []
    warnings: List[Dict[str, str]] = []

    if lang in ("zh", "bilingual"):
        simp = sorted({ch for ch in prose if ch in STRICT_SIMPLIFIED_ONLY})
        if simp:
            hard_violations.append({"rule": "ZERO_SIMPLIFIED_IN_ZH", "detail": f"Simplified chars: {''.join(simp)}"})
        for term, advice in MAINLAND_TERMS_ZH:
            if term in prose:
                hard_violations.append({"rule": "ZERO_MAINLAND_TERMS_IN_ZH", "detail": f"'{term}' ({advice})"})
        for pat, desc in OCR_GARBAGE_PATTERNS:
            if re.search(pat, prose):
                hard_violations.append({"rule": "ZERO_OCR_GARBAGE", "detail": desc})

    if lang in ("en", "bilingual"):
        for pat, desc in AI_SLOP_EN_PATTERNS:
            if re.search(pat, prose, re.IGNORECASE):
                hard_violations.append({"rule": "ZERO_AI_SLOP_EN", "detail": desc})
        for pat, desc in CHINGLISH_EN_PATTERNS:
            if re.search(pat, prose):
                warnings.append({"rule": "ZERO_CHINGLISH_EN", "detail": desc})

    if lang == "en":
        cjk_hits = CJK_RE.findall(prose)
        if cjk_hits:
            hard_violations.append({"rule": "ZERO_CJK_IN_EN", "detail": f"Untranslated CJK: {cjk_hits[:6]}"})

    for pat, desc in REAL_LOCATION_PII_PATTERNS:
        if re.search(pat, prose, re.IGNORECASE):
            hard_violations.append({"rule": "ZERO_LOCATION_PII_LEAK", "detail": desc})

    # Stale legacy domain check
    if "hookpulse-559279021259.asia-southeast1.run.app" in prose:
        hard_violations.append({
            "rule": "STALE_LEGACY_DOMAIN",
            "detail": "Found legacy hookpulse-559279021259 URL — must point to sitepulsefoundry.com / starter.sitepulsefoundry.com",
        })

    # Em-dash density check per 1000 chars
    em_dash_count = prose.count("—")
    em_dash_per_1k = em_dash_count / max(len(prose) / 1000.0, 1.0)
    if em_dash_per_1k > 3.5:
        warnings.append({
            "rule": "EM_DASH_OVERUSE",
            "detail": f"{em_dash_count} em-dashes ({em_dash_per_1k:.1f} per 1k chars; keep <= 3.5)",
        })

    hard_penalty = min(70.0, len(hard_violations) * 14.0)
    warn_penalty = min(20.0, len(warnings) * 4.0)
    craft_score = round(max(0.0, 100.0 - hard_penalty - warn_penalty), 1)
    passed = (len(hard_violations) == 0) and (craft_score >= min_score)

    return {
        "gate_version": GATE_VERSION,
        "target": str(path),
        "mode": f"markdown:{lang}",
        "total_hard_violations": len(hard_violations),
        "total_warnings": len(warnings),
        "craft_score": craft_score,
        "min_score_required": min_score,
        "passed": passed,
        "verdict": "PASS_WORLD_CLASS" if passed else "QUARANTINE_BLOCKED",
        "hard_violations": hard_violations,
        "warnings": warnings,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="SitePulse Bilingual Copy & Data Truth Gate v4.0")
    ap.add_argument("target", help="Path to .jsonl dataset annotation file or .md copy file")
    ap.add_argument("--lang", choices=["en", "zh", "bilingual"], default="bilingual", help="Language mode for Markdown audit")
    ap.add_argument("--min-score", type=float, default=90.0, help="Minimum craft score required to pass (default: 90.0)")
    ap.add_argument("--json-out", help="Optional path to write full JSON report")
    args = ap.parse_args()

    p = Path(args.target)
    if not p.exists():
        print(f"ERROR: File not found: {p}", file=sys.stderr)
        return 2

    if p.suffix.lower() == ".jsonl":
        report = audit_jsonl(p, min_score=args.min_score)
    else:
        report = audit_markdown(p, lang=args.lang, min_score=args.min_score)

    if args.json_out:
        Path(args.json_out).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    print(
        f"[BilingualCopyGate v{GATE_VERSION}] {report['verdict']} | "
        f"score={report['craft_score']}/100 (min {args.min_score}) | "
        f"hard_violations={report['total_hard_violations']} | warnings={report['total_warnings']} | target={p.name}"
    )
    if not report["passed"]:
        if report.get("rule_breakdown"):
            print("  Rule breakdown:", json.dumps(report["rule_breakdown"], ensure_ascii=False))
        for hv in report.get("hard_violations", [])[:10]:
            print(f"  [HARD] {hv['rule']}: {hv['detail']}")
        for fr in report.get("flagged_records", [])[:8]:
            if fr["hard_violations"]:
                print(f"  [{fr['record_id']}] {fr['hard_violations'][:3]}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
