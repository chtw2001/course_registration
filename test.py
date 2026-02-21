import pyautogui
import pytesseract
from PIL import Image
import time
import cv2
import os
import numpy as np
import requests
import json
CAPTCHA_BOX = (796, 581, 99, 102) # x, y, width, height
INPUT_FIELD = (941, 697)
SUBMIT_BUTTON = (1087, 699)

TARGET_A = (141, 559)
TARGET_B = (993, 651)


def solve_hanyang_captcha(image_path):
    """
    한양대 캡차를 전처리하고 OCR.space API를 통해 해결하는 통합 함수
    """
    try:
        # 1. 이미지 전처리 (확대 및 대비 강화)
        img = cv2.imread(image_path)
        if img is None:
            return ""
            
        # 2배 확대 및 대비 강화 (API 인식률 향상용)
        img = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        enhanced = cv2.convertScaleAbs(img, alpha=1.5, beta=0)
        temp_path = 'api_ready.png'
        cv2.imwrite(temp_path, enhanced)

        # 2. OCR.space API 호출
        api_key = 'K83936986588957'  # 무료 공용 키
        url = "https://api.ocr.space/parse/image"
        
        with open(temp_path, 'rb') as f:
            response = requests.post(url,
                files={'filename': f},
                data={
                    'apikey': api_key,
                    'language': 'eng',
                    'isOverlayRequired': False,
                    'OCREngine': 2  # 격자무늬에 강한 Engine 2 사용
                }, timeout=10)
        
        result_dict = response.json()
        
        # 3. 결과 분석 및 검증
        if result_dict.get('OCRExitCode') == 1:
            parsed_text = result_dict['ParsedResults'][0]['ParsedText']
            clean_text = "".join(filter(str.isalnum, parsed_text))
            return clean_text[:4]
        else:
            print("API 호출 실패:", result_dict.get('ErrorMessage'))
            quit()

    except Exception as e:
        print(f"함수 실행 중 오류 발생: {e}")
        quit()

cap_img = pyautogui.screenshot(region=CAPTCHA_BOX)
cap_img.save('debug_captcha.png')
captcha_text = solve_hanyang_captcha('debug_captcha.png')
print(f"최종 입력 시도: {captcha_text}")
pyautogui.click(INPUT_FIELD)
pyautogui.write(captcha_text) 
pyautogui.click(SUBMIT_BUTTON)
pyautogui.click(TARGET_B)