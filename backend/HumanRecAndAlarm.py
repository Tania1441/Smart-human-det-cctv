"""This program aims to detect humans,
count the detection duration, and
if the detection duration exceeds a set value,
an alarm will sound."""

import cv2
import imutils
import numpy as np
from imutils.object_detection import non_max_suppression
import time

# Timestamp variable
tsd = [0, 0, 0, False]  # for detection

# Initialize human detection with HOG
hog = cv2.HOGDescriptor()
hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())

# Video input (you can use online video streams
# using rtsp and similar protocols)
filename = 'coba5'
cap = cv2.VideoCapture(filename + '.mp4')

# Check input video fps and initialize output video
fps = cap.get(cv2.CAP_PROP_FPS)
print("Frames per second using video.get(cv2.CAP_PROP_FPS): {0}".format(fps))
out = cv2.VideoWriter(
    'output ' + filename + '.avi',
    cv2.VideoWriter_fourcc(*'MJPG'),
    fps,
    (640, 480)
)

# Start processing video
while cap.isOpened():  # as long as the video is available, will always be true
    timer = cv2.getTickCount()
    # Read stream
    ret, frame = cap.read()
    if ret:
        # Resize to improve processing speed
        frame = cv2.resize(frame, (640, 480))

        # Detect regions likely to contain humans
        # and return as coordinates
        (regions, _) = hog.detectMultiScale(frame, winStride=(4, 4), padding=(4, 4), scale=1.2)

        # Use non_max_suppression to avoid
        # overlapping boxes for the same object
        regions = np.array([[x, y, x + w, y + h] for (x, y, w, h) in regions])
        pick = non_max_suppression(regions, probs=None, overlapThresh=0.65)

        # Draw boxes for the given coordinates
        for (xA, yA, xB, yB) in pick:
            cv2.rectangle(frame, (xA, yA), (xB, yB), (0, 255, 0), 2)

        # Get timestamp and duration data
        if len(regions) == 0:
            print('Human Not Detected')
        else:
            print('Human Detected')
            if tsd[3] == False:
                # First detection, take start time
                tsd[0] = time.time()
                tsd[3] = True
            elif tsd[3] == True:
                # Already detected before, take end time
                tsd[1] = time.time()
            tsd[2] = tsd[1] - tsd[0]
            print("Detection time: ")
            print(tsd, '\n')

        # Trigger alarm if detection duration exceeds threshold
        if (tsd[2] >= 10):
            print("Alarm Triggered!!!")
            playsound("Industrial Alarm.wav")
            break

        # Output Video
        out.write(frame.astype('uint8'))
        cv2.imshow("After NMS", frame)
        # Exit program by pressing 'q' on keyboard
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    # If video ends, exit program
    else:
        break

cap.release()
out.release()
cv2.destroyAllWindows()

print('Initial detection time: ', tsd[0], '\n')
print('Final detection time: ', tsd[1], '\n')
print('Detection duration: ', (tsd[1] - tsd[0]), ' seconds', '\n')
