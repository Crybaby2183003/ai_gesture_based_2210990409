
from flask import Flask, render_template, jsonify
import threading
import cv2
import numpy as np
from pynput.keyboard import Controller

app = Flask(__name__)

keyboard = Controller()
current_gesture = "NONE"

def release_keys():
    try:
        keyboard.release('w')
        keyboard.release('a')
        keyboard.release('s')
        keyboard.release('d')
    except:
        pass

def control_game(gesture):
    release_keys()

    if gesture == "FORWARD":
        keyboard.press('w')
    elif gesture == "BRAKE":
        keyboard.press('s')
    elif gesture == "LEFT":
        keyboard.press('a')
    elif gesture == "RIGHT":
        keyboard.press('d')

def gesture_loop():
    global current_gesture

    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    while True:
        success, frame = cap.read()

        if not success:
            continue

        frame = cv2.flip(frame, 1)

        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        lower_skin = np.array([0, 20, 70], dtype=np.uint8)
        upper_skin = np.array([20, 255, 255], dtype=np.uint8)

        mask = cv2.inRange(hsv, lower_skin, upper_skin)

        kernel = np.ones((3, 3), np.uint8)
        mask = cv2.dilate(mask, kernel, iterations=2)

        contours, _ = cv2.findContours(
            mask,
            cv2.RETR_TREE,
            cv2.CHAIN_APPROX_SIMPLE
        )

        current_gesture = "NONE"

        if contours:
            contour = max(contours, key=cv2.contourArea)

            if cv2.contourArea(contour) > 5000:

                x, y, w, h = cv2.boundingRect(contour)

                center_x = x + w // 2
                center_y = y + h // 2

                frame_center_x = frame.shape[1] // 2
                frame_center_y = frame.shape[0] // 2

                cv2.rectangle(frame, (x, y), (x+w, y+h), (0,255,0), 2)

                if center_y < frame_center_y - 80:
                    current_gesture = "FORWARD"

                elif center_y > frame_center_y + 80:
                    current_gesture = "BRAKE"

                elif center_x < frame_center_x - 100:
                    current_gesture = "LEFT"

                elif center_x > frame_center_x + 100:
                    current_gesture = "RIGHT"

                control_game(current_gesture)

        cv2.putText(
            frame,
            f'Gesture: {current_gesture}',
            (20, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )

        cv2.imshow("Python 3.13 Gesture Controller", frame)

        if cv2.waitKey(1) == 27:
            break

    cap.release()
    cv2.destroyAllWindows()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/gesture")
def gesture():
    return jsonify({"gesture": current_gesture})

if __name__ == "__main__":
    thread = threading.Thread(target=gesture_loop)
    thread.daemon = True
    thread.start()

    app.run(debug=True)
