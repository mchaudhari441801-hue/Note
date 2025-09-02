import time
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import os
import uuid
import json
from typing import List, Optional
import aiofiles

from video_processor import VideoProcessor
from summarizer import TextSummarizer

app = FastAPI(title="NoteVidX API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for serving images
import os
static_dir = os.path.join(os.path.dirname(__file__), "static")
app.mount("/static", StaticFiles(directory=static_dir), name="static")

# Data models
class VideoRequest(BaseModel):
    url: str
    title: Optional[str] = None

class SummaryPoint(BaseModel):
    id: str
    text: str
    timestamp: float
    image_path: str
    reference_number: int

class SummaryResponse(BaseModel):
    id: str
    title: str
    original_url: str
    summary_points: List[SummaryPoint]
    total_duration: float
    created_at: str

# In-memory storage (replace with database in production)
summaries = {}

@app.post("/process-video", response_model=SummaryResponse)
async def process_video(request: VideoRequest, background_tasks: BackgroundTasks):
    """Process a YouTube video and generate summary with visuals"""
    try:
        # Generate unique ID for this processing job
        summary_id = str(uuid.uuid4())
        
        # Initialize processors
        video_processor = VideoProcessor()
        text_summarizer = TextSummarizer()
        
        # Process video in background
        background_tasks.add_task(
            process_video_background,
            summary_id,
            request.url,
            request.title,
            video_processor,
            text_summarizer
        )
        
        # Return immediate response with ID
        return SummaryResponse(
            id=summary_id,
            title=request.title or "Processing...",
            original_url=request.url,
            summary_points=[],
            total_duration=0,
            created_at=""
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def process_video_background(
    summary_id: str,
    url: str,
    title: str,
    video_processor: VideoProcessor,
    text_summarizer: TextSummarizer
):
    """Background task to process video"""
    start = time.time()
    print("[Timing] Start:", start)
    try:
        print("[Progress] Step 1: Downloading video and audio...")
        # Step 1
        t1 = time.time()
        video_info = await video_processor.download_video(url)
        print(f"[Progress] Downloaded video: {video_info['video_path']}")
        print(f"[Progress] Downloaded audio: {video_info['audio_path']}")
        print("[Timing] Download:", time.time() - t1)

        print("[Progress] Step 2: Ensuring audio file exists...")
        # Step 2
        audio_path = video_info['audio_path']
        if not os.path.exists(audio_path):
            print(f"[Progress] Audio file missing, extracting from video...")
            audio_path = await video_processor.extract_audio(video_info['video_path'])
            print(f"[Progress] Extracted audio path: {audio_path}")
        if not os.path.exists(audio_path):
            raise Exception(f"Audio file does not exist after extraction: {audio_path}")
        t2 = time.time()
        print("[Timing] Audio extraction:", time.time() - t2)

        print("[Progress] Step 3: Transcribing audio...")
        # Step 3
        t3 = time.time()
        transcript = await video_processor.extract_transcript(audio_path, video_info['video_path'])
        print(f"[Progress] Transcript generated. Length: {len(transcript)} characters")
        print("[Timing] Transcription:", time.time() - t3)

        print("[Progress] Step 4: Generating summary...")
        # Limit transcript length for faster summarization
        short_transcript = transcript[:4000]
        t4 = time.time()
        summary_result = await text_summarizer.generate_summary(short_transcript)
        print(f"[Progress] Summary generated. Length: {len(summary_result['markdown_summary'])} characters")
        print("[Timing] Summarization:", time.time() - t4)

        print("[Progress] Step 5: Extracting key frames...")
        # Step 5
        t5 = time.time()
        frames = await video_processor.extract_key_frames(
            video_info['video_path'],
            summary_result.get('image_refs', [])
        )
        print(f"[Progress] Key frames extracted: {len(frames)}")
        print("[Timing] Key frames:", time.time() - t5)

        print("[Progress] Step 6: Mapping summary to visuals...")
        # Step 6
        t6 = time.time()
        mapped_summary = await video_processor.map_summary_to_visuals(
            summary_result.get('markdown_summary', []), frames
        )
        print(f"[Progress] Summary mapped to visuals.")
        print("[Timing] Mapping:", time.time() - t6)

        print("[Progress] Step 7: Saving summary...")
        summaries[summary_id] = {
            "id": summary_id,
            "title": title or video_info.get('title', 'Untitled'),
            "original_url": url,
            "summary_points": mapped_summary,
            "total_duration": video_info.get('duration', 0),
            "created_at": video_info.get('created_at', ''),
            "status": "completed"
        }
        print(f"[Progress] Summary saved.")
        print("[Timing] Total:", time.time() - start)

    except Exception as e:
        print(f"[Progress] Error: {str(e)}")
        summaries[summary_id] = {
            "id": summary_id,
            "title": title or "Error",
            "original_url": url,
            "summary_points": [],
            "total_duration": 0,
            "created_at": "",
            "status": "error",
            "error": str(e)
        }

@app.get("/summaries")
async def get_summaries():
    """Get all processed summaries"""
    return list(summaries.values())

@app.get("/summaries/{summary_id}")
async def get_summary(summary_id: str):
    """Get specific summary by ID"""
    if summary_id not in summaries:
        raise HTTPException(status_code=404, detail="Summary not found")
    return summaries[summary_id]

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "NoteVidX API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)