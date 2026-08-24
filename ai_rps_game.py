import cv2
import mediapipe as mp
import pygame
import random
import sys

# ================= 기본 세팅 =================
pygame.init()
screen = pygame.display.set_mode((640, 480))
pygame.display.set_caption("AI 가위바위보 오락실")

font = pygame.font.SysFont("malgungothic", 45)
small_font = pygame.font.SysFont("malgungothic", 30)

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
cap = cv2.VideoCapture(0)

choices = ["가위", "바위", "보"]
user_choice = "준비"
com_choice = "대기"
result_text = "스페이스바를 눌러 대결!"

# ================= 무한 게임 루프 =================
while True:
    # 1. 종료 및 스페이스바 입력 감지
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            cap.release()
            pygame.quit()
            sys.exit()
            
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                # 컴퓨터가 셋 중 하나를 무작위로 선택
                com_choice = random.choice(choices)
                
                # 누가 이겼는지 심판 보기
                if user_choice == "준비":
                    result_text = "손을 먼저 인식시켜주세요!"
                elif user_choice == com_choice:
                    result_text = "무승부!"
                elif (user_choice == "가위" and com_choice == "보") or \
                     (user_choice == "바위" and com_choice == "가위") or \
                     (user_choice == "보" and com_choice == "바위"):
                    result_text = "나의 승리!!"
                else:
                    result_text = "컴퓨터 승리ㅠㅠ"

    # 2. 카메라 영상 읽기 및 좌우 반전
    success, img = cap.read()
    if not success: continue
    
    img = cv2.flip(img, 1) # 거울 모드
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    
    # 3. AI 손가락 추적 및 모양 판단
    res = hands.process(img_rgb)
    
    if res.multi_hand_landmarks:
        for hand_landmarks in res.multi_hand_landmarks:
            # 펴진 손가락 개수 세기 (엄지 제외 4개 손가락 검사)
            fingers_open = 0
            if hand_landmarks.landmark[8].y < hand_landmarks.landmark[6].y: fingers_open += 1  # 검지
            if hand_landmarks.landmark[12].y < hand_landmarks.landmark[10].y: fingers_open += 1 # 중지
            if hand_landmarks.landmark[16].y < hand_landmarks.landmark[14].y: fingers_open += 1 # 약지
            if hand_landmarks.landmark[20].y < hand_landmarks.landmark[18].y: fingers_open += 1 # 소지
            
            # 개수로 가위/바위/보 판단
            if fingers_open == 0:
                user_choice = "바위"
            elif fingers_open == 2:
                user_choice = "가위"
            elif fingers_open == 4:
                user_choice = "보"

    # 4. OpenCV 사진을 Pygame 화면으로 변환해서 그리기
    img_surface = pygame.image.frombuffer(img_rgb.tobytes(), img_rgb.shape[1::-1], "RGB")
    screen.blit(img_surface, (0, 0))

    # 5. 화면에 예쁜 글씨 출력하기
    user_txt = font.render(f"나의 패: {user_choice}", True, (0, 255, 0))
    com_txt = font.render(f"컴퓨터 패: {com_choice}", True, (255, 0, 0))
    res_txt = font.render(result_text, True, (255, 255, 0))
    info_txt = small_font.render("도전하려면 SPACEBAR를 누르세요", True, (255, 255, 255))
    
    # 글씨를 화면에 배치할 좌표 (x, y)
    screen.blit(user_txt, (20, 20))
    screen.blit(com_txt, (20, 80))
    screen.blit(res_txt, (20, 160))
    screen.blit(info_txt, (20, 420))

    # 6. 화면 업데이트
    pygame.display.update()
