#where everything comes together
#playground/debugging center

import json
from pprint import pprint
from echo_ocr import card_to_stats
from character_id import get_character_name
from mapper import map_card_build
from scorer import echo_scorer

test_scorer_filename = "tests_input_scorer.json"

"""
filename = "./test_cards/card1.jpeg"
name = get_character_name(filename)
echo_data = card_to_stats(filename)
mapper_output = map_card_build(name, echo_data)
"""


def batch_test_mapper(start = 1, end = 50):
    if end < start:
        print("wrong range indices!")
        return
    for i in range(start, end+1):
        filename_test = f"./test_cards/card{i}.jpeg"
        try:
            name_test = get_character_name(filename_test)
            echo_data_test = card_to_stats(filename_test)
            pprint(map_card_build(name_test, echo_data_test), sort_dicts=False)
        except Exception as e:
            print(f"[X] Card {i:02d} CRASHED: {e}")

def test_scorer(filename): #individual case testing, no ocr.
    with open(filename, "r") as f:
        s = json.load(f)
    pprint(echo_scorer(s), sort_dicts=False)

def batch_test_scorer(filename): #batch testing scorer on a bunch of cards data and write to a json file
    with open(filename, "r") as f:
        s = json.load(f)
    results = []
    for item in s:
        results.append(echo_scorer(item))

    with open("batch_test_scorer_result.json", "w") as f:
        json.dump(results, f, indent = 4)

    print("Batch testing complete. Results saved to batch_test_scorer_result.json")

if __name__ == "__main__":
    #batch_test_mapper()
    #test_scorer(test_scorer_filename)
    batch_test_scorer("batch_test_data.json")