import streamlit as st
import cv2
import pandas as pd
from datetime import datetime

st.title("Face Attendance System (No dlib)")

run = st.checkbox('Start Camera')

face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
)

cap = cv2.VideoCapture(0)

attendance = []

FRAME_WINDOW = st.image([])

while run:
    ret, frame = cap.read()
    if not ret:
        st.write("Camera not working")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        cv2.rectangle(frame, (x,y), (x+w,y+h), (0,255,0), 2)

        name = "Person"
        time = datetime.now().strftime("%H:%M:%S")
        attendance.append([name, time])

        cv2.putText(frame, name, (x,y-10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0,255,0), 2)

    FRAME_WINDOW.image(frame)

cap.release()

if attendance:
    df = pd.DataFrame(attendance, columns=["Name", "Time"])
    df.to_csv("attendance.csv", index=False)
    st.success("Attendance Saved!")