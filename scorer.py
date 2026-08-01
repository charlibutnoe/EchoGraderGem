#the scoring engine 
from constants import SUBSTAT_MAX_ROLLS, MAINSTAT_MAX_ROLLS, SECONDARY_MAIN_STATS
import json
from mapper import map_card_build


def load_weights():
    #load cnWeights.json into a python dic and return it. 
    with open("./extract/cnWeights_extracted.json", "r") as w:
        weights = json.load(w)
        return weights

def reverse_name(name):
    return name[:1].upper() + name[1:]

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
    elif(name == "rover"):
        name = "rover: havoc"
    else: #edge cased handled, now we can lookup weights. 
        scorer_weights = weights.get(name,"default")
