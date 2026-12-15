import cv2
import numpy as np

def nothing(x):
    pass

cv2.namedWindow("ROI Tuner",cv2.WINDOW_NORMAL)

# Create trackbars for each point: P1 (BL), P2 (TL), P3 (TR), P4 (BR)
for name in ["x1", "y1", "x2", "y2", "x3", "y3", "x4", "y4"]:
    cv2.createTrackbar(name, "ROI Tuner", 0, 100, nothing)

# Set some default positions
defaults = {
    "x1": 10, "y1": 100,
    "x2": 40, "y2": 60,
    "x3": 60, "y3": 60,
    "x4": 90, "y4": 100
}
for k, v in defaults.items():
    cv2.setTrackbarPos(k, "ROI Tuner", v)

# Load dashcam video
cap = cv2.VideoCapture("car/test_video(5).mp4")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  # Restart from frame 0
            continue
            #break

    
    h, w = frame.shape[:2]

    # Read all trackbar values
    x1 = int(w * (cv2.getTrackbarPos("x1", "ROI Tuner") / 100))
    y1 = int(h * (cv2.getTrackbarPos("y1", "ROI Tuner") / 100))
    x2 = int(w * (cv2.getTrackbarPos("x2", "ROI Tuner") / 100))
    y2 = int(h * (cv2.getTrackbarPos("y2", "ROI Tuner") / 100))
    x3 = int(w * (cv2.getTrackbarPos("x3", "ROI Tuner") / 100))
    y3 = int(h * (cv2.getTrackbarPos("y3", "ROI Tuner") / 100))
    x4 = int(w * (cv2.getTrackbarPos("x4", "ROI Tuner") / 100))
    y4 = int(h * (cv2.getTrackbarPos("y4", "ROI Tuner") / 100))

    # Polygon with 4 points
    polygon = np.array([[
        (x1, y1),
        (x2, y2),
        (x3, y3),
        (x4, y4)
    ]], np.int32)

    # Overlay the ROI polygon
    overlay = frame.copy()
    cv2.fillPoly(overlay, polygon, (0, 255, 0))  # filled polygon
    blended = cv2.addWeighted(overlay, 0.4, frame, 0.6, 0)

    # Draw the polygon border
    cv2.polylines(blended, polygon, isClosed=True, color=(0, 0, 255), thickness=2)

    cv2.imshow("ROI Tuner", blended)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        print("Final Polygon (x, y):")
        print(f"P1: ({x1}, {y1}), P2: ({x2}, {y2}), P3: ({x3}, {y3}), P4: ({x4}, {y4})")
        break

cap.release()
cv2.destroyAllWindows()
