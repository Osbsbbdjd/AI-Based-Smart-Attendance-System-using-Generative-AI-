# 🎓 AI Smart Attendance System — Setup Guide

A beginner-friendly face-recognition attendance system built with Python,
OpenCV, and the `face_recognition` library. No deep learning training needed!

---

## 📁 Project Structure

```
attendance_system/
│
├── main.py              ← Run this for terminal mode
├── app.py               ← Run this for Streamlit web UI
├── utils.py             ← Helper functions (load faces, mark attendance, summary)
├── requirements.txt     ← All Python packages needed
├── SETUP.md             ← This file
│
├── dataset/             ← PUT PHOTOS OF PEOPLE HERE
│   ├── Alice.jpg
│   ├── Bob.jpg
│   └── Charlie.png
│
└── attendance.csv       ← Auto-created when attendance is marked
```

---

## ✅ Step-by-Step Setup

### Step 1 — Install Python

Make sure you have **Python 3.8 or higher**.

Check your version:
```bash
python --version
```

Download Python from: https://www.python.org/downloads/

---

### Step 2 — Install CMake (Required for face_recognition)

The `face_recognition` library uses `dlib` which needs CMake to compile.

**Windows:**
```bash
pip install cmake
```
Or download from: https://cmake.org/download/

**Mac:**
```bash
brew install cmake
```

**Ubuntu/Linux:**
```bash
sudo apt-get install cmake
```

---

### Step 3 — Install dlib (Required for face_recognition)

**Windows (easiest — use a pre-built wheel):**
```bash
pip install dlib
```
> If that fails, try: `pip install dlib --no-cache-dir`
> Or download a pre-built .whl from: https://github.com/sachadee/Dlib

**Mac:**
```bash
pip install dlib
```

**Ubuntu/Linux:**
```bash
sudo apt-get install python3-dev libboost-all-dev
pip install dlib
```

---

### Step 4 — Install All Python Packages

```bash
pip install -r requirements.txt
```

Or install individually:
```bash
pip install opencv-python
pip install face_recognition
pip install numpy
pip install streamlit
pip install pandas
pip install Pillow
pip install anthropic        # Optional — for AI summary
```

---

### Step 5 — Add Photos to the Dataset Folder

1. Create a folder named `dataset` in the project directory (if not exists):
   ```bash
   mkdir dataset
   ```

2. Add one clear photo per person. **Name the file after the person:**
   ```
   dataset/
       Alice_Smith.jpg    → Name: Alice_Smith
       Bob_Jones.png      → Name: Bob_Jones
       Dr_Kumar.jpg       → Name: Dr_Kumar
   ```

3. **Photo tips for best accuracy:**
   - Use a clear, well-lit front-facing photo
   - One face per image (no group photos!)
   - JPG, PNG, or BMP format works
   - At least 150×150 pixels

---

### Step 6 — (Optional) Set Up Claude AI for Smart Summaries

If you want AI-generated natural language summaries:

1. Get a free API key from: https://console.anthropic.com/
2. Set it as an environment variable:

**Windows:**
```cmd
set ANTHROPIC_API_KEY=your_key_here
```

**Mac/Linux:**
```bash
export ANTHROPIC_API_KEY=your_key_here
```

> If you skip this, the system uses a built-in logic-based summary instead.
> It works perfectly without any API key!

---

## 🚀 How to Run

### Option A — Terminal Mode (Simple)

```bash
python main.py
```

- Opens your webcam
- Detects and recognizes faces in real-time
- Marks attendance automatically
- Press **Q** to quit
- Shows summary at the end

---

### Option B — Streamlit Web UI (Recommended)

```bash
streamlit run app.py
```

- Opens a beautiful web interface in your browser
- Shows live camera feed
- Displays attendance stats (Present / Absent / Total)
- Download attendance as CSV
- Generate AI summary with one click

---

## 📊 Attendance CSV Format

Attendance is saved to `attendance.csv` automatically:

```
Name,Date,Time
Alice,2024-01-15,09:30:45
Bob,2024-01-15,09:31:02
Charlie,2024-01-15,09:45:18
```

- **No duplicates** — each person is marked only once per day
- Entries persist across multiple runs

---

## 🤖 How the AI Summary Works

### With API Key (Claude AI):
```
📅 Attendance Report for 2024-01-15
Today, 3 out of 5 students attended class. Alice, Bob, and 
Charlie were present, while David and Emma were absent. 
The attendance rate was 60% today.
```

### Without API Key (Logic-Based Fallback):
```
📅 Attendance Report for 2024-01-15
----------------------------------------
Today 3 out of 5 students attended (60% attendance rate).

✅ Present (3): Alice, Bob, Charlie
❌ Absent  (2): David, Emma
```

Both versions work great — the AI version just sounds more natural!

---

## ❓ Troubleshooting

| Problem | Solution |
|--------|---------|
| `No module named face_recognition` | Run `pip install face_recognition` |
| `cmake not found` | Install cmake first (see Step 2) |
| `No face found in image` | Use a clearer, front-facing photo |
| Webcam not detected | Check camera index: change `cv2.VideoCapture(0)` to `(1)` |
| Low accuracy | Ensure good lighting and front-facing images in dataset |
| `dlib` won't install | Use a pre-built wheel (see Step 3 Windows instructions) |

---

## 💡 How Face Recognition Works (Simple Explanation)

```
[Dataset Photos] → Face Encoding (128 numbers)
                         ↓
[Webcam Frame]  → Face Encoding → Compare → Match? → Mark Attendance
```

1. **Encoding**: Each face is converted to a list of 128 numbers (a "fingerprint")
2. **Comparing**: The webcam face's numbers are compared to stored encodings
3. **Matching**: If the difference (distance) is less than 0.6, it's a match!
4. **Attendance**: Matched name + date + time → written to CSV

---

## 📚 Technologies Used

| Library | Purpose |
|---------|---------|
| `opencv-python` | Webcam capture, drawing boxes on screen |
| `face_recognition` | Face detection and recognition (built on dlib) |
| `numpy` | Array math for comparing face encodings |
| `csv` | Reading and writing attendance records |
| `streamlit` | Optional web UI |
| `anthropic` | Optional Claude AI for summaries |

---

## 🎯 Project Extensions (For Extra Credit)

- **Email Report**: Send daily attendance CSV via email using `smtplib`
- **Database**: Store attendance in SQLite instead of CSV
- **Multiple Cameras**: Handle multiple webcam inputs
- **Anti-Spoofing**: Detect printed photos vs real faces
- **Dashboard**: Charts using `matplotlib` or `plotly`

---

Made with ❤️ for college students learning Python and AI!
