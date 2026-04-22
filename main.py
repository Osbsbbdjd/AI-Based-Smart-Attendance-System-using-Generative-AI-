"""
AI-Based Smart Attendance System
=================================
Uses OpenCV + face_recognition library to detect and recognize faces
from a webcam, then automatically logs attendance to a CSV file.

Author: Your Name
For: College Project

How it works:
1. Load known faces from the 'dataset/' folder
2. Open webcam and detect faces in real-time
3. Match detected faces with known faces
4. Mark attendance (avoid duplicate entries per day)
5. Generate an AI-powered attendance summary
"""

import cv2                          # For webcam and image processing
import face_recognition             # For face detection and recognition
import numpy as np                  # For array operations
import os                           # For file/folder operations
from datetime import datetime       # For getting current date and time
import csv                          # For reading/writing CSV files

# Import our helper functions from utils.py
from utils import (
    load_known_faces,
    mark_attendance,
    generate_summary,
    get_todays_attendance
)


def run_attendance_system():
    """
    Main function that runs the attendance system.
    Opens webcam, detects faces, and marks attendance.
    """

    print("=" * 50)
    print("  AI Smart Attendance System")
    print("  Press 'Q' to quit")
    print("=" * 50)

    # -------------------------------------------------------
    # STEP 1: Load all known faces from the dataset folder
    # -------------------------------------------------------
    print("\n[1/3] Loading known faces from 'dataset/' folder...")
    known_face_encodings, known_face_names = load_known_faces("dataset")

    if len(known_face_names) == 0:
        print("ERROR: No faces found in 'dataset/' folder!")
        print("Please add images of people (e.g., John.jpg) to the dataset folder.")
        return

    print(f"      Loaded {len(known_face_names)} people: {', '.join(known_face_names)}")

    # -------------------------------------------------------
    # STEP 2: Open the webcam
    # -------------------------------------------------------
    print("\n[2/3] Starting webcam...")
    video_capture = cv2.VideoCapture(0)  # 0 = default webcam

    if not video_capture.isOpened():
        print("ERROR: Could not open webcam. Please check your camera.")
        return

    print("      Webcam started successfully!")
    print("\n[3/3] Running face recognition... (Press Q to stop)\n")

    # Keep track of who we've already marked today (in-memory check for speed)
    already_marked_today = set(get_todays_attendance())

    # -------------------------------------------------------
    # STEP 3: Main loop — read frames and detect faces
    # -------------------------------------------------------
    while True:
        # Read one frame from the webcam
        ret, frame = video_capture.read()

        if not ret:
            print("ERROR: Failed to grab frame from webcam.")
            break

        # Resize frame to 1/4 size for FASTER face recognition processing
        # (smaller image = less pixels to process = faster)
        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)

        # Convert from BGR (OpenCV default) to RGB (face_recognition uses RGB)
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        # Find all face locations in the current frame
        # "hog" is faster than "cnn" — good for real-time use
        face_locations = face_recognition.face_locations(rgb_small_frame, model="hog")

        # Get the face encodings (unique fingerprint) for each detected face
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

        # Loop through each detected face
        for face_encoding, face_location in zip(face_encodings, face_locations):

            # Compare this face against all known faces
            # Returns a list of True/False for each known face
            matches = face_recognition.compare_faces(
                known_face_encodings,
                face_encoding,
                tolerance=0.6  # Lower = stricter matching (0.4 to 0.6 is good)
            )

            name = "Unknown"  # Default name if no match found

            # Calculate face distance (lower distance = better match)
            face_distances = face_recognition.face_distance(known_face_encodings, face_encoding)

            if len(face_distances) > 0:
                # Pick the index of the best (lowest distance) match
                best_match_index = np.argmin(face_distances)

                if matches[best_match_index]:
                    name = known_face_names[best_match_index]

            # -----------------------------------------------
            # STEP 4: Mark attendance if face is recognized
            # -----------------------------------------------
            if name != "Unknown" and name not in already_marked_today:
                mark_attendance(name)
                already_marked_today.add(name)
                print(f"  ✅ Attendance marked for: {name}")

            # -----------------------------------------------
            # STEP 5: Draw a box around the face on screen
            # -----------------------------------------------
            # Scale back up the face location (we resized to 1/4 earlier)
            top, right, bottom, left = face_location
            top    *= 4
            right  *= 4
            bottom *= 4
            left   *= 4

            # Choose box color: Green for known, Red for unknown
            color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)

            # Draw rectangle around the face
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)

            # Draw a filled rectangle for the name label background
            cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)

            # Write the person's name below the face box
            cv2.putText(
                frame,
                name,
                (left + 6, bottom - 6),
                cv2.FONT_HERSHEY_DUPLEX,
                0.8,
                (255, 255, 255),  # White text
                1
            )

        # Add a small instruction text at the top of the frame
        cv2.putText(
            frame,
            "Press Q to quit",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 0),  # Yellow text
            2
        )

        # Show the frame in a window
        cv2.imshow("AI Attendance System", frame)

        # Check if user pressed 'Q' key to quit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            print("\nQ pressed — stopping attendance system.")
            break

    # -------------------------------------------------------
    # STEP 6: Cleanup — release webcam and close windows
    # -------------------------------------------------------
    video_capture.release()
    cv2.destroyAllWindows()

    # -------------------------------------------------------
    # STEP 7: Generate and print attendance summary
    # -------------------------------------------------------
    print("\n" + "=" * 50)
    print("  ATTENDANCE SUMMARY")
    print("=" * 50)
    summary = generate_summary(known_face_names)
    print(summary)
    print("=" * 50)
    print("\nAttendance saved to: attendance.csv")


# This is the entry point — runs when you execute: python main.py
if __name__ == "__main__":
    run_attendance_system()
