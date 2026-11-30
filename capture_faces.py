import cv2
import os

roll_no = input("Enter Roll Number: ")
name = input("Enter Student Name: ")

student_folder = f"dataset/{roll_no}_{name}"

if not os.path.exists(student_folder):
    os.makedirs(student_folder)

cam = cv2.VideoCapture(0)

face_detector = cv2.CascadeClassifier(
    cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
)

count = 0

print("\nLook at the camera...")
print("Capturing 50 images...")

while True:

    ret, img = cam.read()

    if not ret:
        break

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    faces = face_detector.detectMultiScale(
        gray,
        scaleFactor=1.3,
        minNeighbors=5
    )

    for (x, y, w, h) in faces:

        count += 1

        face_img = gray[y:y+h, x:x+w]

        file_name = f"{student_folder}/{count}.jpg"

        cv2.imwrite(file_name, face_img)

        cv2.rectangle(
            img,
            (x, y),
            (x+w, y+h),
            (255, 0, 0),
            2
        )

        cv2.imshow('Face Capture', img)

    if cv2.waitKey(100) & 0xFF == 27:
        break

    if count >= 50:
        break

cam.release()
cv2.destroyAllWindows()

print("\nFace Capture Completed!")
print(f"Images Saved: {count}")