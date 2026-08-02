#process ocr pipeline's output for scoring/data analysis
#might need an alias function?
from constants import SUBSTAT_MAX_ROLLS, MAINSTAT_MAX_ROLLS, SECONDARY_MAIN_STATS

def normalize_name(name):
    if not name or not isinstance(name, str):
        return "unknown_character"
    return name.lower().strip()

def sanitize_stat(raw_stat_dict):
    #convert stat value from string to floats, drop the %, and modify the stat name accordingly
    #example input {"stat": "ATK", "value": "11.6%"}
    #output:{"stat": "ATK%", "value": 11.6}
    if not raw_stat_dict or "stat" not in raw_stat_dict or "value" not in raw_stat_dict:
        return {"stat": "Unknown", "value": 0.0}
    stat_name = raw_stat_dict["stat"]
    val_str = raw_stat_dict["value"]
    if "%" in val_str:
        if stat_name in ["ATK", "HP", "DEF"]:
            stat_name += "%"
        val_str = val_str.replace("%", "")
    try:
        clean_float = float(val_str)
    except ValueError:
        clean_float = 0.0
    return {"stat": stat_name, "value": clean_float}
 
def determine_cost(echo):
    #takes in a dic of a single echo and return its cost
    #returns 0 if invalid/cannot identify/empty echo
    stats_list = echo['stats']
    if len(stats_list) < 2:
        return 0
    sec_val = stats_list[1]['value']

    if sec_val in ["2280", "2280.0",2280 , 2280.0]:
        return 1 #1 cost echo
    elif sec_val in ["100", "100.0", 100, 100.0]:
        return 3
    elif sec_val in ["150", "150.0", 150, 150.0]:
        return 4
    return 0 

def map_single_echo(single_echo_dict):
    #Process index 0, index 1, and index 2+ using sanitize_stat()
    cost = determine_cost(single_echo_dict)
    raw_stats = single_echo_dict.get('stats', [])
    main_stat = sanitize_stat(raw_stats[0]) if len(raw_stats) > 0 else None
    sec_flat_stat = sanitize_stat(raw_stats[1]) if len(raw_stats) > 1 else None
    substats = [sanitize_stat(sub) for sub in raw_stats[2:]]


    return {
        "slot": single_echo_dict['echo_index'],
        "cost": cost,
        "main_stat": main_stat,
        "secondary_flat_stat":sec_flat_stat,
        "substats": substats
    }

def map_card_build(name, card_data):
    #the function that puts it all together, bridging the gap between the ocr pipeline and scorer
    name_normalized = normalize_name(name)
    echoes_sanitized = [ map_single_echo(echo) for echo in card_data]

    return {
        "character": name_normalized,
        "echoes": echoes_sanitized
    }