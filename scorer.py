#the scoring engine 
from constants import SUBSTAT_MAX_ROLLS, MAINSTAT_MAX_ROLLS, SECONDARY_MAIN_STATS
import json
from mapper import map_card_build

MAX_SCORE_COST_INDEX_MAP = {
    1: 0,
    3: 1,
    4: 2,
}


def load_weights():
    #load cnWeights.json into a python dic and return it. 
    with open("./extract/cnWeights_extracted.json", "r") as w:
        weights = json.load(w)
        return weights

def reverse_name(name):
    return name[:1].upper() + name[1:]

def get_character_profile(char_name, weights_db):
    if(char_name == None):
        print("character not found! set as empty string") 
        char_name = ""
    if(char_name == "rover"):
        char_name = "rover: havoc"
    # Attempt to retrieve the character dictionary from weights_db using char_name
    weights_needed = weights_db.get(char_name, None)
    if(weights_needed == None):
        weights_needed = weights_db.get("default", {})
    return weights_needed

def main_stat_scorer(main_stat_dict, cost, mainstat_weights):
    if not main_stat_dict:
        return 0.0
    main_stat = main_stat_dict.get("stat", "")
    main_stat_value = main_stat_dict.get("value", 0)
    cost_as_string = str(cost)
    cost_specific_mainstat_weights = mainstat_weights.get(cost_as_string, {})
    statistical_weight = cost_specific_mainstat_weights.get(main_stat, 0)
    unnormalized_main_stat_score = main_stat_value * statistical_weight
    return unnormalized_main_stat_score


def echo_scorer(mapped_data):
    #input: receive mapped data from mapper.py, example: see batch_test_mapper_1.txt
    #input: a single python dictionary. 
    #output: 1)the character name, reverse them from their stripped-down, normalized state back to the orginal readable format
    #output: 2)the total echo score, the letter grade, and individaul echo scores

    weights = load_weights() #load in the weights for use. 
    #step 1: retreive the character name in mapped_data. i.e., who is this data for?
    name = mapped_data.get("character", None)
    #if it is rover, add fallback. if None, return immediately with an error message
    if(name == None):
        print("character not found!")
        return 
    #!this is temperory hardcoded patch, rn no support of multiple rovers, so default to havoc
    if(name == "rover"):
        name = "rover: havoc"
    #edge cased handled, now we can lookup weights. 
    scorer_weights = weights.get(name, weights["default"])
    #load in the echo data from mapped_data for scoring
    echoes = mapped_data.get("echoes", [])
    score_numerical = 0
    for echo in echoes:
        curr_echo_score = 0 #the current single piece of echo's score
        cost = echo.get("cost", 0)
        main_stat = echo.get("main_stat", None)
        sec_flat = echo.get("secondary_flat_stat", None)
        substats = echo.get("substats", None)
        #calculate main stat score.
        main_stat_value = main_stat.get("value", 0)
        main_stat_name = main_stat.get("stat", None)
        main_stat_weight = scorer_weights.get("mainstat_weights", 0)
        if(main_stat_weight != 0):
            main_stat_weight = main_stat_weight.get(str(cost), 0)
            if(main_stat_weight != 0):
                main_stat_weight = main_stat_weight.get(main_stat_name, 0)

        if(main_stat_weight == 0):
            print("scoring failed with error: unnormalized_max_score not found!")
            return
        
        unnormalized_max_score = scorer_weights.get("max_scores_by_cost", 100)
        if (unnormalized_max_score == 100):
            print("scoring failed with error: unnormalized_max_score not found!")
            return
        
        unnormalized_max_score = unnormalized_max_score[MAX_SCORE_COST_INDEX_MAP[cost]]
        curr_echo_score += main_stat_value * main_stat_weight /unnormalized_max_score * 50
        