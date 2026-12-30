# -*- coding: utf-8 -*-
# comfyui_sxzs_box / sxzs_box.py   节点名: sxzs_box
# 最上端 = 自定义提示词输入框(服装等自己写); 中间 = 11 个分类下拉(第一项=无选择);
# 最下端 = 随机提示词开关: 开了就只随机出"一条"提示词(从选定分类里随机挑一条)。
import random, time
try:
    from . import presets
except Exception:
    try:
        import presets
    except Exception:
        import presets_en as presets

ORDER = presets.ORDER
LABELS = presets.LABELS
LOOKUP = presets.LOOKUP
NOSEL = presets.NOSEL

SEP = {"无(仅顺序)": "", "、": "、", "；": "；", "。": "。",
       "换行": "\n", "逗号+空格": ", "}

CUSTOM = "自定义提示词"
SWITCH = "随机开关"
SOURCE = "随机来源"
MODE   = "随机模式"
SEED   = "随机种子"
ALL    = "全部11类(随机选一类)"

MODE_ROTATE = "轮抽(整轮不重复)"          # 洗牌后逐条抽, 全池用完才重洗
MODE_PERRUN = "每次运行变化"              # 独立抽样(允许重复)
MODE_SEED   = "固定种子"                  # 同一种子永远同一条
MODES  = [MODE_ROTATE, MODE_PERRUN, MODE_SEED]

# 牌堆状态必须放模块级: ComfyUI 每次队列运行都会重新实例化节点类, 实例属性活不过一次运行。
# {节点ID: {"pool_sig": (来源,种子), "deck": [(分类,短名)...], "pos": 下一个下标, "round": 已完成轮数}}
_DECKS = {}

class SXZSBox:
    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(cls):
        req = {}
        req[CUSTOM] = ("STRING", {"default": "", "multiline": True, "placeholder": "自己加的提示词(服装/风格等)"})
        for cat in ORDER:
            req[cat] = (list(LABELS[cat]), {"default": NOSEL})
        req["分隔符"] = (list(SEP.keys()), {"default": "换行"})
        req[SWITCH] = (["关", "开"], {"default": "关"})
        req[SOURCE] = ([ALL] + list(ORDER), {"default": ALL})
        req[MODE]   = (MODES, {"default": MODE_ROTATE})
        req[SEED]   = ("INT", {"default": 0, "min": 0, "max": 2147483647})
        # 每次生成本节点自动 +1/换值 → 入参变化 → 绕开 ComfyUI 缓存, 保证轮抽每次队列都真正重跑
        req["轮次计数器"] = ("INT", {"default": 0, "min": 0, "max": 2147483647, "control_after_generate": True})
        return {"required": req, "hidden": {"unique_id": "UNIQUE_ID"}}

    RETURN_TYPES = ("STRING", "STRING")
    RETURN_NAMES = ("prompt", "选中词条")
    FUNCTION = "build"
    OUTPUT_NODE = True            # 设为输出节点: 每次队列执行后节点上直接显示结果, 不走缓存
    CATEGORY = "sxzs_box"

    def _pick_rotate(self, node_id, source, seed, counter):
        """轮抽: 按 节点ID 维护一副洗好的牌堆, 每次运行发一张, 整头发完才重洗。"""
        cats = list(ORDER) if source == ALL else [source]
        pool = [(cat, lbl) for cat in cats for lbl in LABELS[cat] if lbl != NOSEL]
        sig = (source, seed)
        deck = _DECKS.get(node_id)
        if deck is None or deck["pool_sig"] != sig:
            # 新牌堆 / 来源或种子变了: 用 (来源+种子) 做种子洗牌, 保证可复现
            rng = random.Random(hash(sig) & 0xFFFFFFFF)
            deck = {"pool_sig": sig, "deck": pool[:], "pos": 0, "round": 0, "last_counter": None}
            rng.shuffle(deck["deck"])
            _DECKS[node_id] = deck
        # 计数器手动归零 = 重开一轮(重新洗牌)
        if counter == 0 and deck["last_counter"] not in (None, 0):
            rng = random.Random(hash(sig) & 0xFFFFFFFF)
            rng.shuffle(deck["deck"])
            deck["pos"] = 0
            deck["round"] = 0
        deck["last_counter"] = counter
        if deck["pos"] >= len(deck["deck"]):
            # 整轮发完 → 重洗下一轮(用轮次号做种子, 每轮顺序不同)
            rng = random.Random((hash(sig) & 0xFFFFFFFF) + deck["round"] + 1)
            rng.shuffle(deck["deck"])
            deck["pos"] = 0
            deck["round"] += 1
        pick = deck["deck"][deck["pos"]]
        deck["pos"] += 1
        return pick, deck["round"], deck["pos"], len(deck["deck"])

    def build(self, unique_id=None, **kw):
        sep  = SEP.get(kw.get("分隔符", "换行"), "\n")
        head = (kw.get(CUSTOM, "") or "").strip()

        label = ""
        if kw.get(SWITCH, "关") == "开":
            src   = kw.get(SOURCE, ALL)
            seed  = int(kw.get(SEED, 0) or 0)
            mode  = kw.get(MODE, MODE_ROTATE)
            if mode == MODE_ROTATE:
                counter = int(kw.get("轮次计数器", 0) or 0)
                (cat, lbl), rnd, pos, size = self._pick_rotate(unique_id or "_", src, seed, counter)
                label = "[轮抽 第%d轮 %d/%d] %s/%s" % (rnd + 1, pos, size, cat, lbl)
            else:
                cats  = list(ORDER) if src == ALL else [src]
                if mode == MODE_SEED:
                    rng = random.Random(seed)
                else:  # 每次运行变化: 独立抽样, 允许重复
                    rng = random.Random(seed * 1000003 + time.time_ns())
                cat   = rng.choice(cats)
                pool  = [lbl for lbl in LABELS[cat] if lbl != NOSEL]
                lbl   = rng.choice(pool)
                label = "%s/%s" % (cat, lbl)
            parts = [head, LOOKUP[(cat, lbl)]]
        else:
            parts = [head]
            for cat in ORDER:
                text = LOOKUP.get((cat, kw.get(cat, NOSEL)), "")
                if text:
                    parts.append(text)
        text = sep.join([p for p in parts if p])
        # OUTPUT_NODE: 结果直接显示在节点上; 下游连线继续吃 result
        return {"ui": {"text": (text,)}, "result": (text, label)}

NODE_CLASS_MAPPINGS = {"sxzs_box": SXZSBox}
NODE_DISPLAY_NAME_MAPPINGS = {"sxzs_box": "sxzs_box 提示词预设"}
