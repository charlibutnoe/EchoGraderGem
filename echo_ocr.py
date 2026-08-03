from paddleocr import PaddleOCR
from pre_process_card import get_processed_echoes
import re

# Standard valid stat names in Wuthering Waves for fuzzy matching / validation
VALID_STAT_NAMES = [
    "Crit. DMG", "Crit. Rate", "ATK", "HP", "DEF", "Energy Regen",
    "Glacio DMG Bonus", "Fusion DMG Bonus", "Electro DMG Bonus",
    "Aero DMG Bonus", "Spectro DMG Bonus", "Havoc DMG Bonus",
    "Resonance Skill DMG Bonus", "Resonance Liberation DMG Bonus",
    "Basic Attack DMG Bonus", "Heavy Attack DMG Bonus", "Healing Bonus"
]

ocr = None

def _get_ocr_engine():
    global ocr
    if ocr is None:
        ocr = PaddleOCR(lang="en")
    return ocr

def clean_token(token):
    """
    Strips noise symbols (+, X, leading/trailing punctuation) from OCR tokens.
    """
    # Remove leading + or X (e.g. "+ ATK" -> "ATK", "XATK" -> "ATK", "X" -> "")
    cleaned = re.sub(r'^[*+\sX]+', '', token)
    #space normalizer so collapsed period-joined words are separated before label matching
    cleaned = re.sub(r'([a-zA-Z]+)\.([a-zA-Z]+)', r'\1. \2', cleaned)
    # Remove trailing garbage
    cleaned = cleaned.strip()
    return cleaned

def is_number(s):
    """Returns True if string is a float or percentage value."""
    # Strip any stray symbols before checking
    s_clean = s.replace("%", "").replace("+", "").strip()
    try:
        float(s_clean)
        return True
    except ValueError:
        return False

def has_english_letter(s):
    """Returns True if string contains valid ASCII letters."""
    return any(char.isascii() and char.isalpha() for char in s)

def is_valid_label_part(token):
    """
    Checks if a token matches or is part of a valid stat name.
    """
    if token in ["Bonus", "DMG Bonus"]:
        return True
    return any(token in stat or stat in token for stat in VALID_STAT_NAMES)

def ocr_parse(raw_text_list, echo_index=0):
    """
    Parses OCR output with sanitization and game-rule enforcement.
    """
    if not raw_text_list:
        return []

    # 1. Clean up tokens (remove '+', 'X', etc.)
    cleaned_tokens = []
    for token in raw_text_list:
        c = clean_token(token)
        if c:  # Keep non-empty strings
            cleaned_tokens.append(c)

    # 2. Skip leading garbage/icons until we hit actual English text
    start_idx = 0
    while start_idx < len(cleaned_tokens) and not has_english_letter(cleaned_tokens[start_idx]):
        start_idx += 1
    
    clean_list = cleaned_tokens[start_idx:]
    clean_list = [v for v in clean_list if len(v.strip()) > 1]

    # 3. Separate into Labels and Values
    stat_names = []
    stat_values = []

    for token in clean_list:
        if is_number(token):
            stat_values.append(token)
        elif token in ["Bonus", "DMG Bonus"] and stat_names:
            # Rejoin multi-line label splits
            stat_names[-1] = f"{stat_names[-1]} {token}"
        elif is_valid_label_part(token):
            stat_names.append(token)

    # 4. Pair labels and values
    parsed_stats = []
    for stat, val in zip(stat_names, stat_values):
        parsed_stats.append({"stat": stat, "value": val})

    # 5. HARDCODED GAME RULE ENFORCEMENT FOR SECONDARY MAIN STAT (Position Index 1)
    if len(parsed_stats) >= 2:
        second_stat = parsed_stats[1]
        val_str = second_stat["value"]

        # 4-Cost Echo (Secondary stat is ALWAYS flat ATK: 150)
        if val_str in ["150", "150.0"]:
            second_stat["stat"] = "ATK"

        # 3-Cost Echo (Secondary stat is ALWAYS flat ATK: 100)
        elif val_str in ["100", "100.0"]:
            second_stat["stat"] = "ATK"

        # 1-Cost Echo (Secondary stat is ALWAYS flat HP: 2280)
        elif val_str in ["2280", "2280.0"]:
            second_stat["stat"] = "HP"

    return parsed_stats

# ---PUBLIC API FUNCTION ---
def card_to_stats(image_path):
    """
    Primary entry point for external modules (e.g. grader.py).
    Takes a build card image path and returns structured stat data for all 5 Echoes.
    """    
    engine = _get_ocr_engine()
    echo_crops = get_processed_echoes(image_path)
    if not echo_crops:
        print(f"[-] Error: Could not process image at '{image_path}'")
        return []   
    batch_results = engine.predict(echo_crops)
    card_data = []
    for i, single_result in enumerate(batch_results):
        raw_texts = single_result[0]['rec_texts'] if single_result and single_result[0] else []
        echo_stats = ocr_parse(raw_texts)
        
        card_data.append({
            "echo_index": i + 1,
            "stats": echo_stats
        })

    return card_data 


def main():
    # --- RUNNING OCR PIPELINE ---
    ocr = PaddleOCR(lang="en")
    #echoes = get_processed_echoes("test_card.jpeg")
    echoes = get_processed_echoes("./test_cards/card1.jpeg")

    for i, echo in enumerate(echoes):
        print(f"\n====== Echo {i+1} ======")
        result = ocr.predict(echo)
        raw_texts = result[0]['rec_texts']
        print(raw_texts)
        
        structured_data = ocr_parse(raw_texts)
        
        for item in structured_data:
            print(f"  • {item['stat']}: {item['value']}")

def batch_test(l):
    ocr = PaddleOCR(lang="en")
    for j in range(l):
        filename = f"./test_cards/card{j+1}.jpeg"
        echoes = get_processed_echoes(filename)
        if not echoes:
            print(f"[-] Could not process card at: {filename}")
            continue
        print(f"\n++++++ Card{j+1} ++++++")
        for i, echo in enumerate(echoes):
            print(f"\n====== Echo {i+1} ======")
            result = ocr.predict(echo)
            raw_texts = result[0]['rec_texts']
            #print(raw_texts)
            
            structured_data = ocr_parse(raw_texts)
            
            for item in structured_data:
                print(f"  • {item['stat']}: {item['value']}")

def range_test(start, end):
    if end < start:
        print("wrong range indices!")
        return
    ocr = PaddleOCR(lang="en")
    for j in range(start, end+1):
        filename = f"./test_cards/card{j}.jpeg"
        echoes = get_processed_echoes(filename)
        if not echoes:
            print(f"[-] Could not process card at: {filename}")
            continue
        print(f"\n++++++ Card{j} ++++++")
        for i, echo in enumerate(echoes):
            print(f"\n====== Echo {i+1} ======")
            result = ocr.predict(echo)
            raw_texts = result[0]['rec_texts']
            #print(raw_texts)
            
            structured_data = ocr_parse(raw_texts)
            
            for item in structured_data:
                print(f"  • {item['stat']}: {item['value']}")

if __name__ == "__main__":
    #main()
    #batch_test(40)
    range_test(41,50)