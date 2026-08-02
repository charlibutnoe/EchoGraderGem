#where everything comes together
#playground/debugging center
import warnings
import json
import time
from pathlib import Path
from pprint import pprint
from echo_ocr import card_to_stats
from character_id import get_character_name
from mapper import map_card_build
from scorer import echo_scorer

test_scorer_filename = "tests_input_scorer.json"
BASE_DIR = Path(__file__).parent
IMAGE_PATH = BASE_DIR/"test_cards"/"card13.jpeg"
warnings.filterwarnings("ignore")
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

def profile_card_execution(image_path):
    t0 = time.perf_counter()
    character_name = get_character_name(image_path)
    t1 = time.perf_counter()
    char_id_duration = (t1 - t0) * 1000
    t2 = time.perf_counter()
    echo_data = card_to_stats(image_path)
    t3 = time.perf_counter()
    echo_ocr_duration = (t3 - t2) * 1000
    t4 = time.perf_counter()    
    mapped_data = map_card_build(character_name, echo_data)
    report = echo_scorer(mapped_data)
    t5 = time.perf_counter()
    math_duration = (t5- t4) * 1000
    total_duration = (t5 - t0) * 1000

    print("==========================")
    print("PERFORMANCE BREAKDOWN")
    print(f"character ID : {round(char_id_duration,2)}s ms")
    print(f"echo OCR : {round(echo_ocr_duration,2)} ms")
    print(f"math : {round(math_duration,2)} ms")
    print(f"Total Time : {round(total_duration, 2)} ms")
    print("==========================")   
    return report

if __name__ == "__main__":
    #batch_test_mapper()
    #test_scorer(test_scorer_filename)
    #batch_test_scorer("batch_test_data.json")
    pprint(profile_card_execution(IMAGE_PATH), sort_dicts=False)