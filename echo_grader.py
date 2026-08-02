#takes in a wuwa build card and return a formatted report.
#Cli phase / hardcode image path. 

from pathlib import Path
from echo_ocr import card_to_stats
from character_id import get_character_name
from mapper import map_card_build
from scorer import echo_scorer

BASE_DIR = Path(__file__).parent
IMAGE_PATH = BASE_DIR/"test_cards"/"card13.jpeg"

def card_to_report(image_path):
    image_path = str(image_path)
    name = get_character_name(image_path)
    echo_data = card_to_stats(image_path)
    if not echo_data:
        print("FATAL ERROR: OCR failed")
        return
    mapper_output = map_card_build(name, echo_data)
    echo_grade = echo_scorer(mapper_output)
    return echo_grade

def print_report(report_data):
    if not report_data:
        print("FATAL ERROR: Failed to generate report for card!")
        return
    print("\n")
    print("=====================================\n")
    print(" ECHO SCORE REPORT          \n")
    print(f" Character : {report_data['character']}")
    print(f" Grade     : {report_data['letter_grade']}")
    print(f" Score     : {report_data['total_score']}")
    print("-------------------------------------\n")
    print(" INDIVIDUAL ECHO BREAKDOWN:\n")
    for item in report_data["individual_echo_scores"]:
        for slot, s in item.items():
            print(f" Slot {slot} : {s} pts")

#generating a report

if __name__ == "__main__":
    print_report(card_to_report(IMAGE_PATH))