#this script identifies character name from their build card
import cv2
import re
from paddleocr import PaddleOCR
from pre_process_card import preprocess_for_ocr


"""
character_names = ["mornye", "yangyang:xuanling","hiyuki","cartethyia","denia","carlotta","augusta",
                   "phoebe","cantarella","the shorekeeper"]
"""

_global_ocr = None


def get_character_name(image_path, ocr_engine=None):
    #takes in an image and returns the character name
    global _global_ocr
    # 1. Use the engine passed in by external caller, OR lazy-load our own ONCE
    if ocr_engine is None:
        if _global_ocr is None:
            _global_ocr = PaddleOCR(lang="en")
        ocr_engine = _global_ocr
    img = cv2.imread(image_path)
    if img is None:
        print("Image failed to load!")
        return
    height, width, _ = img.shape

    #hard code the top left coordinates for the character name identification
    x1 = 0#left corner
    x2 = int(width*0.35)
    y1 = int(height*0.02)
    y2 = int(height*0.08)

    name_crop = preprocess_for_ocr(img[y1:y2,x1:x2])
    #cv2.imwrite("test_name_crop.png", name_crop)
    result = ocr_engine.predict(name_crop)
    if not result or not result[0] or 'rec_texts' not in result[0]:
        return None
    data_text = result[0]['rec_texts']
    for token in data_text:
        clean_name = re.sub(r'(?i)\s*(?:L?V\.?|LEVEL)?\s*\d+', '', token).strip()
        clean_name = clean_name.strip(' .,;:!-')
        if clean_name:
            return clean_name

    print("failed to extract character name!")
    return None


def main():
    #load in the image..
    image_path ="./test_cards/card10.jpeg"
    img = cv2.imread(image_path)
    if img is None:
        print("Image failed to load!")
        exit()
    height, width, _ = img.shape

    #hard code the top left coordinates for the character name identification
    x1 = 0 #left corner
    x2 = int(width*0.3)
    y1 = int(height*0.02)
    y2 = int(height*0.08)
    character_name_box = [x1,x2,y1,y2]

    name_crop = img[y1:y2,x1:x2]
    #name_crop_processed = preprocess_for_ocr(name_crop)
    #cv2.imwrite("test_name_crop.png", name_crop_processed)

    ocr = PaddleOCR(lang="en")

    result = ocr.predict(name_crop)

    print(result[0]['rec_texts'])


if __name__ == "__main__":
    #main()
    for i in range(38):
        print(get_character_name(f"./test_cards/card{i+1}.jpeg"))