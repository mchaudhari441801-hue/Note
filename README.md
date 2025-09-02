# NoteVidX - Video Summarization and Visual Mapping Platform

A smart educational tool that helps students learn faster from long educational videos by generating concise summaries with visual references.

## Features

- **Video Processing**: Download and process YouTube videos
- **Audio Transcription**: Convert speech to text using OpenAI Whisper
- **Smart Summarization**: Generate concise summaries using NLP
- **Visual Extraction**: Extract key frames and slides from videos
- **Interactive Mapping**: Connect summary points to relevant visuals
- **Modern UI**: Clean, responsive interface with toggle views

## Technology Stack

### Frontend
- React.js with TypeScript
- Tailwind CSS for styling
- React Router for navigation
- React Hooks for state management

### Backend
- Python with FastAPI
- yt-dlp for video downloading
- moviepy for video processing
- OpenAI Whisper for transcription
- spaCy for text summarization

## Project Structure

```
notevidx/
├── frontend/          # React frontend application
├── backend/           # FastAPI backend server
├── requirements.txt   # Python dependencies
├── start.bat         # Windows startup script
├── start.sh          # Unix/Linux startup script
└── README.md         # This file
```

## Quick Start

### Option 1: Automatic Setup (Recommended)
**Windows:**
```bash
start.bat
```

**Unix/Linux/Mac:**
```bash
chmod +x start.sh
./start.sh
```

### Option 2: Manual Setup

1. **Backend Setup**:
   ```bash
   cd backend
   pip install -r requirements.txt
   uvicorn main:app --reload
   ```

2. **Frontend Setup**:
   ```bash
   cd frontend
   npm install
   npm start
   ```

3. **Access the Application**:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000

## API Endpoints

- `POST /process-video`: Process YouTube video and generate summary
- `GET /summaries`: Get all processed summaries
- `GET /summaries/{id}`: Get specific summary with visuals

## Processing Flow

1. User inputs YouTube video URL
2. Video is downloaded and converted to audio
3. Audio is transcribed using Whisper
4. Transcript is summarized using NLP
5. Key frames are extracted from video
6. Summary points are mapped to relevant visuals
7. Interactive result is displayed

## Features in Detail

- **Frame Deduplication**: Avoids infinite image extraction loops
- **Motion Detection**: Prevents irrelevant image selection
- **Timestamp Mapping**: Ensures accuracy in visual-text alignment
- **Interactive Navigation**: Click reference numbers to jump between text and visuals
- **Toggle Views**: Switch between text-only and image-only views 