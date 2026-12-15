import cv2
import numpy as np
def draw_roi_triangle(frame):
    height = frame.shape[0]
    width = frame.shape[1]

    # Define the same triangle points
    triangle = np.array([[
        (100, height),                   # Bottom-left
        (width - 100, height),          # Bottom-right
        (width // 2, height // 2 + 50)  # Top-middle
    ]], dtype=np.int32)

    # Draw the triangle (outline) on the frame
    triangle_frame = frame.copy()
    cv2.polylines(triangle_frame, triangle, isClosed=True, color=(0, 255, 0), thickness=3)

    return     cv2.imshow("Triangle frame that is considered",triangle_frame)
