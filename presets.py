# -*- coding: utf-8 -*-
# comfyui_sxzs_box / presets.py   (v2 中文: 动作家族过滤 + 一字马标准线条句全覆盖)
# 一条名字 = 一条独有描述; 名字与描述都必须唯一(下面 validate 会逐条校验)。
# 一字马/劈叉类每条附加标准线条句(直腿成线/膝盖锁直/绷脚背/髋摆正), 槽位只从家族兼容池抽取。
# 数据源 = data_pairs/<key>.jsonl (每行 [短名, 动作])。改词库后运行: python presets.py  (校验 + 导出 data/)
import os, json, re
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "data_pairs")

# 家族标签: stand sit kneel prone back side hand air split any (池元素只允许搭配兼容家族的动作)
# ===== 池子 = [(文本, 允许家族集)] =====
SUBJ=[("她","any"),("这位女子","any"),("图中的女子","any"),("浑身是汗的她","any"),("微微喘气的她","any"),
("眼神发直瘫软的她","any"),("腰肢塌到极限的她","back kneel"),("胯骨高抬的她","kneel back side"),
("叉开腿坐地的她","sit"),("仰面躺平的她","back"),("俯身下压的她","prone"),("扭向一侧的她","any"),
("绷直脚尖的她","any"),("指尖抠进地板的她","hand kneel sit"),("喉咙里压着呻吟的她","any"),
("皮肤泛起薄红的她","any"),("瘫软在地的她","sit back"),("眼神迷离的她","any")]
STANCE=[("左脚单脚站定","stand"),("右脚单脚站定","stand"),("双手撑地","hand kneel"),
("双前臂撑地","hand"),("臀部坐在地上","sit kneel"),("后背完全贴地","back"),("整个人仰面躺平","back"),
("俯身趴在地上","prone hand"),("左脚踩实地面、右膝跪地","stand kneel"),
("右脚踩实地面、左膝跪地","stand kneel"),("背靠墙壁站定","stand"),
("双手撑住墙壁","stand hand"),("双脚并拢站直","stand"),("左手撑地、右膝点地","kneel hand"),
("右手撑地、左膝点地","kneel hand"),("单膝跪地、另一只脚踩实","kneel"),
("臀部坐在地上、双腿向两侧劈开","sit"),
("单脚踩地站定、支撑腿膝盖锁直","split"),
("盘腿坐在地上","sit"),("身体侧躺、下侧手臂枕在头下","side"),
("双脚分开站稳、重心沉下去","stand"),("体重均匀落在两脚上、髋叠在脚的正上方","stand"),
("一脚前一脚后、重心前倾","stand"),("单腿站稳、另一只脚虚点地面","stand air"),
("身体叠在支撑面上、重心稳定","any"),("重心居中、躯干正对镜头","any"),
("双腿的线笔直穿过髋部、上下对正","split"),("身体在中线上对正、重心落在支撑面正中","split")]
ARM=[("左手叉腰、右手向上笔直举起","any"),("右手叉腰、左手向上笔直举起","any"),
("双手在头顶合十、手臂绷直","any"),
("左手抓住抬起那只脚的脚踝往下压、右手叉腰","any"),
("右手抓住抬起那只脚的脚踝往下压、左手叉腰","any"),
("左手撑地、右手向前伸直","kneel hand sit"),("右手撑地、左手向前伸直","kneel hand sit"),
("双手抱头、十指扣紧","any"),("左臂环住自己、右手掐住腰","any"),("双臂向后伸到背后相扣","any"),
("左手扶住自己的胯、右手垂下","any"),("右手扶胯、左手垂下","any"),
("双手掐住抬起的大腿往下压","sit kneel split"),("右手向前平伸、左手垂在体侧","any"),
("左手向前平伸、右手垂在体侧","any"),("双臂撑直锁成一条直线","hand stand split")]
EXTRA=[("左腿向前伸直、脚跟落地、脚尖绷紧","any"),("右腿向后蹬直锁死、脚背绷紧","any"),
("右手五指张开按在地面","kneel hand sit"),("左手撑地、指尖朝前","kneel hand sit"),
("左膝顶起、右脚掌踩实地面","stand kneel"),("右膝顶起、左脚掌踩实地面","stand kneel"),
("脖颈向上伸长、下巴抬起","any"),("肩膀向后展开、锁骨打开","any"),
("双手叠放在小腹上、十指相扣","back side"),("右手掐住抬起腿的膝盖往外压","sit kneel split"),
("左手掐住抬起腿的膝盖往外压","sit kneel split"),("后背贴地、腰椎拱起一道空隙","back"),
("骨盆向镜头方向顶出","any"),("右脚尖点地、脚跟悬空","stand kneel"),
("左脚尖点地、脚跟悬空","stand kneel"),("两只手抱在胸前、指尖相触","any"),
("双膝锁直、双脚完全绷着脚背","any"),("髋摆正打开、双腿连成一条直线","any"),
("支撑腿笔直有力地撑在身下","stand split"),("后腿向后拉成长长的一条线","stand air split")]
TORSO=[("腰向后塌成一道深弧","back"),("腰向前塌下去、胯向前顶出","any"),
("脊椎拧向一侧、双肩打开","any"),("脊背拱成满弓、尾椎翘起","back"),
("胸口完全挺起、小腹绷紧","back"),("肩胛向背脊夹紧、胸腔打开","any"),
("上身向后仰、腹部露出来","back"),("腰塌下去、屁股撅高","kneel"),
("小腹收紧、随呼吸起伏","any"),("侧腰拧开、前胸敞开","any"),("腰肢软塌塌往下陷","back"),
("整个骨盆向前顶出","any"),("脊背弯成反弓、后脑垂向地面","back"),
("躯干压低、胯抬到最高","kneel sit"),("躯干拔直、髋摆正打开","any"),
("胸口朝镜头抬起来、脊椎拉长","any"),("身体折成长长的一条直线、膝盖不弯","any")]
HEAD=[("头歪向一侧、眯眼盯着镜头","any"),("头歪向另一侧、眼神迷离地看向镜头","any"),
("仰头闭眼、下巴抬高","back"),("低头收下巴、眼皮半阖","any"),
("脸转向抬起腿那一侧、目光涣散","any"),("歪着头、舌尖轻舔下唇","back"),
("下巴高高抬起、直直瞪镜头","any"),("仰头张嘴喘气、眉头紧锁","back"),
("闭着眼、下颌绷紧","any"),("脸别开、眼尾泛红","any"),
("半睁眼斜睨镜头、嘴角下撇","any"),("直勾勾盯着镜头、神情涣散","any"),
("仰脸舔唇、眼神涣散","back"),("闭眼咬唇、眉头紧皱","any")]
BREATH=[("胸口剧烈起伏","any"),("小腹一阵阵地抽动","any"),("喉咙里压着呻吟","any"),
("张嘴喘着粗气","any"),("呼吸越来越急","any"),("浑身微微发抖","any"),("皮肤泛起薄红","any"),
("汗珠挂在下颌滴落","any"),("汗水顺着锁骨淌下","any"),("细汗沁满腿根内侧","any"),
("喉间漏出压抑的气音","any"),("咬住嘴唇浑身绷紧","any")]
DTL=[("肩胛骨在皮下撑起薄薄的阴影","any"),("小臂的筋一条条绷起来","any"),
("汗珠顺着脊椎的沟一路滑进腰窝","any"),("膝盖内侧沁出一片薄红","any"),
("脚趾在地板上抠紧、又松开","any"),("肋骨在皮肤下一扇一扇地开合","any"),
("汗湿的发丝贴在鬓角和脖颈上","any"),("大腿肌肉绷出清晰的线条、猛地一颤","any"),
("指甲在接触面上留下几道浅痕","any"),("眼眶泛红、视线聚焦不回镜头","any"),
("嘴唇被呼吸吹得一开一合","any"),("锁骨窝里积着一小汪汗光","any"),
("腰侧泛起一层细密的疙瘩","any"),("整个人抖得像风里的叶子、收不住","any"),
("咽口水时喉结上下滚了一下","any"),("手背青筋浮起、指节发白","any"),
("脚背弓到极限、脚趾蜷成一团","any"),("耳尖红得快要滴血、眼神还硬撑着","any")]
# ===== 男人本体动作池(双人/多人分类每条必含) =====
MALEACT=[("男人从身后探过身、一只手掐住她的腰","any"),("男人俯低上身、胸膛压上她的后背","any"),
("男人扣住她的后颈、把她往怀里按","any"),("男人攥住她的头发往后带、逼她抬头","any"),
("男人的手掌贴着她的小腹往下压","any"),("男人单膝跪在她身后、手臂环过她的胯","any"),
("男人掐着她的胯骨把她钉在原地","any"),("男人十指扣进她的指缝与她扣紧","any"),
("男人贴着她耳边喘气、声音哑下来","any"),("男人把下巴搁上她的肩头、牙关咬紧","any"),
("男人把她的手臂反剪压到背后","any"),("男人的手掌从她腰侧滑到肋骨、整个人罩下来","any")]
# ===== 一字马/劈叉标准线条句池(每条劈叉类必加其一; 与参考图标准一致) =====
LINE=[("双腿在髋部连成一条干净的直线、膝盖锁直、双脚绷着脚背","any"),
("前腿笔直、后腿笔直、髋摆正对正劈叉的直线","any"),
("抬起的腿收成紧贴耳侧的垂直线、膝盖笔直、脚尖绷紧","any"),
("髋打开摆平、双腿在地板上连成一条不断开的直线","any"),
("一条腿向上收成干净的垂直线、站立腿锁直、脚尖朝天","any")]

# ===== 插入从句(专业学名, 写成"已插入", 性爱类必含男性) =====
INS_SEX=["男人勃起的阴茎已经整根插入她的阴道","那根硬挺的性器深深埋进了她的屄里","粗长的阴茎深深顶进了阴道最深处",
"整根勃起阴茎插满她的阴道、龟头抵着花心","男人硬邦邦的性器牢牢嵌在她的屄穴里","勃起的阴茎深深插入阴道、抽插带出水声",
"粗硬的阴茎整根没入阴道深处","那根粗长的阴茎整根捅进了她的阴道"]
INS_ANAL=["男人勃起的阴茎已经整根插进了她的肛门","那根粗长的性器深深没进了她的直肠","整根勃起的阴茎深深插入肛门、根部贴着臀缝",
"粗硬的阴茎整根捅进了她的肛门里","男人硬挺的性器深深埋进了肛门深处","勃起的阴茎整根没入肛门、龟头顶到最里面",
"那根阴茎牢牢嵌在她的肛门里进进出出"]
INS_TIT=["男人勃起的阴茎夹在她挤紧的乳沟之间上下撸动","那根硬挺的性器被她丰满的双乳牢牢夹住来回摩擦",
"整根勃起的阴茎深埋在乳沟最深处上下套动","男人粗长的阴茎嵌在她挤出的乳沟里被双乳夹紧","那根阴茎被她用乳沟紧紧包住上下撷取",
"饱满的双乳把那根勃起阴茎夹在当中","她把阴茎压进乳沟深处让双乳夹紧撸动"]
INS_ORAL=["她用嘴唇裹住那根勃起的阴茎整根吞入","她把硬挺的性器深深吞进了喉咙","整根勃起的阴茎被她含在嘴里深喉到底",
"她用嘴把那根粗长的阴茎整根包住上下套","她仰头把那根勃起的阴茎整根送进喉咙深处","她用嘴唇把阴茎牢牢含住撸动到根部",
"她把整根阴茎吞入口中、舌尖绕着龟头"]
INS_3P=["前面的男人把勃起的阴茎插入她的阴道、后面的男人把勃起的阴茎插入她的肛门",
"上方的男人阴茎插入她的阴道、下方的男人阴茎插入她的肛门","前面的男人阴茎插进她的屄、后面的男人阴茎同时插进她的肛门",
"两个男人一前一后，前面的男人把阴茎插进她的阴道、后面的男人把阴茎顶进她的肛门","前面的男人阴茎插入阴道、后面的男人阴茎顶进肛门、她夹在中间",
"上面的男人把阴茎送进她嘴里、下面的男人阴茎插入她的阴道","前面的男人阴茎插入她的阴道、后面的男人阴茎捅进她的肛门"]
INS_FUSION=["男人勃起的阴茎已经整根插进她的阴道","那根硬挺的性器深深埋进了她的屄里",
"粗长的阴茎整根没入了她大张的阴道、龟头抵着花心","男人硬邦邦的阴茎牢牢嵌在她摊开的阴道里",
"勃起的阴茎深深插入阴道一路顶到最深","那根粗长的阴茎整根捅进了她的屄中","男人勃起的阴茎整根插进了她的肛门"]
INS_TOY=["把玩具整根推进了阴道里","让假阴茎深深埋进了屄穴","震动棒的顶端死死抵在阴蒂上","拉珠已经全部塞进了肛门",
"吸盘底座抵在阴道口、整根性器没入花心","把跳蛋压在阴唇上磨","让玩具整根深入屄内抵住花心","把假阳具顶到最深抵住花心"]

# ===== 模板(每条 = 多句 + 两条具体肢体描写) =====
TPL_POS=[
"{name}：{subj}{stance}，{act}，{arm}，{extra}。{torso}，{head}，{dtl}。{breath}。",
"{name}：{act}，{arm}，{extra}；{subj}{stance}，{torso}，{head}，{breath}。{dtl}。",
"{name}：镜头前，{subj}{act}，{arm}，{extra}，{torso}。{stance}不动，{head}，{dtl}，{breath}。",
]
TPL_SEX=[
"{name}：{act}。{ins}。{male}，{subj}{arm}，{extra}，{torso}，{head}。{dtl}，{breath}。",
"{name}：{act}，{ins}；{male}，{subj}{arm}，{extra}，{torso}，{dtl}。{head}，{breath}。",
"{name}：镜头前，{subj}{act}，{ins}。{male}，{arm}，{stance}，{extra}，{torso}，{head}。{breath}，{dtl}。",
]
TPL_MA=[
"{name}：她独自{act}，{ins}。{arm}，{extra}，{torso}，{head}。{dtl}，{breath}。",
"{name}：她一个人{act}，{ins}；{stance}，{arm}，{extra}，{torso}。{head}，{breath}。{dtl}。",
"{name}：镜头前，她独自{act}，{ins}。{arm}，{stance}，{extra}，{torso}，{head}。{breath}。{dtl}。",
]
TPL_FUS=[
"{name}：{act}。{ins}。{male}，{subj}{arm}，{extra}，{torso}，{head}。{breath}，{dtl}。",
"{name}：{act}，{ins}；{male}，{subj}{arm}，{stance}，{extra}，{torso}。{head}，{dtl}。{breath}。",
"{name}：镜头前，{subj}{act}，{ins}。{male}，{arm}，{extra}，{torso}，{head}，{breath}。{dtl}。",
]

# ===== 数据源(data_pairs/*.jsonl) =====
KEYS = {"瑜伽姿势":"yoga","体操姿势":"gym","健身姿势":"fitness","一字马姿势":"splits","自慰姿势":"ma",
        "男女性爱姿势":"sex","肛交姿势":"anal","乳交姿势":"tit","口交姿势":"oral","3P姿势":"p3","融合姿势":"fusion"}
ORDER = list(KEYS.keys())
NOSEL = "无选择"

def _load(key):
    path = os.path.join(DATA_DIR, key + ".jsonl")
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                nm, act = json.loads(line)
                rows.append((nm, act))
    return rows

# 动作 → 家族(先判 split; 其余按关键词表顺序命中; 默认 any)
SPLIT_FAM_KW = ["贴耳","过顶","拉到最高","蹬墙","控平","画圆","控腿","立转","竖叉"]
FAMILY_KW = [("hand",["倒立","倒置","头与双手","头顶与双手","双手与头","肩倒立","肩撑","肩肘","平板","俯卧撑",
                      "直臂","双臂撑","双手撑杠","双手撑环","双手握环","双臂撑环","三点撑","三点支撑","分腿支撑",
                      "屈臂支撑","前臂撑","双臂水平侧撑","双臂前平撑","双臂后撑","双臂向后侧撑"]),
             ("air",["跳","空中","起跳","腾空","弹起","助跑","冲出去","快速跑","跑动","跨跳","大跳","熊跳","踺子"]),
             ("prone",["俯卧","趴伏","趴地","趴在地上","趴下","前趴","俯平","俯卧撑地","胸落地","胸贴地","胸前落地",
                       "脸贴地","上膝屈到地面","跪伏叩首","跪伏在地","跪姿额落地","跪坐额落地","额头压向膝盖","额头抵膝",
                       "额抵膝","额头点地","额头触地","额头贴地","额头落到","下巴贴膝","下巴落地","下巴过杆","脸埋进"]),
             ("back",["仰卧","仰面","仰躺","仰靠","躺平","半躺","桥","犁式","全身平躺","全身松开","四肢摊","四肢张开",
                      "四肢摊开","正面朝上","仰卧叠起","仰卧束角","摊平"]),
             ("side",["侧卧","侧躺","侧身躺","侧倒在"]),
             ("sit",["坐姿","坐地","坐在","盘腿","盘坐","束角","蝴蝶","脚掌相对","脚跟相对","坐杠","骑坐","双膝叠",
                     "坐地横叉","坐姿抱","上身坐起","膝上套带","膝上压住","双膝并拢坐地","坐起"]),
             ("kneel",["跪"]),
             ("stand",["站","单腿","单脚","燕式","平衡","控直","战士","弓步","深蹲","半蹲","下蹲","蹲",
                       "分腿站","分立","锁髋","旋转","转体","行走","踏步","爬行","向前爬"])]
def _family(act_zh):
    core = act_zh.split("、")[0]
    probe = core + act_zh
    if any(k in probe for k in SPLIT_FAM_KW):
        return "split"
    for fam, kws in FAMILY_KW:
        for kw in kws:
            if kw in probe:
                return fam
    return "any"
SPLIT_KW = ["一字马","劈叉","劈开","竖叉","横叉","过顶","贴耳","立转","控平","结环","蹬墙拉到最高","画圆"]
def _is_split(act_zh, nm):
    s = act_zh + nm
    return any(k in s for k in SPLIT_KW)

def _pick(pool, fam, i, used):
    cands = [t for t, tag in pool if tag == "any" or fam in tag.split()]
    if not cands: cands = [t for t, tag in pool if tag == "any"]
    if not cands: cands = [t for t, _ in pool]
    s = 1
    while gcd(s, len(cands)) != 1: s += 1
    def _dup(p): return any(p in x or x in p for x in used)
    pick = cands[(i * s + i + 3) % len(cands)]
    for step in range(1, len(cands)):
        if not _dup(pick): break
        pick = cands[(i * s + i + 3 + step) % len(cands)]
    used.append(pick)
    return pick

# 一字马分类: 躺/坐/倒立系每组的 2/3(第2,3,5,6,8,...条)动作改成站立式标准描写; 保留 1/3 原式
STAND_BASE = "一脚踩地站直、另一腿从身侧抬到头顶贴住耳侧"
CONVERT_PREFIX = ("坐地一字马", "仰卧一字马", "俯卧一字马", "侧卧一字马", "桥式一字马", "倒立一字马")
def _filter_splits(rows):
    out, cnt = [], 0
    for nm, act in rows:
        if nm.startswith(CONVERT_PREFIX):
            cnt += 1
            if cnt % 3 != 0:  # 要"减少"的 2/3 → 换站立式, 第三段(朝向/上身花样)保留
                segs = act.split("、")
                act = STAND_BASE + "、" + "、".join(segs[2:])
        out.append((nm, act))
    return out

def build():
    P = {}
    for cat in ORDER:
        rows = _load(KEYS[cat])
        if cat == "一字马姿势":
            rows = _filter_splits(rows)
        out, seen = [], set()
        for i, (nm, act) in enumerate(rows):
            fam = "split" if _is_split(act, nm) else _family(act)  # 劈叉类(名含一字马/劈叉等)强制 split 家族
            used = [nm] + act.split("、")
            v = {"name": nm, "subj": _pick(SUBJ, fam, i, used), "stance": _pick(STANCE, fam, i, used),
                 "arm": _pick(ARM, fam, i, used), "extra": _pick(EXTRA, fam, i, used),
                 "torso": _pick(TORSO, fam, i, used), "head": _pick(HEAD, fam, i, used),
                 "breath": _pick(BREATH, fam, i, used), "dtl": _pick(DTL, fam, i, used),
                 "male": _pick(MALEACT, fam, i, used)}
            act_full = act
            if _is_split(act, nm):  # 劈叉类每条必带标准线条句
                act_full = act + "、" + _pick(LINE, "any", i, used)
            v["act"] = act_full
            if cat in ("瑜伽姿势","体操姿势","健身姿势","一字马姿势"):
                tpl = TPL_POS[i % len(TPL_POS)]
            elif cat == "自慰姿势":
                tpl = TPL_MA[i % len(TPL_MA)]; v["ins"] = INS_TOY[(i * 3 + 1) % len(INS_TOY)]
            elif cat == "融合姿势":
                tpl = TPL_FUS[i % len(TPL_FUS)]; v["ins"] = INS_FUSION[(i * 3 + 2) % len(INS_FUSION)]
            elif cat == "3P姿势":
                tpl = TPL_SEX[i % len(TPL_SEX)]; v["ins"] = INS_3P[i % len(INS_3P)]
            else:
                imap = {"男女性爱姿势":INS_SEX,"肛交姿势":INS_ANAL,"乳交姿势":INS_TIT,"口交姿势":INS_ORAL}
                tpl = TPL_SEX[i % len(TPL_SEX)]; v["ins"] = imap[cat][(i * 3 + 2) % len(imap[cat])]
            txt = tpl.format(**v)
            seen.add(txt)
            out.append((nm, txt))
        P[cat] = out
    return P

PRESETS_RAW = build()                       # {分类: [(短名, 完整描述), ...]}
PRESETS = {c: [t for _, t in PRESETS_RAW[c]] for c in ORDER}

# 下拉标签 = 纯短名(第一条=无选择, 输出空); LOOKUP[(分类,标签)] = 完整描述
LABELS, LOOKUP = {}, {}
for _c in ORDER:
    labels = [NOSEL]
    lk = {NOSEL: ""}
    for nm, txt in PRESETS_RAW[_c]:
        labels.append(nm)
        lk[nm] = txt
    LABELS[_c] = labels
    LOOKUP.update({(_c, l): lk[l] for l in labels})

CLOTH=["服装","衣服","内衣","文胸","胸罩","内裤","背心","吊带","丝袜","袜","裙","裤","比基尼","连衣裙","上衣","短裤","外套","套装","制服","泳装","抹胸","蕾丝","打底","牛仔"]
NUDE=["裸体","赤身","赤裸","赤条条","光身","一丝不挂","全裸","半裸"]
POSE_FORBID=["男","阴茎","性器","龟头","对方","抽送","抽插","贯穿","撸动","深喉","插入","插进","没入","嵌进","捅进","埋进","阴道","屄","肛","直肠","乳沟","乳","花心","阴蒂","阴唇","自慰"]
LINE_SENTS=[t for t,_ in LINE]
def _any(s,w): return any(x in s for x in w)

def validate():
    errs=[]
    for cat in ORDER:
        need=500 if cat=="融合姿势" else 300
        raw=PRESETS_RAW[cat]; lst=PRESETS[cat]
        if len(raw)<need: errs.append("[%s]数量%d<%d"%(cat,len(raw),need))
        if len(set(n for n,_ in raw))!=len(raw): errs.append("[%s]名字重复"%cat)
        if len(set(lst))!=len(lst): errs.append("[%s]描述重复"%cat)
        for nm,s in raw:
            if _any(s,CLOTH)+_any(nm,CLOTH): errs.append("[%s]服装:%s"%(cat,nm)); break
            if _any(s,NUDE)+_any(nm,NUDE): errs.append("[%s]裸体:%s"%(cat,nm)); break
        if min(len(s) for _,s in raw)<60: errs.append("[%s]最短描述<60字"%cat); break
    for cat in ["瑜伽姿势","体操姿势","健身姿势","一字马姿势"]:
        for nm,s in PRESETS_RAW[cat]:
            if _any(s,POSE_FORBID)+_any(nm,POSE_FORBID): errs.append("[%s]含男性/性器词:%s"%(cat,nm)); break
    # 一字马标准线条句: 一字马分类必须 100% 覆盖
    for nm,s in PRESETS_RAW["一字马姿势"]:
        if not _any(s,LINE_SENTS): errs.append("[一字马]缺标准线条句:%s"%nm); break
    # 融合中含劈叉词的条目也必须带标准线条句
    for nm,s in PRESETS_RAW["融合姿势"]:
        if _is_split("",nm) and not _any(s,LINE_SENTS): errs.append("[融合]劈叉缺线条句:%s"%nm); break
    for nm,s in PRESETS_RAW["自慰姿势"]:
        if "男" in s: errs.append("[自慰]出现男性:%s"%nm); break
        if not _any(s,["阴道","屄","阴蒂","肛门","花心","阴唇"]): errs.append("[自慰]缺解剖:%s"%nm); break
        if not _any(s,["手指","假阴茎","玩具","震动","按摩棒","吸吮器","拉珠","跳蛋","床沿","枕头","假阳具"]): errs.append("[自慰]缺道具:%s"%nm); break
    for cat,anat in [("男女性爱姿势",["阴道","屄"]),("肛交姿势",["肛门","直肠"]),("乳交姿势",["乳沟","双乳"]),("口交姿势",["嘴","喉咙","含","吞"])]:
        for nm,s in PRESETS_RAW[cat]:
            if "男人" not in s: errs.append("[%s]缺男人本体:%s"%(cat,nm)); break
            if not _any(s,anat): errs.append("[%s]缺解剖:%s"%(cat,nm)); break
    for nm,s in PRESETS_RAW["3P姿势"]:
        if len(re.findall("男人",s))<2: errs.append("[3P]男人不足2:%s"%nm); break
        if not _any(s,["阴道","肛门","嘴","屄"]): errs.append("[3P]缺解剖:%s"%nm); break
    fus=PRESETS_RAW["融合姿势"]
    for nm,s in fus:
        if "男人" not in s: errs.append("[融合]缺男人本体:%s"%nm); break
        if not _any(s,["插","埋进","没入","嵌","捅","顶","送进"]): errs.append("[融合]缺插入:%s"%nm); break
    sc=sum(1 for nm,s in fus if _any(nm+s,["一字马","竖叉","横叉","劈叉","蹬墙"]))
    if sc<int(len(fus)*0.6): errs.append("[融合]一字马占比低%d/%d"%(sc,len(fus)))
    return errs,sc

def export(out_dir=None):
    if out_dir is None: out_dir=os.path.join(os.path.dirname(os.path.abspath(__file__)),"data")
    os.makedirs(out_dir,exist_ok=True)
    dump={c:[{"name":n,"prompt":t} for n,t in PRESETS_RAW[c]] for c in ORDER}
    json.dump(dump,open(os.path.join(out_dir,"sxzs_box_presets.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=2)
    for cat in ORDER:
        with open(os.path.join(out_dir,cat+".txt"),"w",encoding="utf-8") as f:
            for nm,txt in PRESETS_RAW[cat]:
                f.write("%s → %s\n"%(nm,txt))

if __name__=="__main__":
    errs,sc=validate()
    print("=== 数量 / 名字唯一 / 描述唯一 / 字数 ===")
    for cat in ORDER:
        raw=PRESETS_RAW[cat]
        print("%-12s %3d条 名字%d 描述%d 平均%d字"%(cat,len(raw),len(set(n for n,_ in raw)),len(set(t for _,t in raw)),sum(len(t) for _,t in raw)//len(raw)))
    nl=sum(1 for nm,s in PRESETS_RAW["一字马姿势"] if _any(s,LINE_SENTS))
    print("一字马线条句覆盖:%d/%d  融合一字马:%d/%d"%(nl,len(PRESETS_RAW["一字马姿势"]),sc,len(PRESETS_RAW["融合姿势"])))
    if errs:
        print("!!! 失败:");
        [print(" -",e) for e in errs]
    else:
        print(">>> 全部通过"); export(); print(">>> 已导出 data/")
