import cv2
import mediapipe as mp
import math
import numpy as np
import time
from pathlib import Path

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
RunningMode = mp.tasks.vision.RunningMode

MODEL = str(Path(__file__).resolve().parent / "hand_landmarker.task")

HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17)
]

CONTACT_RATIO = 0.35

gesture_definitions = {
    (True, True, True, True, True): "PALM",
    (False, False, False, False, False): "FIST",
        (True, False, False, False, False): "THUMBS",
    (False, True, True, False, False): "TWO",
    (False, True, True, True, False): "THREE",
    (False, True, True, True, True): "FOUR",
    (False, True, False, False, True): "DIO HORNS",
    (True, True, False, False, True): "THWIP",
    (False, False, True, False, False): "THE BIRD",
    (True, False, False, False, True): "ON CALL",
    (True, True, False, False, False): "FINGER GUNS",
    #TBA: (False, False, True, True, True): "OK"
}

dual_gesture_definitions = {
    "PALM": "ABSOLUTE CINEMA",
    "FINGER GUNS": "TRIGONOMETRY"
}
 # Below is a temporary solution
CONTACT_GESTURES = [ #("NAME", (landmark_a, landmark_b), (thumb, index, middle, ring, pinky))
    ("OK", (4, 8), (None, None, True, True, True)),        
 ]

options = HandLandmarkerOptions(
    base_options=BaseOptions(
        model_asset_path=MODEL
    ),
    running_mode=RunningMode.VIDEO,
    num_hands=2,
    min_hand_detection_confidence=0.5,
    min_hand_presence_confidence=0.5,
    min_tracking_confidence=0.5
)

class OneEuroFilter:
    def __init__(self, min_cutoff=1.0, beta=0.0, d_cutoff=1.0):
        self.min_cutoff = min_cutoff
        self.beta = beta
        self.d_cutoff = d_cutoff
        self.x_prev = None
        self.dx_prev = None
        self.t_prev = None

    def __call__(self, x, t):
        x = np.asarray(x, dtype=float)
        if self.t_prev is None:
            self.x_prev, self.dx_prev, self.t_prev = x, np.zeros_like(x), t
            return x

        te = t - self.t_prev
        if te <= 0:
            return self.x_prev

        # 1. smoothed speed
        dx = (x - self.x_prev) / te
        dx_hat = exponential_smoothing(smoothing_factor(te, self.d_cutoff), dx, self.dx_prev)

        cutoff = self.min_cutoff + self.beta * np.abs(dx_hat)

        x_hat = exponential_smoothing(smoothing_factor(te, cutoff), x, self.x_prev)

        self.x_prev, self.dx_prev, self.t_prev = x_hat, dx_hat, t
        return x_hat

def smoothing_factor(t_e, cutoff): #OEF - alpha calc
    r = 2 * math.pi * cutoff * t_e
    return r / (r + 1)

def exponential_smoothing(a, x, x_prev): #OEF - output calc
    return a * x + (1 - a) * x_prev

def distance(a, b):
    return math.dist(a, b)

def classify_thumb(hand):
    pinky_mcp = hand[17]
    if distance(hand[4], pinky_mcp) <= distance(hand[3], pinky_mcp):
        return False
    return distance(hand[4], hand[5]) > 0.5 * distance(hand[0], hand[9])

def classify_hand_direction(hand, margin=1.5): #second temporary solution
    wrist_knuckle_vector = hand[9, :2] - hand[0, :2]

    x_dist, y_dist = wrist_knuckle_vector
    if abs(y_dist) > margin * abs(x_dist):
        if y_dist < 0:
            return "UP"
        else:
            return "DOWN"
    if abs(x_dist) > margin * abs(y_dist):
        if x_dist > 0:
            return "RIGHT"
        else:
            return "LEFT"
    return "TILTED"

def classify_gesture(hand):
    # Wrist, finger PIP joints, and fingertips
    wrist = hand[0]

    fingers = [
        (8, 6),    # Index
        (12, 10),  # Middle
        (16, 14),  # Ring
        (20, 18),  # Pinky
    ]

    extended = [classify_thumb(hand)]

    for tip_idx, pip_idx in fingers:
        tip_distance = distance(wrist, hand[tip_idx])
        pip_distance = distance(wrist, hand[pip_idx])

        extended.append(tip_distance > pip_distance * 1.15)

        hand_size = distance(wrist, hand[9])
    for name, (a, b), pattern in CONTACT_GESTURES:
        touching = distance(hand[a], hand[b]) / hand_size < CONTACT_RATIO
        #print(name, round(distance(hand[a], hand[b]) / hand_size, 2), extended) - test, no longer needed
        if touching:
            for p, e in zip(pattern, extended):
                if p is None or p == e:
                    return name

    extended_tup = tuple(extended)
    return gesture_definitions.get(extended_tup, "UNKNOWN")

def main() -> None:
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    timestamp_ms = 0
    filters = {}

    try:
        with HandLandmarker.create_from_options(options) as landmarker:
            prev_time = time.perf_counter()
            while cap.isOpened():
                ret, frame = cap.read()

                if not ret:
                    break

                frame = cv2.flip(frame, 1)

                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                mp_image = mp.Image(
                    image_format=mp.ImageFormat.SRGB,
                    data=rgb
                )
                timestamp_ms += 33
                results = landmarker.detect_for_video(
                    mp_image, timestamp_ms
                )
                height, width, _ = frame.shape

                gestures = {}
                if results.hand_landmarks:
                    for hand_landmarks, world_landmarks, handedness in zip(results.hand_landmarks, results.hand_world_landmarks, results.handedness):
                        side = handedness[0].category_name
                        raw = side
                        if raw == "Right":
                            side = "LEFT"
                        else:
                            side = "RIGHT"

                        if side not in filters:
                            filters[side] = OneEuroFilter()
                        world = np.array([(p.x, p.y, p.z) for p in world_landmarks])
                        smoothed = filters[side](world, time.perf_counter())
                        gesture = classify_gesture(smoothed)
                        thundex_spread = distance(smoothed[4], smoothed[8]) * 100   
                        victory_spread = distance(smoothed[8], smoothed[12]) * 100
                        pointing = classify_hand_direction(smoothed)
                        points = []

                        for landmark in hand_landmarks:
                            x = int(landmark.x * width)
                            y = int(landmark.y * height)
                            points.append((x, y))

                        if (points[5][0] < points[17][0]) == (side == "RIGHT"):
                            facing = "PALM"
                        else:
                            facing = "BACK"
                        

                        if gesture == "THUMBS":
                            gesture = "THUMBS UP" if points[4][1] < points[2][1] else "THUMBS DOWN"

                        if gesture == "TWO":
                            gesture = "VICTORY" if victory_spread >= 5 else "TWO"
                        gestures[side] = gesture


                        for start, end in HAND_CONNECTIONS:
                            cv2.line(
                                frame,
                                points[start],
                                points[end],
                                (0, 255, 0),
                                2
                            )

                        for x, y in points:
                            cv2.circle(
                                frame,
                                (x, y),
                                5,
                                (0, 0, 255),
                                cv2.FILLED
                            )
                        label_x = max(10, min(points[0][0], width - 180))
                        label_y = max(30, points[0][1] - 20)
                        cv2.putText(
                            frame,
                            f"{side} {facing} {pointing}: {gesture}", 
                            (label_x, label_y),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.7,
                            (255, 255, 0),
                            2,
                        )
                        left, right = gestures.get("LEFT"), gestures.get("RIGHT")
                        if left and left == right and left != "UNKNOWN":
                            both_gesture = left
                            if both_gesture in dual_gesture_definitions:
                                both_gesture = dual_gesture_definitions[both_gesture]
                            cv2.putText(frame, f"BOTH: {both_gesture}", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)
                else:
                    filters.clear()
                    cv2.putText(
                        frame,
                        "NO HAND DETECTED",
                        (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 0, 255),
                        2
                    )
                now = time.perf_counter()
                fps = 1 / (now - prev_time)
                prev_time = now

                cv2.putText(
                    frame,
                    f"FPS: {fps:.1f}",
                    (20, frame.shape[0] - 20),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2
                )
                cv2.imshow("MediaPipe Hands", frame)

                key = cv2.waitKey(1) & 0xFF

                if key == 27 or cv2.getWindowProperty("MediaPipe Hands", cv2.WND_PROP_VISIBLE) < 1:
                    break

    finally:
        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
