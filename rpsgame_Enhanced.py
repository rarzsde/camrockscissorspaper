import cv2
import mediapipe as mp
import pygame
import random
import sys
import time

# ================= 기본 세팅 =================
pygame.init()
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("AI 가위바위보 오락실 Pro")

font = pygame.font.SysFont("malgungothic", 36, bold=True)
large_font = pygame.font.SysFont("malgungothic", 80, bold=True)
small_font = pygame.font.SysFont("malgungothic", 24)

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
cap = cv2.VideoCapture(0)

choices = ["가위", "바위", "보"]
user_choice = "손을 펼쳐주세요"
com_choice = "?"
result_text = "SPACEBAR를 눌러 시작!"

# 게임 상태 변수
state = "READY"  # READY, COUNTDOWN, RESULT
countdown_start_time = 0
COUNTDOWN_DURATION = 3  # 카운트다운 초

# 점수 관리
user_score = 0
com_score = 0

def draw_text_with_bg(surface, text, font, color, position, bg_color=(0, 0, 0, 150)):
    """글씨 배경에 반투명 상자를 넣어 가독성을 높이는 함수"""
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect(topleft=position)
    
    # 반투명 배경 생성
    bg_surface = pygame.Surface((text_rect.width + 20, text_rect.height + 10), pygame.SRCALPHA)
    bg_surface.fill(bg_color)
    
    surface.blit(bg_surface, (text_rect.x - 10, text_rect.y - 5))
    surface.blit(text_surface, text_rect)

# ================= 메인 루프 =================
clock = pygame.time.Clock()

while True:
    dt = clock.tick(30)
    
    # 1. 이벤트 처리
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            cap.release()
            pygame.quit()
            sys.exit()
            
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and state != "COUNTDOWN":
                state = "COUNTDOWN"
                countdown_start_time = time.time()
                com_choice = "?"
                result_text = "준비하세요!"

    # 2. 카메라 영상 읽기 및 처리
    success, img = cap.read()
    if not success:
        continue
    
    img = cv2.flip(img, 1)  # 거울 모드
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    res = hands.process(img_rgb)
    
    detected_gesture = "인식 불가"
    
    # 3. AI 손가락 인식 개선 알고리즘
    if res.multi_hand_landmarks:
        for hand_landmarks in res.multi_hand_landmarks:
            # Mediapipe 시각화 랜드마크 그리기
            mp_drawing.draw_landmarks(img_rgb, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            
            lm = hand_landmarks.landmark
            
            # 손가락 펴짐 여부 판단 (Y축 기준, 손바닥이 위/아래가 아닌 정면을 향할 때)
            fingers = []
            
            # 엄지 (X축 이동량 및 Y축 위치 조합 판단)
            if lm[4].x < lm[3].x:  # 오른손/왼손 반전 고려
                fingers.append(1)
            else:
                fingers.append(0)
                
            # 나머지 4개 손가락 (끝마디가 중간마디보다 위에 있는지 확인)
            for tip, pip in [(8, 6), (12, 10), (16, 14), (20, 18)]:
                if lm[tip].y < lm[pip].y:
                    fingers.append(1)
                else:
                    fingers.append(0)

            # 손모양 최종 판정
            total_fingers = sum(fingers[1:])  # 엄지 제외 손가락 수
            
            if total_fingers == 0:
                detected_gesture = "바위"
            elif total_fingers == 2 and fingers[1] == 1 and fingers[2] == 1:
                detected_gesture = "가위"
            elif total_fingers == 4 or sum(fingers) >= 4:
                detected_gesture = "보"
            elif total_fingers == 1 and fingers[1] == 1:  # 검지만 편 경우도 가위로 처리
                detected_gesture = "가위"

            user_choice = detected_gesture

    # 4. 카운트다운 및 승패 로직 처리
    if state == "COUNTDOWN":
        elapsed = time.time() - countdown_start_time
        remaining = COUNTDOWN_DURATION - int(elapsed)
        
        if remaining > 0:
            result_text = f"{remaining}..."
        else:
            # 카운트다운 종료시 판정 진행
            state = "RESULT"
            com_choice = random.choice(choices)
            
            if user_choice not in choices:
                result_text = "손이 인식되지 않았습니다!"
            elif user_choice == com_choice:
                result_text = "무승부!"
            elif (user_choice == "가위" and com_choice == "보") or \
                 (user_choice == "바위" and com_choice == "가위") or \
                 (user_choice == "보" and com_choice == "바위"):
                result_text = "나의 승리!!"
                user_score += 1
            else:
                result_text = "컴퓨터 승리!"
                com_score += 1

    # 5. 화면 rendering (OpenCV -> Pygame)
    img_surface = pygame.image.frombuffer(img_rgb.tobytes(), img_rgb.shape[1::-1], "RGB")
    screen.blit(img_surface, (0, 0))

    # 6. UI 정보 표시
    # 점수판
    draw_text_with_bg(screen, f"USER {user_score} : {com_score} COM", font, (255, 255, 255), (200, 10), (0, 0, 0, 180))
    
    # 패 정보
    draw_text_with_bg(screen, f"나의 패: {user_choice}", font, (0, 255, 128), (20, 60))
    draw_text_with_bg(screen, f"컴퓨터: {com_choice}", font, (255, 100, 100), (440, 60))
    
    # 결과 메시지 및 안내 문구
    if state == "COUNTDOWN":
        # 카운트다운 숫자를 화면 중앙에 크게 표시
        cd_text = large_font.render(result_text, True, (255, 255, 0))
        cd_rect = cd_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        screen.blit(cd_text, cd_rect)
    else:
        draw_text_with_bg(screen, result_text, font, (255, 255, 0), (20, 380))
        draw_text_with_bg(screen, "SPACEBAR를 눌러 게임 시작", small_font, (200, 200, 200), (20, 435))

    pygame.display.update()