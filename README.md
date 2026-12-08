# Speech-to-Text AI Application
### Procucev AI Tech Hiring Assignment

A browser-based, near-real-time multilingual Speech-to-Text application built using **FastAPI, Faster-Whisper and SQLite**.

The application captures audio from the user's microphone, processes it using the open-source Whisper Large-v3 Turbo model, automatically detects the spoken language and displays the generated transcript. Transcriptions are stored in a relational database, allowing users to view, edit and delete their previous records.

## Features

- **Real-Time Audio Capture:** Captures microphone audio directly through the browser.
- **Live Transcription Preview:** Displays recognized speech as audio is processed.
- **Multilingual Support:** Supports transcription across multiple languages using Whisper's automatic language detection.
- **Automatic Language Detection:** Identifies the spoken language without requiring manual selection.
- **AI-Powered Speech Recognition:** Uses the Faster-Whisper Large-v3 Turbo model for speech recognition.
- **Open-Source Technology:** Runs speech recognition locally without depending on paid speech-to-text APIs.
- **Database Integration:** Stores transcription records in SQLite.
- **Transcript History:** Displays previously saved transcriptions.
- **Edit Transcriptions:** Allows users to modify saved transcript text.
- **Delete Transcriptions:** Supports individual and bulk deletion of records.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.11 |
| Backend Framework | FastAPI |
| Speech Recognition | Faster-Whisper |
| AI Model | Whisper Large-v3 Turbo |
| Model Execution | CPU with INT8 quantization |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript |
| Audio Capture | Web Audio API |
| Real-Time Communication | WebSocket |

## Project Structure

```text
speech-to-text-assignment/
│
├── app/
│   ├── main.py
│   └── static/
│       └── index.html
│
├── requirements.txt
├── README.md
└── .gitignore
```

**Note:** The SQLite database (`transcriptions.db`) is created locally when the application runs. It is excluded from the Git repository.

## Prerequisites

Before running the application, make sure you have:

- Python 3.11 or later
- Git
- A working microphone
- A modern web browser
- Internet connectivity for the initial Whisper model download

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/speech-to-text-assignment.git
cd speech-to-text-assignment
```

Replace `YOUR-USERNAME` with your GitHub username.

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

### 4. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure the Whisper Model

The application uses the **Large-v3 Turbo** model for speech recognition.

In Windows PowerShell, select the model using:

```powershell
$env:WHISPER_MODEL="large-v3-turbo"
```

The application uses CPU execution with INT8 quantization.

The model is automatically downloaded when the application starts for the first time. Initial startup may take some time depending on your internet connection.

### 6. Start the Application

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### 7. Open the Application

Visit:

```text
http://127.0.0.1:8000
```

Allow microphone access when prompted.

## How to Use the Application

1. Open the application in your browser.
2. Click **Start Recording** and allow microphone access.
3. Speak clearly into the microphone.
4. Click **Stop Recording** when finished.
5. Wait while the audio is processed and transcribed.
6. View the final transcript displayed on the screen.
7. The completed transcript is automatically saved to the database.
8. Open the transcription history to view previous records.
9. Edit or delete individual records, or use the bulk deletion options.

## Database

The application uses **SQLite** as its relational database.

Transcription records are stored with the following information:

| Field | Description |
|---|---|
| id | Unique transcription record ID |
| text | Recognized or edited transcript |
| language | Detected language |
| created_at | Date and time of record creation |

The database is created locally as `transcriptions.db`.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/transcriptions` | Retrieve transcription history |
| PUT | `/api/transcriptions/{id}` | Update an existing transcription |
| DELETE | `/api/transcriptions/{id}` | Delete an individual transcription |
| WebSocket | `/ws/transcribe` | Receive audio and return transcription events |

The application also supports bulk deletion of selected transcription records through its implemented API route.

The WebSocket connection receives mono, 16 kHz, signed 16-bit PCM audio from the browser and sends transcription status and text updates.

## Speech Recognition Model

This application uses **Faster-Whisper with the Large-v3 Turbo model**.

Model configuration:

- Model: `large-v3-turbo`
- Device: `cpu`
- Compute type: `int8`
- Language detection: Automatic
- Task: Speech transcription

Large-v3 Turbo was selected as the final working model after testing different Whisper model configurations.

It provides a balance between transcription quality and processing speed.

## Limitations and Future Improvements

- Transcription accuracy depends on audio quality, background noise, pronunciation and language variations.
- The application processes audio in chunks to provide incremental transcript previews. The final transcript is generated after recording is stopped.
- CPU-based inference may take additional time for longer recordings.
- SQLite is suitable for this assignment and local usage. PostgreSQL could be considered for a larger multi-user deployment.
- Authentication, user-specific data isolation, rate limiting and production monitoring could be added in future versions.

## Future Enhancements

- Improve transcription accuracy for regional accents and mixed-language speech.
- Add user authentication and individual transcription histories.
- Support additional database systems.
- Optimize audio processing for faster transcription.
- Deploy the application to a cloud hosting platform.

## Assignment Information

**Project:** Real-Time Multilingual Speech-to-Text Application  
**Organization:** Procucev AI Tech Hiring Assignment  
**Primary Objective:** Build a browser-based speech recognition application with automatic language detection, real-time transcription updates and database-backed transcription history.