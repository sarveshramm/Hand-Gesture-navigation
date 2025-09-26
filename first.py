import cv2
import mediapipe as mp
import tkinter as tk


# Gesture detection setup
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=2,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5
)
mp_draw = mp.solutions.drawing_utils


# Variables for gesture detection
prev_right_x = None


# Initialize main Tkinter window for toy
root = tk.Tk()
root.title("Gesture Toy")
canvas = tk.Canvas(root, width=400, height=400, bg="white")
canvas.pack()


toy = canvas.create_oval(180, 180, 220, 220, fill="blue")  # blue circle toy


# Toy position
pos_x, pos_y = 200, 200
step = 10


def move_toy(direction):
    global pos_x, pos_y
    if direction == "FORWARD":
        pos_y = max(20, pos_y - step)
    elif direction == "BACKWARD":
        pos_y = min(380, pos_y + step)
    elif direction == "LEFT":
        pos_x = max(20, pos_x - step)  # boundary fixed to 20 (toy radius)
    elif direction == "RIGHT":
        pos_x = min(380, pos_x + step)  # boundary fixed to 380
    # Update toy position
    canvas.coords(toy, pos_x - 20, pos_y - 20, pos_x + 20, pos_y + 20)


def count_fingers(hand_landmarks):
    tip_ids = [4, 8, 12, 16, 20]
    fingers = 0
    # Thumb
    if hand_landmarks.landmark[tip_ids[0]].x < hand_landmarks.landmark[tip_ids[0] - 1].x:
        fingers += 1
    # Other fingers
    for i in range(1, 5):
        if hand_landmarks.landmark[tip_ids[i]].y < hand_landmarks.landmark[tip_ids[i] - 2].y:
            fingers += 1
    return fingers


def recognize_gestures():
    global prev_right_x
    ret, frame = cap.read()
    if not ret:
        root.after(10, recognize_gestures)
        return
    frame = cv2.flip(frame, 1)
    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    direction = "STOP"
    left_hand_direction = None

    if results.multi_hand_landmarks and results.multi_handedness:
        # Separate info by hand label
        for hand_landmarks, handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
            label = handedness.classification[0].label  # 'Left' or 'Right'
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            fingers = count_fingers(hand_landmarks)

            if label == "Right":
                # Right hand controls forward/backward/left/right by wrist movements
                if fingers == 5:
                    direction = "FORWARD"
                elif fingers == 0:
                    direction = "BACKWARD"
                else:
                    wrist = hand_landmarks.landmark[0]
                    curr_x = wrist.x
                    if prev_right_x is not None:
                        diff_x = curr_x - prev_right_x
                        if diff_x > 0.04:
                            direction = "RIGHT"
                        elif diff_x < -0.04:
                            direction = "LEFT"
                        else:
                            direction = "STOP"
                    prev_right_x = curr_x

            elif label == "Left":
                # Left hand controls lateral turning
                # Closed fist (0 fingers) → LEFT, else → RIGHT
                if fingers == 0:
                    left_hand_direction = "LEFT"
                else:
                    left_hand_direction = "RIGHT"

        print(f"Left hand direction: {left_hand_direction}, Final move direction: {direction}")

    # If left hand gives turn command, override left/right from right hand
    if left_hand_direction in ("LEFT", "RIGHT"):
        direction = left_hand_direction

    move_toy(direction)
    cv2.imshow("Webcam Gesture Feed", frame)
    if cv2.waitKey(1) & 0xFF == 27:  # ESC key to quit
        root.quit()
        cap.release()
        cv2.destroyAllWindows()
        return
    root.after(10, recognize_gestures)


cap = cv2.VideoCapture(0)  # Or 0 depending on your webcam
recognize_gestures()
root.mainloop()
def recognize_gestures1():
    global prev_right_x
    ret, frame = cap.read()
    if not ret:
        root.after(10, recognize_gestures)
        return
    frame = cv2.flip(frame, 1)
    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    right_hand_direction = "STOP"
    left_hand_direction = None
    final_direction = "STOP"

    if results.multi_hand_landmarks and results.multi_handedness:
        for hand_landmarks, handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
            label = handedness.classification[0].label  # 'Left' or 'Right'
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            fingers = count_fingers(hand_landmarks)

            if label == "Right":
                if fingers == 5:
                    right_hand_direction = "FORWARD"
                elif fingers == 0:
                    right_hand_direction = "BACKWARD"
                else:
                    wrist = hand_landmarks.landmark[0]
                    curr_x = wrist.x
                    if prev_right_x is not None:
                        diff_x = curr_x - prev_right_x
                        if diff_x > 0.04:
                            right_hand_direction = "RIGHT"
                        elif diff_x < -0.04:
                            right_hand_direction = "LEFT"
                        else:
                            right_hand_direction = "STOP"
                    prev_right_x = curr_x

            elif label == "Left":
                if fingers == 0:
                    left_hand_direction = "LEFT"
                else:
                    left_hand_direction = "RIGHT"

        # Combine directions, prioritize left hand turning if present
        if left_hand_direction in ("LEFT", "RIGHT"):
            final_direction = left_hand_direction
        else:
            final_direction = right_hand_direction

    move_toy(final_direction)
    cv2.imshow("Webcam Gesture Feed", frame)
    if cv2.waitKey(1) & 0xFF == 27:
        root.quit()
        cap.release()
        cv2.destroyAllWindows()
        return
    root.after(10, recognize_gestures1)