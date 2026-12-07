
import cv2
import mediapipe as mp
import time

from gesture_classifier import GestureClassifier
from speech_output import SpeechOutput


# Initialize hand detection
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

classifier = GestureClassifier()
speaker = SpeechOutput()

# Open webcam
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Cannot open camera.")
    hands.close()
    raise SystemExit

# Gesture timing
candidate_message = ""
candidate_start = time.time()
last_spoken_message = ""
last_spoken_time = 0

STABLE_SECONDS = 1.0
REPEAT_SECONDS = 3.0

print("SMART COMMUNICATION SYSTEM STARTED!")
print("Show a hand gesture to communicate.")
print("Press Q to exit.")

try:
    while True:
        success, frame = camera.read()

        if not success:
            print("Cannot read camera.")
            break

        # Mirror the webcam image
        frame = cv2.flip(frame, 1)

        # Detect hand
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)

        landmarks = None

        if results.multi_hand_landmarks:
            hand = results.multi_hand_landmarks[0]
            landmarks = hand.landmark

            mp_draw.draw_landmarks(
                frame,
                hand,
                mp_hands.HAND_CONNECTIONS
            )

        # Recognize gesture
        message = classifier.classify(landmarks)

        # Display message
        cv2.putText(
            frame,
            message,
            (10, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

        cv2.imshow("Smart Communication System", frame)

        # Speak only after the gesture remains stable
        now = time.time()

        if message in ["Show your hand", "Gesture not recognized"]:
            candidate_message = ""
            candidate_start = now
            last_spoken_message = ""

        else:
            if message != candidate_message:
                candidate_message = message
                candidate_start = now

            elif now - candidate_start >= STABLE_SECONDS:

                should_speak = (
                    message != last_spoken_message
                    or now - last_spoken_time >= REPEAT_SECONDS
                )

                if should_speak:
                    speaker.speak(message)
                    last_spoken_message = message
                    last_spoken_time = time.time()

        # Exit when Q is pressed
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    camera.release()
    hands.close()
    cv2.destroyAllWindows()

print("Smart Communication System stopped.")