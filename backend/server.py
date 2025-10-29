# server.py (update snippet — place into your existing server.py or replace the file)
# NOTE: If your current server.py already contains the majority of this code, you only need
# to add the /topics endpoint and ensure imports of GeminiService / CourseContentGenerator are correct.

from fastapi import FastAPI, APIRouter, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from pathlib import Path
import os, logging, uuid
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone

from youtube_service import YouTubeService
from course_generator import CourseContentGenerator
from gemini_service import GeminiService

ROOT = Path(__file__).parent
load_dotenv(ROOT / ".env")

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000").split(","),
    allow_methods=["*"], allow_headers=["*"], allow_credentials=True
)

security = HTTPBearer(auto_error=False)

# Initialize services (same pattern as your uploaded server.py)
try:
    gemini = GeminiService()
    yt = YouTubeService()
    gen = CourseContentGenerator(gemini, yt)
except Exception as e:
    logging.error("Service initialization failed: %s", e, exc_info=True)
    gemini = None
    yt = None
    gen = None

router = APIRouter(prefix="/api")

class CourseGenerate(BaseModel):
    topic: str
    level: str = "beginner"

class AuthRequest(BaseModel):
    username: str
    password: str

class RegisterRequest(BaseModel):
    username: str
    email: str
    password: str

class VideoItem(BaseModel):
    title: Optional[str] = None
    url: Optional[str] = None
    thumbnail: Optional[str] = None

class Lesson(BaseModel):
    id: str
    title: str
    content: str
    videos: List[VideoItem] = []
    moduleName: Optional[str] = None
    subtopicName: Optional[str] = None

class Module(BaseModel):
    module_title: str
    lessons: List[str] = []

class Course(BaseModel):
    id: str
    title: str
    description: str
    level: str
    topic: str
    totalModules: int = 0
    totalLessons: int = 0
    modules: List[Module] = []
    lessons: List[Lesson] = []
    quizzes: List[Any] = []
    user_id: Optional[str] = None

# Reuse your existing auth helpers and DB integration. Below are the two endpoints to keep compatibility:
@router.post("/courses/generate")
async def generate_course(req: CourseGenerate, creds: HTTPAuthorizationCredentials = Depends(security)):
    # Optional authentication - allow anonymous course generation
    uid = None
    if creds and creds.credentials:
        # If you have a database and want to verify tokens, implement get_user here
        # For now, we'll allow anonymous access
        uid = "anonymous"
    
    if not gen:
        raise HTTPException(500, "Server not configured: GEMINI_API_KEY or YOUTUBE_API_KEY missing")
    
    try:
        course = await gen.generate_course(req.topic, req.level)
        course["user_id"] = uid
        course["topic"] = req.topic
        return course
    except Exception as e:
        logging.error(f"Error generating course: {e}", exc_info=True)
        raise HTTPException(500, f"Failed to generate course: {str(e)}")

# -----------------------
# Simple in-memory storage
# -----------------------
COURSE_STORE: Dict[str, Dict[str, Any]] = {}
USER_INDEX: Dict[str, List[str]] = {}

def _get_user_id(creds: Optional[HTTPAuthorizationCredentials]) -> str:
    # Very lenient auth: use token as user id if present, else 'anonymous'
    if creds and creds.credentials:
        return creds.credentials
    return "anonymous"

# -----------------------
# Auth endpoints (minimal)
# -----------------------
@router.post("/auth/login")
async def auth_login(payload: AuthRequest):
    # Accept any username/password and return a dummy token
    token = f"token-{payload.username}"
    user = {"id": payload.username, "username": payload.username}
    return {"user": user, "token": token}

@router.post("/auth/register")
async def auth_register(payload: RegisterRequest):
    token = f"token-{payload.username}"
    user = {"id": payload.username, "username": payload.username, "email": payload.email}
    return {"user": user, "token": token}

# -----------------------
# Course persistence APIs
# -----------------------
@router.get("/courses")
async def list_courses(creds: HTTPAuthorizationCredentials = Depends(security)):
    uid = _get_user_id(creds)
    ids = USER_INDEX.get(uid, [])
    return [COURSE_STORE[cid] for cid in ids if cid in COURSE_STORE]

@router.post("/courses/save")
async def save_course(course: Dict[str, Any], creds: HTTPAuthorizationCredentials = Depends(security)):
    uid = _get_user_id(creds)
    # Accept any course-shaped payload; normalize minimally
    data = dict(course or {})
    cid = data.get("id") or str(uuid.uuid4())
    data["id"] = cid
    data["user_id"] = uid
    # Ensure expected keys exist
    data.setdefault("title", data.get("topic", "Untitled Course"))
    data.setdefault("description", "")
    data.setdefault("level", "beginner")
    data.setdefault("modules", [])
    data.setdefault("lessons", [])
    data.setdefault("quizzes", [])
    COURSE_STORE[cid] = data
    USER_INDEX.setdefault(uid, [])
    if cid not in USER_INDEX[uid]:
        USER_INDEX[uid].append(cid)
    return {"id": cid, "status": "saved"}

@router.get("/courses/{course_id}")
async def get_course(course_id: str, creds: HTTPAuthorizationCredentials = Depends(security)):
    uid = _get_user_id(creds)
    course = COURSE_STORE.get(course_id)
    if not course or course.get("user_id") != uid:
        raise HTTPException(404, "Course not found")
    return course

@router.delete("/courses/{course_id}")
async def delete_course(course_id: str, creds: HTTPAuthorizationCredentials = Depends(security)):
    uid = _get_user_id(creds)
    course = COURSE_STORE.get(course_id)
    if not course or course.get("user_id") != uid:
        raise HTTPException(404, "Course not found")
    COURSE_STORE.pop(course_id, None)
    if uid in USER_INDEX:
        USER_INDEX[uid] = [cid for cid in USER_INDEX[uid] if cid != course_id]
    return {"status": "deleted", "id": course_id}

# -----------------------
# Quiz submission (simple)
# -----------------------
class QuizSubmit(BaseModel):
    course_id: str
    user_id: Optional[str] = None
    answers: List[str]

@router.post("/quiz/submit")
async def submit_quiz(payload: QuizSubmit, creds: HTTPAuthorizationCredentials = Depends(security)):
    uid = _get_user_id(creds)
    course = COURSE_STORE.get(payload.course_id)
    if not course or course.get("user_id") != uid:
        raise HTTPException(404, "Course not found")
    quizzes = course.get("quizzes") or []
    total = len(quizzes)
    score = 0
    for i, q in enumerate(quizzes):
        correct = q.get("correct_answer")
        ans = payload.answers[i] if i < len(payload.answers) else None
        if ans and correct and ans == correct:
            score += 1
    percentage = int((score / total) * 100) if total else 0
    return {"result": {"score": score, "total_questions": total}, "percentage": percentage}

@router.get("/topics")
async def list_topics(q: Optional[str] = None, level: str = "beginner"):
    """
    Optional helper endpoint your frontend can call to preview Gemini topic list.
    Query param q is the main topic (e.g., 'Python'). Returns a JSON array of strings.
    """
    if not gemini:
        raise HTTPException(500, "Gemini service not initialized")
    if not q:
        raise HTTPException(400, "Missing query parameter 'q' (main topic)")
    topics = gemini.generate_topic_list(q, level)
    return {"topic": q, "level": level, "topics": topics}

app.include_router(router)
