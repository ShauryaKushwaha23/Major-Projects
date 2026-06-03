import numpy as np
import cv2
import imutils
import datetime

gun_cascade = cv2.CascadeClassifier('cascade.xml')
camera = cv2.VideoCapture(0)

gun_exist = False

while True:

    ret, frame = camera.read()
    if not ret:
        break

    frame = imutils.resize(frame, width=500)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    guns = gun_cascade.detectMultiScale(gray, 1.3, 5, minSize=(100, 100))

    if len(guns) > 0:
        gun_exist = True

    for (x, y, w, h) in guns:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

    cv2.imshow("Security feed", frame)

    # ✅ PROPER EXIT HANDLING
    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        break

# ✅ CLEAN RELEASE (THIS WAS MISSING / NOT SAFE BEFORE)
camera.release()
cv2.destroyAllWindows()
cv2.waitKey(1)

# Final log
if gun_exist:
    print("Gun detected at:", datetime.datetime.now())
else:
    print("No gun detected at:", datetime.datetime.now())