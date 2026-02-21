import pyautogui
import pytesseract
from PIL import Image
import time
import cv2
import os
import numpy as np
import requests
import json

import subprocess
from datetime import datetime
import os
api_keys = ['K83151492288957', 'K89541731588957', 'K83786887488957', 'K87149809888957', 'K83936986588957' ]
LOG_FILE = "log.log"
import easyocr
# from paddleocr import PaddleOCR
reader = easyocr.Reader(['en'])


# ocr_reader = PaddleOCR(use_angle_cls=True, lang='en', use_gpu=False, show_log=False)
# def solve_hanyang_captcha_paddle(cap_img):
#     """ PaddleOCR + 전처리 통합 함수 """
#     global api_call_count
#     try:
#         write_api_log()
        
#         # 1. 전처리 (확대 + 대비 + 노이즈 제거)
#         img = cv2.cvtColor(np.array(cap_img), cv2.COLOR_RGB2BGR)
#         img = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
#         enhanced = cv2.convertScaleAbs(img, alpha=1.5, beta=0)
#         gray = cv2.cvtColor(enhanced, cv2.COLOR_BGR2GRAY)
#         denoised = cv2.fastNlMeansDenoising(gray, h=10)

#         # 2. PaddleOCR 실행
#         result = ocr_reader.ocr(denoised, cls=True)
        
#         if result and result[0]:
#             detected_text = "".join([line[1][0] for line in result[0]])
#             return detected_text.replace(" ", "")
#     except Exception as e:
#         print(f"OCR Error: {e}")
#         return -1

def get_last_count_with_tail():
    """tail 명령어로 마지막 줄의 카운트를 빠르게 가져옴"""
    if not os.path.exists(LOG_FILE) or os.path.getsize(LOG_FILE) == 0:
        return 0
    try:
        # tail -n 1 실행하여 마지막 줄 획득
        result = subprocess.check_output(['tail', '-n', '1', LOG_FILE])
        last_line = result.decode('utf-8').strip()
        if not last_line:
            return 0
        # 마지막 공백 뒤의 숫자를 정수로 변환
        return int(last_line.split()[-1])
    except Exception:
        return 0

def write_api_log():
    """로그 기록 (MM/DD HH:MM 횟수)"""
    global api_call_count
    api_call_count += 1
    
    current_time = datetime.now().strftime("%m/%d %H:%M")
    
    # 파일을 매번 여는 대신 'a' 모드로 빠르게 추가
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"{current_time} {api_call_count}\n")

# 전역 변수 초기화
api_call_count = get_last_count_with_tail()


# Tesseract 경로 설정
pytesseract.pytesseract.tesseract_cmd = r'/usr/bin/tesseract'

# 좌표 설정 (주신 정보를 기반으로 절대 좌표 설정)
# 캡차 영역: 좌상단(796, 581)에서 우하단(895, 683)까지
CAPTCHA_BOX = (796, 581, 99, 102) # x, y, width, height
INPUT_FIELD = (941, 697)
SUBMIT_BUTTON = (1087, 699)
one = (143, 485)
two = (143, 556)
TARGET_A = (142, 484)
TARGET_B = (993, 651)

import pyautogui
import pytesseract
import cv2
import numpy as np

import pyautogui
import pytesseract
import cv2
import numpy as np
import time

def relogin():
    """
    특정 영역에서 '수' 글자를 감지하면 정해진 좌표를 순차적으로 클릭함
    """
    # 1. '수' 글자 감지 영역 설정 (x, y, width, height)
    x = 700
    y = 250
    width = 725 - 700  # 25
    height = 283 - 250 # 33
    CHECK_BOX = (x, y, width, height)

    try:
        # 2. 영역 캡처 및 전처리
        screenshot = pyautogui.screenshot(region=CHECK_BOX)
        img = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        
        # 작은 글자 인식을 위해 4배 확대 및 이진화
        img = cv2.resize(img, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

        # 3. OCR 실행
        detected_text = pytesseract.image_to_string(thresh, lang='kor', config='--psm 10').strip()
        

        # 4. '수'가 포함되어 있다면 클릭 시퀀스 실행
        if '수' in detected_text:
            
            # (1) 700 325 클릭
            pyautogui.click(700, 325)
            
            # (2) 2초 후 1650 167 클릭
            time.sleep(2.5)
            pyautogui.click(1650, 167)
            
            # (3) 2초 후 828 555 클릭
            time.sleep(2)
            pyautogui.click(828, 555)
            
            # (4) 2초 후 410 200 클릭
            time.sleep(2)
            pyautogui.click(410, 200)
            
            return True
        else:
            return False

    except Exception as e:
        print(f"relogin 함수 오류: {e}")
        return False


def is_input_button_present():
    """
    지정한 좌표 영역에서 '입력' 글자를 인식하여 True/False 반환
    좌상단: 1075, 688 / 우하단: 1109, 707 (y좌표 797은 오타로 간주하여 707로 교정)
    """
    # 1. 좌표를 기반으로 영역(x, y, width, height) 계산
    x = 1075
    y = 688
    width = 1109 - 1075  # 34
    height = 707 - 688   # 19 (주신 797은 영역이 너무 커서 707로 계산함)
    INPUT_BOX = (x, y, width, height)

    try:
        # 2. 해당 영역 캡처
        screenshot = pyautogui.screenshot(region=INPUT_BOX)
        
        # 3. OCR 인식률 향상을 위한 전처리
        img = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        # 작은 버튼이므로 3배 확대
        img = cv2.resize(img, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
        # 그레이스케일 및 이진화 (글자를 선명하게)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

        # 4. OCR 실행 (한글 언어팩 사용)
        custom_config = r'--psm 6'
        detected_text = pytesseract.image_to_string(thresh, lang='kor', config=custom_config)
        
        # 공백 제거 후 '입력' 포함 여부 확인
        clean_text = detected_text.replace(" ", "").strip()
        
        return "입력" in clean_text

    except Exception as e:
        print(f"입력 버튼 OCR 오류: {e}")
        return False

def is_confirm_button_present():
    """
    지정한 좌표 영역에서 '확인' 글자를 인식하여 True/False 반환
    좌상단: 980, 648 / 우하단: 1014, 670
    """
    # 1. 좌표를 기반으로 영역(x, y, width, height) 계산
    x = 980
    y = 648
    width = 1014 - 980  # 34
    height = 670 - 648  # 22
    CONFIRM_BOX = (x, y, width, height)

    try:
        # 2. 해당 영역 캡처
        screenshot = pyautogui.screenshot(region=CONFIRM_BOX)
        
        # 3. OCR 인식률 향상을 위한 전처리
        # PIL 이미지를 OpenCV 형식으로 변환
        img = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        # 3배 확대
        img = cv2.resize(img, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
        # 그레이스케일 변환 및 이진화
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

        # 4. OCR 실행 (한글 언어팩 'kor' 사용)
        # --psm 6: 단일 텍스트 블록으로 간주
        custom_config = r'--psm 6'
        detected_text = pytesseract.image_to_string(thresh, lang='kor', config=custom_config)
        
        # 공백 제거 후 '확인' 포함 여부 확인
        clean_text = detected_text.replace(" ", "").strip()
        
        if "확인" in clean_text:
            return True
        else:
            # 디버깅을 위해 인식된 텍스트 출력 (필요 시 주석 해제)
            # print(f"인식된 텍스트: {clean_text}")
            return False

    except Exception as e:
        print(f"OCR 오류 발생: {e}")
        return False




def solve_hanyang_captcha(image_path, api_key):
    """
    한양대 캡차를 전처리하고 OCR.space API를 통해 해결하는 통합 함수
    """
    try:
        # [수정] PIL 이미지를 OpenCV 형식(BGR)으로 즉시 변환
        img = cv2.cvtColor(np.array(image_path), cv2.COLOR_RGB2BGR)
            
        # 전처리 (2배 확대 및 대비 강화)
        img = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        enhanced = cv2.convertScaleAbs(img, alpha=1.5, beta=0)
        
        # [최적화] 파일 저장 없이 메모리에서 바로 인코딩
        _, img_encoded = cv2.imencode('.png', enhanced)
        img_bytes = img_encoded.tobytes()

        # API 호출
        # api_key = 'K83786887488957'#'K83786887488957'#'K87149809888957'#'K83936986588957'
        url = "https://api.ocr.space/parse/image"
        
        response = requests.post(url,
            files={'filename': ('image.png', img_bytes)}, # 바이트 데이터 전송
            data={
                'apikey': api_key,
                'language': 'eng',
                'isOverlayRequired': False,
                'OCREngine': 2 
            }, timeout=60) # 타임아웃을 조금 줄여 순환 속도 향상
        
        result_dict = response.json()
        
        if result_dict.get('OCRExitCode') == 1:
            parsed_text = result_dict['ParsedResults'][0]['ParsedText']
            clean_text = "".join(filter(str.isalnum, parsed_text))
            return clean_text[:4]
        else:
            # [수정] quit() 제거: 실패해도 다음 기회를 노려야 함
            print(f"API 응답 에러: {result_dict.get('ErrorMessage')}")
            return -1

    except Exception as e:
        current_time = datetime.now().strftime("%m/%d %H:%M")
        print(f"{current_time} 함수 오류(무시하고 계속): {e}")
        return -1

def preprocess_for_easyocr(image_obj):
    """
    EasyOCR 인식률을 높이기 위한 전처리 함수
    """
    # 1. PIL 이미지를 OpenCV 형식(BGR)으로 변환
    img = cv2.cvtColor(np.array(image_obj), cv2.COLOR_RGB2BGR)
    
    # 2. 이미지 크기 2배 확대 (작은 글자 인식 향상)
    img = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    
    # 3. 대비 강화 (글자를 더 진하게)
    enhanced = cv2.convertScaleAbs(img, alpha=1.5, beta=0)
    
    # 4. 그레이스케일 변환 및 노이즈 제거 (격자무늬 약화)
    gray = cv2.cvtColor(enhanced, cv2.COLOR_BGR2GRAY)
    denoised = cv2.fastNlMeansDenoising(gray, h=10)
    
    return denoised

def solve_hanyang_captcha_easy(cap_img):
    """
    EasyOCR 전용: 전처리(확대, 대비, 노이즈 제거) 후 인식
    """
    global api_call_count
    try:

        # 2. 전처리 단계 (preprocess_for_easyocr 로직 통합)
        # PIL -> OpenCV 변환
        img = cv2.cvtColor(np.array(cap_img), cv2.COLOR_RGB2BGR)
        
        # 2배 확대 (CUBIC 보간법으로 부드럽게)
        img = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        
        # 대비 강화 (글자색과 배경색 차이 극대화)
        enhanced = cv2.convertScaleAbs(img, alpha=1.5, beta=0)
        
        # 그레이스케일 변환
        gray = cv2.cvtColor(enhanced, cv2.COLOR_BGR2GRAY)
        
        # 노이즈 제거 (격자무늬 및 자잘한 점 제거)
        # h=10 정도로 설정하여 글자 형태는 유지하고 배경 노이즈만 지웁니다.
        denoised = cv2.fastNlMeansDenoising(gray, h=10)

        # 3. EasyOCR 실행 (전처리된 denoised 이미지 사용)
        # 영어+숫자 혼용이므로 별도의 allowlist 없이 모든 문자 허용
        result = reader.readtext(denoised, detail=0,
                                 allowlist='0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ')
        
        if result:
            # 인식된 모든 텍스트 조각을 하나로 합치고 공백 제거
            clean_text = "".join(result).replace(" ", "")
            return clean_text
            
    except Exception as e:
        print(f"EasyOCR 실행 중 에러: {e}")
        return -1
    return -1

print("초고속 매크로 시작... 중단하려면 Ctrl+C 또는 마우스를 화면 구석으로 이동")

try:
    while True:
        # 1. 기본 클릭 동작 (좌표 A 클릭 후 즉시 엔터)
        pyautogui.click(TARGET_A)
        # time.sleep(0.05)
        # pyautogui.press('enter')
        pyautogui.click(TARGET_B)


        cnt = 0
        if is_input_button_present() or relogin():
            while True:
                cap_img = pyautogui.screenshot(region=CAPTCHA_BOX)
                cap_img.save('debug_captcha.png')
                start_time = time.time()
                captcha_text = solve_hanyang_captcha_easy(cap_img)
                process_time = time.time() - start_time
                print(f"--- OCR 인식 완료 (소요시간: {process_time:.3f}초) ---")
                # captcha_text = solve_hanyang_captcha_paddle(cap_img)
                # for api in api_keys:
                #     captcha_text = solve_hanyang_captcha(cap_img, api)
                #     write_api_log()
                #     if captcha_text != -1:
                #         break

                # write_api_log()
                print(f"최종 입력 시도: {captcha_text}")
                
                if len(str(captcha_text)) != 4:
                    pyautogui.click(SUBMIT_BUTTON)
                    time.sleep(0.2)
                    if cnt == 4:
                        break
                    cnt += 1
                    continue

                pyautogui.click(INPUT_FIELD)
                time.sleep(0.2)
                pyautogui.write(captcha_text) 
                time.sleep(0.1)
                pyautogui.click(SUBMIT_BUTTON)
                time.sleep(0.1)
                break

except KeyboardInterrupt:
    print("\n종료되었습니다.")