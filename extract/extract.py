import json
from pathlib import Path

# --- Configuration Paths ---
CN_REPO_DIR = Path("/Users/wenquzhang/Documents/LamentLegacySSD/WutheringWavesUID/WutheringWavesUID/utils/map/character")
OUTPUT_DIR = Path(__file__).parent
OUTPUT_FILE = OUTPUT_DIR / "cnWeights_extracted.json"

# Map Chinese stat names to English strings used in mapper.py
STAT_MAP = {
    "攻击": "ATK",
    "攻击%": "ATK%",
    "生命": "HP",
    "生命%": "HP%",
    "防御": "DEF",
    "防御%": "DEF%",
    "暴击": "Crit. Rate",
    "暴击伤害": "Crit. DMG",
    "共鸣效率": "Energy Regen",
    "普攻伤害加成": "Basic Attack DMG Bonus",
    "重击伤害加成": "Heavy Attack DMG Bonus",
    "共鸣技能伤害加成": "Resonance Skill DMG Bonus",
    "共鸣解放伤害加成": "Resonance Liberation DMG Bonus",
    "技能伤害加成": "Resonance Skill DMG Bonus",
    "治疗效果加成": "Healing Bonus",
    "冷凝伤害加成": "Glacio DMG Bonus",
    "热熔伤害加成": "Fusion DMG Bonus",
    "导电伤害加成": "Electro DMG Bonus",
    "气动伤害加成": "Aero DMG Bonus",
    "衍射伤害加成": "Spectro DMG Bonus",
    "湮灭伤害加成": "Havoc DMG Bonus",
    "属性伤害加成": "Elemental DMG Bonus",
}

# Map Chinese character folder names to normalized English names
CHAR_MAP = {
    "长离": "changli",
    "白芷": "baizhi",
    "弗洛洛": "phrolova",
    "坎特蕾拉": "cantarella",
    "今汐": "jinhsi",
    "灯灯": "lumi",
    "忌炎": "jiyan",
    "西格莉卡": "sigrika",
    "琳奈": "lynae",
    "折枝": "zhezhi",
    "奥古斯塔": "augusta",
    "凌阳": "lingyang",
    "赞妮": "zani",
    "鉴心": "jianxin",
    "夏空": "ciaccona",
    "布兰特": "brant",
    "洛瑟菈": "lucilla",
    "丽贝卡": "rebecca",
    "散华": "sanhua",
    "尤诺": "luno",
    "卡提希娅": "cartethyia",
    "穗穗": "suisui",
    "吟霖": "yinlin",
    "安可": "encore",
    "釉瑚": "youhu",
    "露西": "lucy",
    "炽霞": "chixia",
    "洛可可": "roccia",
    "维里奈": "verina",
    "莫宁": "mornye",
    "丹瑾": "danjin",
    "相里要": "xiangli yao",
    "桃祈": "taoqi",
    "千咲": "chisa",
    "秧秧": "yangyang",
    "守岸人": "the shorekeeper",
    "莫特斐": "mortefi",
    "陆·赫斯": "luuk herssen",
    "渊武": "yuanwu",
    "椿": "camellya",
    "达妮娅": "denia",
    "珂莱塔": "carlotta",
    "菲比": "phoebe",
    "露帕": "lupa",
    "卜灵": "buling",
    "卡卡罗": "calcharo",
    "秧秧·玄翎": "yangyang: xuanling",
    "仇远": "qiuyuan",
    "嘉贝莉娜": "galbrena",
    "绯雪": "hiyuki",
    "秋水": "aalto",
    "爱弥斯": "aemeath",
    "漂泊者·湮灭": "rover: havoc",
    "漂泊者·气动": "rover: aero",
    "漂泊者·导电": "rover: electro",
    "漂泊者·衍射": "rover: spectro",
}

# Map characters to their specific elemental damage type
CHAR_ELEMENTS = {
    "changli": "Fusion", "baizhi": "Glacio", "phrolova": "Havoc", "cantarella": "Havoc",
    "jinhsi": "Spectro", "lumi": "Spectro", "jiyan": "Aero", "sigrika": "Aero",
    "lynae": "Spectro", "zhezhi": "Glacio", "augusta": "Electro", "lingyang": "Glacio",
    "zani": "Spectro", "jianxin": "Aero", "ciaccona": "Aero", "brant": "Fusion",
    "lucilla": "Glacio", "rebecca": "Electro", "sanhua": "Glacio", "luno": "Spectro",
    "cartethyia": "Aero", "suisui": "Glacio", "yinlin": "Electro", "encore": "Fusion",
    "youhu": "Glacio", "lucy": "Spectro", "chixia": "Fusion", "roccia": "Havoc",
    "verina": "Spectro", "mornye": "Fusion", "danjin": "Havoc", "xiangli yao": "Electro",
    "taoqi": "Havoc", "chisa": "Spectro", "yangyang": "Aero", "the shorekeeper": "Spectro",
    "mortefi": "Fusion", "luuk herssen": "Spectro", "yuanwu": "Electro", "camellya": "Havoc",
    "denia": "Fusion", "carlotta": "Glacio", "phoebe": "Spectro", "lupa": "Fusion",
    "buling": "Electro", "calcharo": "Electro", "yangyang: xuanling": "Havoc",
    "qiuyuan": "Aero", "galbrena": "Fusion", "hiyuki": "Glacio", "aalto": "Aero",
    "aemeath": "Fusion", "rover: havoc": "Havoc", "rover: aero": "Aero",
    "rover: electro": "Electro", "rover: spectro": "Spectro", "default": "Fusion"
}

def parse_single_calc_file(calc_path, char_key):
    with open(calc_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    raw_sub = data.get("sub_props", {})
    raw_main = data.get("main_props", {})
    skill_weights = data.get("skill_weight", [1, 1, 1, 1])
    score_max = data.get("score_max", [0.0, 0.0, 0.0])

    element = CHAR_ELEMENTS.get(char_key, "Fusion")

    # 1. Process Substat Weights
    substat_weights = {}
    generic_skill_weight = raw_sub.get("技能伤害加成", None)

    for cn_stat, weight in raw_sub.items():
        if cn_stat == "技能伤害加成":
            continue
        en_stat = STAT_MAP.get(cn_stat, cn_stat)
        substat_weights[en_stat] = weight

    # Correctly scale skill bonuses using skill_weight ratio
    if generic_skill_weight is not None and len(skill_weights) >= 4:
        substat_weights["Basic Attack DMG Bonus"] = round(generic_skill_weight * skill_weights[0], 4)
        substat_weights["Heavy Attack DMG Bonus"] = round(generic_skill_weight * skill_weights[1], 4)
        substat_weights["Resonance Skill DMG Bonus"] = round(generic_skill_weight * skill_weights[2], 4)
        substat_weights["Resonance Liberation DMG Bonus"] = round(generic_skill_weight * skill_weights[3], 4)

    # 2. Process Mainstat Weights (Insert specific element for 3-cost)
    mainstat_weights = {}
    for tier in ["4", "3", "1"]:
        tier_data = raw_main.get(tier, {})
        translated_tier = {}
        for cn_stat, weight in tier_data.items():
            if cn_stat == "属性伤害加成":
                en_stat = f"{element} DMG Bonus"
            else:
                en_stat = STAT_MAP.get(cn_stat, cn_stat)
            translated_tier[en_stat] = weight
        mainstat_weights[tier] = translated_tier

    return {
        "substat_weights": substat_weights,
        "mainstat_weights": mainstat_weights,
        "max_scores_by_cost": score_max
    }

def run_extraction():
    if not CN_REPO_DIR.exists():
        print(f"[!] Error: Repository path does not exist:\n    {CN_REPO_DIR}")
        return

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    extracted_db = {}
    unmapped_folders = []

    # Iterate through all character folders in the repo
    for folder in CN_REPO_DIR.iterdir():
        if not folder.is_dir():
            continue

        folder_name = folder.name
        calc_file = folder / "calc.json"

        if not calc_file.exists():
            continue

        # Resolve English character key
        if folder_name == "default":
            char_key = "default"
        elif folder_name in CHAR_MAP:
            char_key = CHAR_MAP[folder_name]
        else:
            print(f"[!] Warning: Folder '{folder_name}' is not in CHAR_MAP!")
            unmapped_folders.append(folder_name)
            char_key = folder_name.lower()

        # Extract and translate
        extracted_db[char_key] = parse_single_calc_file(calc_file, char_key)

    # Save cleanly formatted JSON
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(extracted_db, f, indent=2, ensure_ascii=False)

    print(f"\n Extraction Complete!")
    print(f"Total Character Profiles Extracted: {len(extracted_db)}")
    print(f"Output File: {OUTPUT_FILE.resolve()}")

    if unmapped_folders:
        print(f"\n[!] The following folders were unmapped: {set(unmapped_folders)}")

if __name__ == "__main__":
    run_extraction()
    #print(len(CHAR_MAP))