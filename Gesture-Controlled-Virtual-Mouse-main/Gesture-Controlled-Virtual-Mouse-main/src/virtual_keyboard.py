import cv2
import mediapipe as mp
import math
import pyautogui
import time
from playsound import playsound

class KeyboardGestureController:
    def __init__(self):
        self.kg_mode = 1
        self.last_pressed_key = None
        self.last_pressed_time = 0
        self.typed_text = ""

    def start(self):
        mp_hands = mp.solutions.hands
        hands = mp_hands.Hands(max_num_hands=1)
        mp_draw = mp.solutions.drawing_utils

        # Keyboard layout
        keyboard_layout = [
            [('Esc',1),('F1',1.2),('F2',1.2),('F3',1.2),('F4',1.2),('F5',1.2),('F6',1.2),('F7',1.2),('F8',1.2),('F9',1.2),('F10',1.1),('F11',1.1),('F12',1.1)],
            [('`',1),('1',1),('2',1),('3',1),('4',1),('5',1),('6',1),('7',1),('8',1),('9',1),('0',1),('-',1),('=',1),('Bksp',2)],
            [('Tab',1.5),('Q',1),('W',1),('E',1),('R',1),('T',1),('Y',1),('U',1),('I',1),('O',1),('P',1),('[',1),(']',1),('\\',1.52)],
            [('Caps',1.75),('A',1),('S',1),('D',1),('F',1),('G',1),('H',1),('J',1),('K',1),('L',1),(';',1),("'",1),('Enter',2.30)],
            [('Shift',2.25),('Z',1),('X',1),('C',1),('V',1),('B',1),('N',1),('M',1),(',',1),('.',1),('/',1),('Shift',2.83)],
            [('Ctrl',1.25),('Win',1.25),('Alt',1.25),('Space',6),('Alt',1.25),('Win',1.25),('Menu',1.25),('Ctrl',1.90)]
        ]

        special_keys = {
            'Space': 'space', 'Enter': 'enter', 'Bksp': 'backspace',
            'Tab': 'tab', 'Shift': 'shift', 'Ctrl': 'ctrl', 'Alt': 'alt',
            'Win': 'winleft', 'Caps': 'capslock'
        }

        cap = cv2.VideoCapture(0)
        screen_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        screen_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        start_x = 20
        start_y = 60

        # Compact keyboard dimensions for full rectangle shape
        # Compact keyboard dimensions with increased height
        unit_width = 35    # key width
        key_height = 55    # increased height for better visibility
        x_spacing = 2      # horizontal spacing
        y_spacing = 3    # vertical spacing between rows


        def is_pinch(thumb_tip, index_tip):
            dist = math.hypot(index_tip[0] - thumb_tip[0], index_tip[1] - thumb_tip[1])
            return dist < 30

        def draw_keyboard(img):
            y = start_y
            for row in keyboard_layout:
                x = start_x
                for key, w in row:
                    kw = int(unit_width * w)
                    if key == self.last_pressed_key and time.time() - self.last_pressed_time < 0.5:
                        color, thickness = (0, 255, 0), -1
                    else:
                        color, thickness = (255, 0, 255), 2

                    cv2.rectangle(img, (x, y), (x + kw, y + key_height), color, thickness)
                    font_scale = 0.55 if len(key) > 3 else 0.65
                    text_size = cv2.getTextSize(key, cv2.FONT_HERSHEY_SIMPLEX, font_scale, 2)[0]
                    text_x = x + (kw - text_size[0]) // 2
                    text_y = y + (key_height + text_size[1]) // 2
                    cv2.putText(img, key, (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX,
                                font_scale, (255, 255, 255), 2)
                    x += kw + x_spacing
                y += key_height + y_spacing

        def detect_key_press(x, y):
            y_cursor = start_y
            for row in keyboard_layout:
                x_cursor = start_x
                for key, w in row:
                    kw = int(unit_width * w)
                    if x_cursor < x < x_cursor + kw and y_cursor < y < y_cursor + key_height:
                        return key
                    x_cursor += kw + x_spacing
                y_cursor += key_height + y_spacing
            return None

        cv2.namedWindow("AI Virtual Keyboard", cv2.WINDOW_NORMAL)
        cv2.resizeWindow("AI Virtual Keyboard", screen_width, screen_height)

        while self.kg_mode:
            success, img = cap.read()
            img = cv2.flip(img, 1)
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            results = hands.process(img_rgb)

            draw_keyboard(img)
            cv2.putText(img, self.typed_text, (50, 40), cv2.FONT_HERSHEY_SIMPLEX,
                        1, (0, 255, 0), 2)

            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    mp_draw.draw_landmarks(img, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                    h, w, _ = img.shape
                    thumb_tip = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]
                    index_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
                    thumb_pos = (int(thumb_tip.x * w), int(thumb_tip.y * h))
                    index_pos = (int(index_tip.x * w), int(index_tip.y * h))

                    if is_pinch(thumb_pos, index_pos):
                        cx = (thumb_pos[0] + index_pos[0]) // 2
                        cy = (thumb_pos[1] + index_pos[1]) // 2
                        key = detect_key_press(cx, cy)
                        if key:
                            if key in special_keys:
                                pyautogui.press(special_keys[key])
                                if key == 'Bksp':
                                    self.typed_text = self.typed_text[:-1]
                                elif key == 'Space':
                                    self.typed_text += ' '
                                elif key == 'Enter':
                                    self.typed_text += '\n'
                                else:
                                    self.typed_text += f"[{key}]"
                            else:
                                pyautogui.press(key.lower())
                                self.typed_text += key
                            self.last_pressed_key = key
                            self.last_pressed_time = time.time()
                            try: playsound("click.mp3", block=False)
                            except: pass
                            cv2.waitKey(200)

            cv2.imshow("AI Virtual Keyboard", img)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                self.kg_mode = 0

        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    kg = KeyboardGestureController()
    kg.start()
