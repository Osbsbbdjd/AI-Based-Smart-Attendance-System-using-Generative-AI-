"""
utils.py — Helper Functions for the Attendance System
=======================================================
This file contains all the helper functions used by main.py.
Separating utilities keeps the code clean and easy to understand.

Functions:
- load_known_faces()     → Load face images from dataset folder
- mark_attendance()      → Write attendance to CSV
- get_todays_attendance()→ Read today's attendance from CSV
- generate_summary()     → Create a natural language summary
- try_ai_summary()       → Try to use Claude AI for the summary
"""

import os
import csv
import face_recognition
from datetime import datetime, date


# ---------------------------------------------------------------
# FUNCTION 1: Load Known Faces
# ---------------------------------------------------------------
def load_known_faces(dataset_folder):
    """
    Reads all images from the dataset/ folder and encodes each face.

    Each image file should be named after the person:
        dataset/
            Alice.jpg
            Bob.png
            Charlie.jpeg

    Returns:
        known_face_encodings (list): List of face encodings
        known_face_names     (list): Corresponding names
    """
    known_face_encodings = []
    known_face_names = []

    # Supported image file extensions
    supported_formats = (".jpg", ".jpeg", ".png", ".bmp")

    # Check if dataset folder exists
    if not os.path.exists(dataset_folder):
        print(f"  WARNING: '{dataset_folder}' folder not found. Creating it...")
        os.makedirs(dataset_folder)
        return known_face_encodings, known_face_names

    # Loop through every file in the dataset folder
    for filename in os.listdir(dataset_folder):

        # Only process image files
        if not filename.lower().endswith(supported_formats):
            continue

        # Extract the name from the filename (remove extension)
        # e.g., "Alice.jpg" → "Alice"
        name = os.path.splitext(filename)[0]

        # Build full path to the image
        image_path = os.path.join(dataset_folder, filename)

        # Load the image using face_recognition
        image = face_recognition.load_image_file(image_path)

        # Get the face encoding from the image
        # face_encodings() returns a LIST (there could be multiple faces)
        encodings = face_recognition.face_encodings(image)

        if len(encodings) == 0:
            # No face found in this image — skip it
            print(f"  WARNING: No face found in '{filename}'. Skipping.")
            continue

        if len(encodings) > 1:
            # Multiple faces found — use only the first one
            print(f"  WARNING: Multiple faces in '{filename}'. Using the first.")

        # Store the first (and ideally only) face encoding + name
        known_face_encodings.append(encodings[0])
        known_face_names.append(name)
        print(f"  ✔ Loaded face for: {name}")

    return known_face_encodings, known_face_names


# ---------------------------------------------------------------
# FUNCTION 2: Mark Attendance
# ---------------------------------------------------------------
def mark_attendance(name, csv_file="attendance.csv"):
    """
    Adds a person's name, today's date, and current time to the CSV file.
    Skips if the person is already marked for TODAY (no duplicates).

    CSV format:
        Name, Date, Time
        Alice, 2024-01-15, 09:30:45
        Bob,   2024-01-15, 09:31:02

    Args:
        name     (str): Name of the person to mark
        csv_file (str): Path to the CSV file (default: attendance.csv)
    """
    # Get today's date and current time as strings
    today     = date.today().strftime("%Y-%m-%d")   # e.g., "2024-01-15"
    now_time  = datetime.now().strftime("%H:%M:%S")  # e.g., "09:30:45"

    # ---- Check for duplicate (same person, same day) ----
    already_present_today = get_todays_attendance(csv_file)
    if name in already_present_today:
        # Already marked today — skip silently
        return

    # ---- Create the CSV file with headers if it doesn't exist ----
    file_exists = os.path.isfile(csv_file)

    with open(csv_file, mode="a", newline="") as f:
        writer = csv.writer(f)

        # Write headers only if file is brand new
        if not file_exists:
            writer.writerow(["Name", "Date", "Time"])

        # Write the attendance row
        writer.writerow([name, today, now_time])


# ---------------------------------------------------------------
# FUNCTION 3: Get Today's Attendance
# ---------------------------------------------------------------
def get_todays_attendance(csv_file="attendance.csv"):
    """
    Reads the CSV file and returns a list of names already marked today.

    This is used to prevent duplicate attendance entries.

    Returns:
        list: Names of people already marked as present today
    """
    today = date.today().strftime("%Y-%m-%d")
    present_today = []

    # If CSV doesn't exist yet, no one is marked
    if not os.path.isfile(csv_file):
        return present_today

    with open(csv_file, mode="r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Check if this row is from today
            if row.get("Date") == today:
                present_today.append(row["Name"])

    return present_today


# ---------------------------------------------------------------
# FUNCTION 4: Generate Summary (AI-powered or logic-based)
# ---------------------------------------------------------------
def generate_summary(all_known_names, csv_file="attendance.csv"):
    """
    Generates a natural-language attendance summary.

    First tries to use the Anthropic Claude API for a smart summary.
    If the API is not available, falls back to a simple logic-based summary.

    Args:
        all_known_names (list): All registered students/employees
        csv_file        (str) : Path to CSV file

    Returns:
        str: A natural language summary string
    """
    today = date.today().strftime("%Y-%m-%d")

    # Get today's attendance list
    present_names = get_todays_attendance(csv_file)

    # Calculate absent names
    absent_names = [n for n in all_known_names if n not in present_names]

    total     = len(all_known_names)
    present_n = len(present_names)
    absent_n  = len(absent_names)

    # ---- Try Claude AI first ----
    ai_summary = try_ai_summary(present_names, absent_names, today)

    if ai_summary:
        return f"[AI Summary]\n{ai_summary}"

    # ---- Fallback: Logic-based summary ----
    return logic_based_summary(present_names, absent_names, total, today)


# ---------------------------------------------------------------
# FUNCTION 5: Try Claude AI Summary (Optional)
# ---------------------------------------------------------------
def try_ai_summary(present_names, absent_names, date_str):
    """
    Attempts to generate a summary using the Anthropic Claude API.

    This is OPTIONAL. If the API key is not set or the package
    is not installed, this function returns None (no crash).

    To enable: set the ANTHROPIC_API_KEY environment variable
        Windows: set ANTHROPIC_API_KEY=your_key_here
        Mac/Linux: export ANTHROPIC_API_KEY=your_key_here

    Returns:
        str or None: AI-generated summary, or None if unavailable
    """
    try:
        import anthropic  # pip install anthropic

        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            return None  # No key set — use fallback

        client = anthropic.Anthropic(api_key=api_key)

        # Build the prompt for Claude
        prompt = f"""
You are an attendance management assistant.
Today is {date_str}.

Present students: {', '.join(present_names) if present_names else 'None'}
Absent students:  {', '.join(absent_names)  if absent_names  else 'None'}

Write a brief, friendly attendance summary in 2-3 sentences.
Include how many attended and who was absent (if any).
Keep it professional and easy to read.
"""

        message = client.messages.create(
            model="claude-opus-4-5",
            max_tokens=200,
            messages=[{"role": "user", "content": prompt}]
        )

        return message.content[0].text.strip()

    except ImportError:
        # anthropic package not installed
        return None
    except Exception:
        # API error (no internet, invalid key, etc.)
        return None


# ---------------------------------------------------------------
# FUNCTION 6: Logic-Based Summary (Fallback)
# ---------------------------------------------------------------
def logic_based_summary(present_names, absent_names, total, date_str):
    """
    Generates a natural-language summary WITHOUT any AI/API.
    Pure Python logic — always works offline.

    Returns:
        str: A human-readable attendance summary
    """
    present_n = len(present_names)
    absent_n  = len(absent_names)

    # Build the summary string dynamically
    lines = []
    lines.append(f"📅 Attendance Report for {date_str}")
    lines.append("-" * 40)

    if total == 0:
        lines.append("No students registered in the dataset.")
        return "\n".join(lines)

    # Main summary sentence
    if present_n == total:
        lines.append(f"🎉 Perfect attendance! All {total} students are present today.")
    elif present_n == 0:
        lines.append(f"❌ No students attended today out of {total} registered.")
    else:
        attendance_pct = round((present_n / total) * 100)
        lines.append(
            f"Today {present_n} out of {total} students attended "
            f"({attendance_pct}% attendance rate)."
        )

    # Present students list
    if present_names:
        lines.append(f"\n✅ Present ({present_n}): {', '.join(present_names)}")

    # Absent students list
    if absent_names:
        lines.append(f"❌ Absent  ({absent_n}): {', '.join(absent_names)}")

    return "\n".join(lines)
