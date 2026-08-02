#the scoring engine 
import json
import math
from pathlib import Path

BASE_DIR = Path(__file__).parent
WEIGHTS_DIR = BASE_DIR/"extract"/"cnWeights_extracted.json"
_WEIGHTS_CACHE = None

MAX_SCORE_COST_INDEX_MAP = {
    1: 0,
    3: 1,
    4: 2,
}

def load_weights():
    #load cnWeights.json into a python dic and return it. 
    global _WEIGHTS_CACHE
    if _WEIGHTS_CACHE is None:
        if not WEIGHTS_DIR.exists():
            print(f"error: weights file not found at {WEIGHTS_DIR}")
            return {}
        with open(WEIGHTS_DIR, "r") as w:
            _WEIGHTS_CACHE = json.load(w)
    return _WEIGHTS_CACHE

def truncate_score(score):
    return math.floor(score * 100)/100

def reverse_name(name):
    if name == "luno":
        name = "iuno"
    return name[:1].upper() + name[1:]

def get_character_profile(char_name, weights_db, rover_element = "havoc"):
    if(char_name == None):
        print("character not found! set as empty string") 
        char_name = ""
    if(char_name == "rover"):
        char_name = f"rover: {rover_element.lower().strip()}"
    # Attempt to retrieve the character dictionary from weights_db using char_name
    weights_needed = weights_db.get(char_name, None)
    if(weights_needed == None):
        print(f"warning: character {char_name} weights not found, setting to default")
        weights_needed = weights_db.get("default", {})
    return weights_needed

def main_stat_scorer(main_stat_dict, secondary_stat_dict, cost, mainstat_weights):
    if not main_stat_dict:
        return 0.0
    main_stat = main_stat_dict.get("stat", "")
    main_stat_value = main_stat_dict.get("value", 0)
    cost_as_string = str(cost)
    cost_specific_mainstat_weights = mainstat_weights.get(cost_as_string, {})
    statistical_weight = cost_specific_mainstat_weights.get(main_stat, 0)
    unnormalized_main_stat_score = main_stat_value * statistical_weight
    if secondary_stat_dict:
        sec_flat_name = secondary_stat_dict.get("stat", "")
        sec_flat_value = secondary_stat_dict.get("value", 0.0)
        corresponding_weight = cost_specific_mainstat_weights.get(sec_flat_name, 0.0)
        unnormalized_main_stat_score += sec_flat_value * corresponding_weight

    return unnormalized_main_stat_score

def substat_scorer(substats_list, substat_weights):
    running_score = 0.0
    if substats_list:
        for substat in substats_list:
            substat_name = substat.get("stat", "")
            substat_value = substat.get("value", 0.0)
            curr_substat_weight = substat_weights.get(substat_name,0.0)
            running_score += substat_value * curr_substat_weight
    return running_score    

def evaluate_single_echo(echo_dict, character_weights):
    #evaluate a single Echo payload dictionary and return its score. 
    #first extract the key variables/parameter for scoring
    curr_slot = echo_dict.get("slot", 0)
    curr_cost = echo_dict.get("cost", 0)
    curr_main_stat = echo_dict.get("main_stat", {})
    curr_sec_flat = echo_dict.get("secondary_flat_stat", {})
    curr_substats = echo_dict.get("substats", [])
    curr_main_stat_weights = character_weights.get("mainstat_weights", {})
    curr_substat_weights = character_weights.get("substat_weights", {})    
    main_stat_score_unnormalized = main_stat_scorer(curr_main_stat, curr_sec_flat, curr_cost, curr_main_stat_weights)
    substats_score_unnormalized = substat_scorer(curr_substats, curr_substat_weights)
    curr_index = MAX_SCORE_COST_INDEX_MAP.get(curr_cost, None)
    if curr_index is None:
        print(f"warning: scoring failed for echo{curr_slot}")
        return (curr_slot, 0.0)
    curr_max_score_list = character_weights.get("max_scores_by_cost", None)
    curr_max_score = curr_max_score_list[curr_index]
    curr_echo_score = (main_stat_score_unnormalized + substats_score_unnormalized)/curr_max_score*50
    return (curr_slot, curr_echo_score)

def echo_scorer(mapped_data, rover_element = "havoc"):
    """
    input: receive mapped data from mapper.py, example: see entries in batch_test_mapper_1.txt - a single python dictionary. 
    output: A structured Python dictionary containing:
    - Normalized/Display character name
    - Total build numerical score (truncated to 2 decimal places)
    - Letter grade rank ("SSS", "SS", "S", "A", "B", "C")
    - Array of tuple/dictionary results for individual Echo scores
    """
    weights_db = load_weights() #load in the weights for use. 
    character_name = mapped_data.get("character", "")
    character_weights = get_character_profile(character_name, weights_db, rover_element)
    if (not character_weights or not character_weights.get("mainstat_weights", {})
        or not character_weights.get("substat_weights", {}) 
        or not character_weights.get("max_scores_by_cost", None)):
        print("scoring failed with error: invalid character profile!")
        return

    total_score = 0.0
    letter_grade = "C"
    echo_results = []
    echoes = mapped_data.get("echoes", [])
    for echo in echoes:
        curr_echo_score_tuple = evaluate_single_echo(echo, character_weights)
        curr_echo_slot = curr_echo_score_tuple[0]
        curr_echo_score = curr_echo_score_tuple[1]
        total_score += curr_echo_score
        echo_results.append({curr_echo_slot: truncate_score(curr_echo_score)})
    if total_score >= 210.0:
        letter_grade = "SSS"
    elif total_score >= 195.0:
        letter_grade = "SS"
    elif total_score >= 175.0:
        letter_grade = "S"
    elif total_score >= 150.0:
        letter_grade = "A"
    elif total_score >= 120.0:
        letter_grade = "B"

    display_name = reverse_name(character_name)
    return {"character": display_name,
            "total_score": truncate_score(total_score),
            "letter_grade": letter_grade,
            "individual_echo_scores": echo_results
            }