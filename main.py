#where everything comes together
#playground/debugging center

from pprint import pprint
from echo_ocr import card_to_stats
from character_id import get_character_name
from mapper import map_card_build

filename = "./test_cards/card1.jpeg"
name = get_character_name(filename)
echo_data = card_to_stats(filename)
mapper_output = map_card_build(name, echo_data)

#print(f"+++  {name}. +++")
#print(f"Total Echoes parsed: {len(data)}")
print("\n--- testing mapper ---")
pprint(mapper_output, sort_dicts=False)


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

if __name__ == "__main__":
    batch_test_mapper()
