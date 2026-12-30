# -*- coding: utf-8 -*-
# comfyui_sxzs_box / presets_en.py  (v2: 动作骨架优先 + 槽位物理兼容过滤)
# MOSS-Image 规范: 英文自然语言正文; P1 机位 → 动作主句 → 支撑/手臂/躯干/眼神(槽位必须与动作物理自洽)。
# 一字马类附加标准线条句(直腿成线/膝盖锁直/绷脚背/髋摆正), 与参考图标准一致。
# 数据源仍是 data_pairs/<key>.jsonl(短名保留中文做下拉标签), 动作碎片经 trans/frag_en.json 查字典翻译。
import os, json, re
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "data_pairs")
FRAG_EN = json.load(open(os.path.join(HERE, "trans", "frag_en.json"), encoding="utf-8"))

# 家族标签: stand sit kneel prone back side hand air any (池元素只允许搭配兼容家族的动作)
# ===== 池子 = [(文本, 允许家族集)] =====
CAM=[("Full-body shot from a low side angle","any"),("Medium shot at eye level","any"),
("Wide shot from slightly behind and to the side","any"),("Full-body shot from directly in front","any"),
("Medium shot from a high angle, looking down on her","any"),
("Full-body shot from behind, her back to the camera","any"),("Side-on full-body shot","any"),
("Medium close shot from a low angle, her face and chest in frame","any"),
("Three-quarter shot from her left","any"),("Overhead shot, her body laid out below the camera","any"),
("Full-body shot from the front, shallow focus on her","any"),
("Medium shot from behind at floor level","any"),("Diagonal full-body shot from the front right","any"),
("Full shot from the foot of the scene under a plain high ceiling","any")]
VERB=[("she holds the position","any"),("she holds the line","stand hand"),("she stays set","any"),
("she keeps the shape","any"),("she settles deeper","sit kneel prone back side"),
("she is caught mid-movement","air"),("she stays open","sit back"),("she is frozen in the shape","any"),
("she holds the pose","any"),("she is caught in the shape","air")]
STANCE=[("both palms flat on the floor","hand kneel"),("both forearms on the floor","hand"),
("her weight sunk onto her seat","sit kneel"),("her back fully on the ground","back"),
("stretched full-length on her back","back"),("folded forward, her hands on the floor","prone hand"),
("her left foot planted, her right knee down","stand kneel split"),("her right foot planted, her left knee down","stand kneel split"),
("her back against the wall, standing","stand split"),("both palms flat on the wall","stand hand split"),
("standing with her feet together","stand"),("her left palm on the floor, her right toe down","kneel hand split"),
("her right palm on the floor, her left toe down","kneel hand split"),("on one knee, her other foot planted flat","kneel split"),
("seated cross-legged on the floor","sit"),("lying on her side, her lower arm under her head","side"),
("on both knees, her hands on the floor","kneel"),("flat on her stomach, chin lifted","prone"),
("airborne, both feet off the floor","air"),("balanced on one leg, the other extended in the air","air stand split"),
("her weight on the balls of her feet, knees soft","stand split"),("seated with her hips grounded, spine tall","sit"),
("both feet planted wide, her weight settled low","stand"),("her weight even across both feet, hips stacked over them","stand"),
("one foot forward, one back, her weight tipped forward","stand split"),("she balanced tall on one leg, the other foot barely touching","stand air split"),
("her body stacked over her base of support","any"),("her weight centered, body squared to the camera","any")]
ARM=[("her left hand on her hip, her right arm straight up","any"),
("her right hand on her hip, her left arm straight up","any"),
("her hands clasped above her head, arms locked","any"),
("her left hand pulling the raised foot's ankle down, her right on her hip","any"),
("her right hand pulling the raised foot's ankle down, her left on her hip","any"),
("her left palm on the floor, her right arm reaching forward","kneel hand sit split"),
("her right palm on the floor, her left arm reaching forward","kneel hand sit split"),
("her hands cradling the back of her head","any"),
("her left arm wrapped around herself, her right hand on her waist","any"),
("her arms drawn behind her back, hands clasped","any"),
("her left hand on her own hip, her right arm hanging","any"),
("her right hand on her hip, her left arm hanging","any"),
("her hands latched on her raised thighs, pulling down","sit kneel split"),
("her right arm extended flat forward, her left hanging at her side","any"),
("her left arm extended flat forward, her right hanging at her side","any"),
("her arms straight and locked in a single line","hand stand split"),
("both hands planted on the floor beside her hips","sit kneel split"),
("her hands clasped behind her back","any"),("her arms opened wide to the sides","any"),
("one hand reaching up, the other reaching down","any")]
EXTRA=[("her left leg shot out straight, heel down, toes pointed","any"),
("her right leg kicked back locked, instep flexed","any"),
("her right fingers splayed flat on the floor","kneel hand sit split"),
("her left palm flat, fingertips forward","kneel hand sit split"),
("her left knee driven up, her right foot planted flat","stand kneel split"),
("her right knee driven up, her left foot planted flat","stand kneel split"),
("her neck lengthened, chin lifted","any"),("her shoulders drawn back, collarbones open","any"),
("her hands stacked on her lower belly, fingers interlaced","back side"),
("her right hand gripping her raised knee, pushing it outward","sit kneel"),
("her left hand gripping her raised knee, pushing it outward","sit kneel"),
("her back arched off the floor, her lower spine hollowed","back"),
("her pelvis tilted toward the camera","any"),("her right toe down, heel floating","stand kneel split"),
("her left toe down, heel floating","stand kneel split"),
("her hands clasped at her chest, fingertips touching","any"),
("her knees locked straight, both feet fully pointed","any"),
("her hips squared and open, the line of her legs straight through","any"),
("her supporting leg straight and strong under her","stand split"),
("her trailing leg extended long behind her","stand air split")]
TORSO=[("her lower back hollowed into a deep arc","back"),("her waist dipped, her hips pushed forward","any"),
("her spine wound to one side, shoulders opening","any"),("her back bowed like a drawn bow, tailbone lifted","back"),
("her chest pushed high, her lower belly tight","back"),("her shoulder blades squeezed down her spine","any"),
("her upper body arched back, her midriff exposed","back"),
("her lower back sagged, her hips piked up","kneel"),
("her lower belly drawn tight with each breath","any"),("her waist twisted, her chest opened","any"),
("her middle soft and sinking down","back"),("her whole pelvis driven forward","any"),
("her spine bent the other way, the back of her head toward the floor","back"),
("her body pressed low, her hips at their highest","kneel sit"),
("her torso tall, hips squared open","any"),("her chest lifted toward the camera, spine long","any"),
("her body folded long and straight, no bent knee","any")]
HEAD=[("her head tilted, eyes squinting into the camera","any"),
("her face turned away, eyes drifting to the camera","any"),
("her head tipped back, chin high, eyes shut","back"),
("her chin tucked, lids half-closed","any"),("her face turned toward the raised leg, gaze loose","any"),
("her head lolling, tongue flicking her lower lip","back"),
("her chin high, staring straight into the lens","any"),
("her face lifted, mouth open gasping, brows knotted","back"),("her eyes shut, jaw locked","any"),
("her face averted, the corners of her eyes flushed","any"),
("her eyes half-open, sliding to the camera, mouth corners down","any"),
("she stares at the lens, her expression gone slack","any"),
("her face up, tongue out licking her lips, eyes loose","back"),
("her eyes shut, teeth on her lower lip, brows pulled together","any")]
BREATH=[("her chest heaving","any"),("her lower belly twitching in waves","any"),
("a groan pressed down in her throat","any"),("her mouth open, gulping air","any"),
("her breathing racing","any"),("a fine tremor all over her skin","any"),
("a faint flush rising over her skin","any"),("beads of sweat hanging on her jaw, dropping","any"),
("sweat tracing down her collarbones","any"),("a fine sheen in the crease of her thighs","any"),
("a strangled gasp leaking from her throat","any"),("her lips clamped, her whole body locked tight","any")]
DTL=[("her shoulder blades throwing thin shadows under the skin","any"),
("the tendons in her forearms standing out one by one","any"),
("a bead of sweat running down the groove of her spine into the small of her back","any"),
("a flush blooming on the insides of her knees","any"),("her toes clawing the floor, then releasing","any"),
("her ribs flaring open and closed with each breath","any"),("damp hair stuck to her temples and neck","any"),
("the muscle lines of her thighs standing out sharp, jerking once","any"),
("faint drag marks left by her nails on whatever she grips","any"),
("her eyes rimmed red, focus refusing to return to the camera","any"),
("her lips blown open and shut by her own breathing","any"),
("a small pool of sweat gathering in her collarbones","any"),("goosebumps rising along her waist","any"),
("her whole frame shaking like a leaf, out of control","any"),("her throat working as she swallows","any"),
("the veins on the backs of her hands raised, knuckles white","any"),
("her foot arch flexed to the limit, toes curling tight","any"),
("the tips of her ears red to bleeding, her gaze still forced steady","any")]
MALEACT=[("the man leans over her from behind, one hand locked on her waist","any"),
("the man folds his upper body low, his chest against her back","any"),
("the man grips the back of her neck, pulling her into him","any"),
("the man fists her hair, tilting her face up","any"),("the man presses his palm down on her lower belly","any"),
("the man drops one knee behind her, his arm across her hips","any"),
("the man clamps both hands on her hip bones, pinning her in place","any"),
("the man laces his fingers through hers","any"),("the man breathes against her ear, his voice gone rough","any"),
("the man rests his chin on her shoulder, teeth clenched","any"),
("the man pins her arms behind her back","any"),
("the man's hand slides from her waist to her ribs, covering her","any")]
# 一字马/控腿标准线条句(对应用户参考图标准: 直腿成线/膝锁直/绷脚背/髋摆正)
LINE=[("her legs in a clean straight line through the hips, knees locked, both feet fully pointed","any"),
("the front leg straight, the back leg straight, her hips squared to the line of the split","any"),
("the raised leg pulled into a tight vertical line beside her ear, knee dead straight, toes pointed","any"),
("her hips open and level, both legs forming one unbroken line on the floor","any"),
("one leg up in a clean vertical, the standing leg locked, toes pointed to the sky","any")]

# ===== 插入句池(全家族) =====
INS_SEX=["his erect shaft driven fully into her vagina, the base the only part visible at her entrance",
"the thick length driven deep into her vagina, her entrance stretched around the shaft",
"his shaft sunk to the hilt in her vagina, his hips flush against her buttocks",
"he is buried in her cunt to the root, the wet sound of each stroke audible",
"his hard length locked deep inside her vagina",
"he drives deep into her vagina, her entrance sealing around the shaft as he withdraws",
"the full length buried in her vagina, his pubic bone pressed to her"]
INS_ANAL=["his erect shaft driven fully into her anus, the base nestled in the crease of her buttocks",
"the thick length sunk deep into her rectum, her entrance stretched around the shaft",
"his shaft buried to the hilt in her anus, the base visible against her buttocks",
"he drives his whole length into her anus, the entrance stretched wide",
"his hips pressed flush to her buttocks, his shaft buried deep in her anus",
"his shaft sunk fully into her anus, the tip lost from sight inside her",
"his cock working in and out of her anus, the base flashing at her entrance"]
INS_TIT=["his erect shaft stroked up and down between her clasped breasts",
"her full breasts clamped around his shaft, working it between them",
"his length sunk deep in the valley of her cleavage, sliding up and down",
"his thick shaft nested in her squeezed-together breasts, their weight hugging it",
"she takes him up and down deep in her cleavage, her palms pressing her breasts together",
"her full breasts press together around his erection, moving slow",
"she sinks his shaft deep into her cleavage and holds it between her breasts"]
INS_ORAL=["her lips sealed around the whole shaft, taking it past them entirely",
"she takes the hard length down past her tongue to the back of her throat",
"the full length sunk deep in her mouth, her lips stretched around the shaft",
"her mouth wrapped around the thick shaft, working it up and down",
"head tilted back, she takes the full length deep down her throat",
"her lips clamped on the shaft, stroking it to the root with her mouth",
"she takes the whole length into her mouth, her tongue curling around what she can see"]
INS_TOY=["the toy pushed fully into her vagina","the fake length sunk deep inside her cunt",
"the wand's tip pressed hard against her clitoris","the full string of beads pushed inside her anus",
"the suction base sealed at her entrance, the shaft buried to the hilt",
"the small egg pressed flat against her lips, grinding",
"the toy driven fully inside her cunt, its tip at her deepest","the dildo driven to the hilt of her vagina, her hips grinding on it"]
INS_FUSION=["his erect shaft driven fully into her vagina","the hard length buried deep inside her cunt",
"his shaft sunk fully into her wide-open vagina","his cock nested in her sprawled open, the shaft fully visible",
"he drives deep into her vagina in one stroke","the thick length rammed fully inside her cunt",
"his erect shaft driven fully into her anus"]
INS3P=["the man in front has his erect shaft driven fully into her vagina, the man behind has his erect shaft driven fully into her anus",
"the man above her has his shaft driven into her vagina, the man below her has his shaft driven into her anus",
"the man in front presses his shaft deep into her cunt while the man behind drives his into her anus at the same time",
"two men take her one behind and one in front - the man in front buried in her vagina, the man behind buried in her anus",
"the man in front has his shaft deep in her vagina, the man behind has his shaft deep in her anus, and she is caught between them",
"the man above puts his shaft into her mouth, the man below drives his shaft deep into her vagina",
"the man in front has his shaft driven fully into her vagina, the man behind works his shaft deep into her anus, in and out"]

# ===== 模板 =====
TPL_POS=[
"{cam}. {verb}, {act}, {arm}, {stance}, {extra}. {torso}, {head}. {dtl}, {breath}.",
"{cam}. {verb}, {stance}, {act}, {arm}, {extra}. {torso}. {head}, {dtl}. {breath}.",
"{cam}. {verb}, {act}, {arm}, {stance}. {extra}, {torso}, {head}. {dtl}, {breath}.",
]
TPL_SEX=[
"{cam}. {verb}, {stance}, {act}, {arm}, {extra}. {ins}. {maleact}. {torso}, {head}. {dtl}, {breath}.",
"{cam}. {verb}, {stance}, {act}, {arm}. {maleact}; {ins}. {extra}, {torso}, {head}. {dtl}, {breath}.",
"{cam}. {verb}, {stance}, {act}, {arm}, {extra}. {maleact}, {ins}. {torso}, {head}. {dtl}. {breath}.",
]
TPL_MA=[
"{cam}. Alone, {verb}, {act}, {arm}, {extra}. {ins}. {torso}, {head}, {dtl}. {breath}.",
"{cam}. Alone, {verb}, {act}, {arm}, {stance}, {extra}. {ins}. {torso}, {head}. {breath}. {dtl}.",
"{cam}. She is alone. {verb}, {act}, {arm}, {extra}. {ins}. {stance}, {torso}, {head}. {dtl}, {breath}.",
]
TPL_FUS=[
"{cam}. {verb}, {stance}, {act}, {arm}, {extra}. {maleact}; {ins}. {torso}, {head}. {dtl}, {breath}.",
"{cam}. {verb}, {act}, {arm}, {extra}. {maleact}, {ins}. {stance}, {torso}, {head}. {dtl}. {breath}.",
"{cam}. {verb}, {stance}, {act}, {arm}, {extra}. {ins}. {maleact}. {torso}, {head}. {breath}. {dtl}.",
]
TPL_3P=[
"<|style_and_camera|>{cam}. Featuring exactly three people - one woman and two men - each appearing once, in an asymmetric composition (not a rigid grid).<|/style_and_camera|>\n"
"<|center_subject|>In the middle of the frame, {verb}, {act}, {arm}, {stance}, {extra}. {torso}, {head}.<|/center_subject|>\n"
"<|men|>{ins3p}. {maleact}; {maleact2}.<|/men|>\n"
"<|texture_lock|>{dtl}, {breath}.<|/texture_lock|>",
]

# ===== 数据源 =====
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

# 动作 → 家族(关键词表按顺序命中; 默认 any)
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
             ("stand",["站","单腿","单脚","燕式","平衡","控平","控直","控腿","战士","弓步","深蹲","半蹲","下蹲","蹲",
                       "分腿站","分立","锁髋","立转","旋转","转体","行走","踏步","爬行","向前爬"])]
SPLIT_FAM_KW = ["贴耳","过顶","拉到最高","蹬墙","控平","画圆","控腿","立转","竖叉"]
def _family(act_zh):
    core = act_zh.split("、")[0]
    probe = core + act_zh
    # 动态竖叉(腿举起成线): 独立 split 家族, 禁跪坐卧类姿态
    if any(k in probe for k in SPLIT_FAM_KW):
        return "split"
    for fam, kws in FAMILY_KW:
        for kw in kws:
            if kw in probe:
                return fam
    return "any"
SPLIT_KW = ["一字马","劈叉","劈开","竖叉","横叉","过顶","贴耳","立转","燕式","控平","结环","蹬墙拉到最高","画圆"]
def _is_split(act_zh, nm):
    s = act_zh + nm
    return any(k in s for k in SPLIT_KW)

def _act_en(act_zh):
    return ", ".join(FRAG_EN[s] for s in act_zh.split("、"))

def _pick(pool, fam, i, used):
    cands = [t for t, tag in pool if tag == "any" or fam in tag.split()]
    if not cands: cands = [t for t, tag in pool if tag == "any"]
    if not cands: cands = [t for t, _ in pool]
    s = 1
    while gcd(s, len(cands)) != 1: s += 1
    pick = cands[(i * s + i + 3) % len(cands)]
    for step in range(1, len(cands)):
        if pick not in used: break
        pick = cands[(i * s + i + 3 + step) % len(cands)]
    used.append(pick)
    return pick

def build():
    P = {}
    for cat in ORDER:
        rows = _load(KEYS[cat])
        out, seen = [], set()
        for i, (nm, act) in enumerate(rows):
            fam = _family(act)
            used = []
            v = {"cam": _pick(CAM, fam, i, used), "verb": _pick(VERB, fam, i, used),
                 "stance": _pick(STANCE, fam, i, used), "arm": _pick(ARM, fam, i, used),
                 "extra": _pick(EXTRA, fam, i, used), "torso": _pick(TORSO, fam, i, used),
                 "head": _pick(HEAD, fam, i, used), "breath": _pick(BREATH, fam, i, used),
                 "dtl": _pick(DTL, fam, i, used), "maleact": _pick(MALEACT, fam, i, used)}
            act_en = _act_en(act)
            if _is_split(act, nm):  # 一字马标准线条句(参考图标准: 直腿成线/膝锁直/绷脚背/髋摆正)
                act_en = act_en + ", " + _pick(LINE, "any", i, used)
            v["act"] = act_en
            if cat in ("瑜伽姿势","体操姿势","健身姿势","一字马姿势"):
                tpl = TPL_POS[i % len(TPL_POS)]
            elif cat == "自慰姿势":
                tpl = TPL_MA[i % len(TPL_MA)]; v["ins"] = INS_TOY[(i * 3 + 1) % len(INS_TOY)]
            elif cat == "融合姿势":
                tpl = TPL_FUS[i % len(TPL_FUS)]; v["ins"] = INS_FUSION[(i * 2 + 1) % len(INS_FUSION)]
            elif cat == "3P姿势":
                tpl = TPL_3P[0]; v["ins3p"] = INS3P[i % len(INS3P)]
                v["maleact2"] = _pick(MALEACT, "any", i + 5, used)
            else:
                imap = {"男女性爱姿势":INS_SEX,"肛交姿势":INS_ANAL,"乳交姿势":INS_TIT,"口交姿势":INS_ORAL}
                tpl = TPL_SEX[i % len(TPL_SEX)]; v["ins"] = imap[cat][(i * 3 + 2) % len(imap[cat])]
            txt = tpl.format(**v)
            seen.add(txt)
            out.append((nm, txt))
        P[cat] = out
    return P

PRESETS_RAW = build()
PRESETS = {c: [t for _, t in PRESETS_RAW[c]] for c in ORDER}

LABELS, LOOKUP = {}, {}
for _c in ORDER:
    labels = [NOSEL]
    lk = {NOSEL: ""}
    for nm, txt in PRESETS_RAW[_c]:
        labels.append(nm)
        lk[nm] = txt
    LABELS[_c] = labels
    LOOKUP.update({(_c, l): lk[l] for l in labels})

# ===== 校验(英文规则, 词边界) =====
CLOTH = ["bra","briefs","boxers","sock","socks","stocking","stockings","dress","skirt","jeans","legging",
         "leggings","uniform","swimsuit","bikini","robe","gown","shirt","blouse","tank","hoodie",
         "sneaker","sneakers","shoe","shoes","boot","boots","sandal","sandals","glove","gloves",
         "hat","caps","cap","kimono","lingerie","pantyhose","thong","jean"]
NUDE = ["nude","naked","topless","strip","stripped"]
POSE_FORBID = ["man","men","penis","shaft","cock","glans","vagina","cunt","anus","anal","clit",
               "breast","breasts","cleavage","nipple","nipples","vulva","labia"]
def _any(s, ws): return any(re.search(r'\b%s\b' % re.escape(w), s) for w in ws)
def _wc(s): return len(s.split())

def validate():
    errs = []
    for cat in ORDER:
        raw = PRESETS_RAW[cat]; lst = PRESETS[cat]
        need = 500 if cat == "融合姿势" else 300
        if len(raw) < need: errs.append("[%s]数量%d<%d" % (cat, len(raw), need))
        if len(set(n for n, _ in raw)) != len(raw): errs.append("[%s]名字重复" % cat)
        if len(set(lst)) != len(lst): errs.append("[%s]描述重复" % cat)
        for nm, s in raw:
            if _any(s.lower(), CLOTH): errs.append("[%s]服装词:%s" % (cat, nm))
            if _any(s.lower(), NUDE): errs.append("[%s]裸体词:%s" % (cat, nm))
        mn = 55 if cat == "3P姿势" else 40
        if min(_wc(s) for _, s in raw) < mn: errs.append("[%s]最短描述<%d词" % (cat, mn)); break
    for cat in ["瑜伽姿势","体操姿势","健身姿势","一字马姿势"]:
        for nm, s in PRESETS_RAW[cat]:
            if _any(s.lower(), POSE_FORBID): errs.append("[%s]含男性/性器词:%s" % (cat, nm))
    for nm, s in PRESETS_RAW["自慰姿势"]:
        low = s.lower()
        if re.search(r'\bman\b|\bmen\b', low): errs.append("[自慰]出现男性:%s" % nm)
        if not _any(low, ["vagina","cunt","clit","clitoris","anus","anal","deepest","inside her","lips","entrance"]): errs.append("[自慰]缺解剖:%s" % nm)
        if not _any(low, ["toy","wand","vibrator","beads","pillow","edge","dildo","suction","egg","fingers"]): errs.append("[自慰]缺道具:%s" % nm)
    for cat, anat in [("男女性爱姿势", ["vagina","cunt"]),("肛交姿势", ["anus","anal","rectum"]),
                      ("乳交姿势", ["breast","breasts","cleavage"]),("口交姿势", ["mouth","throat","lips"])]:
        for nm, s in PRESETS_RAW[cat]:
            low = s.lower()
            if not re.search(r'\bman\b|\bmen\b', low): errs.append("[%s]缺男人本体:%s" % (cat, nm))
            if not _any(low, anat): errs.append("[%s]缺解剖:%s" % (cat, nm))
    for nm, s in PRESETS_RAW["3P姿势"]:
        low = s.lower()
        if len(re.findall(r'\bman\b|\bmen\b', low)) < 2: errs.append("[3P]男人不足2:%s" % nm)
        if not _any(low, ["vagina","cunt","anus","anal","mouth","lips","throat"]): errs.append("[3P]缺解剖:%s" % nm)
    fus = PRESETS_RAW["融合姿势"]
    for nm, s in fus:
        low = s.lower()
        if not re.search(r'\bman\b|\bmen\b', low): errs.append("[融合]缺男人本体:%s" % nm)
        if not _any(low, ["driven","buried","sunk","rammed","nested","deep","locked"]): errs.append("[融合]缺插入:%s" % nm)
    sc = sum(1 for nm, s in fus if any(k in nm for k in ["一字马","竖叉","横叉","劈叉","蹬墙"]))
    if sc < int(len(fus) * 0.6): errs.append("[融合]一字马占比低%d/%d" % (sc, len(fus)))
    return errs, sc

def export(out_dir=None):
    if out_dir is None: out_dir = os.path.join(HERE, "data")
    os.makedirs(out_dir, exist_ok=True)
    dump = {c: [{"name": n, "prompt": t} for n, t in PRESETS_RAW[c]] for c in ORDER}
    json.dump(dump, open(os.path.join(out_dir, "sxzs_box_presets.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    for cat in ORDER:
        with open(os.path.join(out_dir, cat + ".txt"), "w", encoding="utf-8") as f:
            for nm, txt in PRESETS_RAW[cat]:
                f.write("%s → %s\n" % (nm, txt))

def _cap_sentences(t):
    return re.sub(r'([.!?] )([a-z])', lambda m: m.group(1) + m.group(2).upper(), t)

if __name__ == "__main__":
    # 句首大写后再做唯一性校验
    for cat in ORDER:
        PRESETS_RAW[cat] = [(n, _cap_sentences(t)) for n, t in PRESETS_RAW[cat]]
    errs, sc = validate()
    print("=== 数量 / 名字唯一 / 描述唯一 / 词数 ===")
    for cat in ORDER:
        raw = PRESETS_RAW[cat]
        print("%-12s %3d条 名字%d 描述%d 平均%d词" % (cat, len(raw), len(set(n for n, _ in raw)),
              len(set(t for _, t in raw)), sum(_wc(t) for _, t in raw) // len(raw)))
    print("融合一字马:%d/%d" % (sc, len(PRESETS_RAW["融合姿势"])))
    if errs:
        print("!!! 失败:"); [print(" -", e) for e in errs]
    else:
        print(">>> 全部通过"); export(); print(">>> 已导出 data/")
