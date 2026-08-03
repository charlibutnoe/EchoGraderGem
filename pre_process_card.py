import cv2

def preprocess_for_ocr(crop, factor = 2.0):
    greyscale = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    brightened = cv2.convertScaleAbs(greyscale, alpha=1.4, beta=-15)
    upscaled = cv2.resize(brightened, (0,0), fx=factor,fy=factor, interpolation=cv2.INTER_CUBIC) 
    output =cv2.cvtColor(upscaled, cv2.COLOR_GRAY2BGR)

    return output

def get_processed_echoes(image_path):
    img = cv2.imread(image_path)
    if img is None:
        print("Image failed to load")
        return []
    height, width, _ = img.shape

    y2 = int(height*0.98)
    y1 = int(height*0.61)
    x1 = int(width*0.01)
    x2 = width//5 +10
    stride = int((width*0.98)/5)
    echoes = []

    for i in range(5):
        echo = img[y1:y2, x1:x2]
        #cv2.imwrite(f"echo{i+1}_original.png", echo)    
        echo_processed = preprocess_for_ocr(echo)
        echoes.append(echo_processed)
        #cv2.imwrite(f"echo{i+1}_processed.png", echo_processed)
        #print(x1, y1, x2, y2)
        #print(echo.shape)
        x1 += stride
        x2 += stride

    return echoes

if __name__ == "__main__":
    test_echoes = get_processed_echoes("test_card.jpeg")
    print(f"Successfully processed {len(test_echoes)} test crops.")    

