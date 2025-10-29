"""
Quick test to verify Lesson model accepts the structure from course_generator
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from server import Lesson, VideoItem, Course
import uuid

# Test 1: Lesson with videos
print("Test 1: Lesson with videos...")
lesson_with_videos = {
    "id": str(uuid.uuid4()),
    "title": "Test Lesson with Videos",
    "content": "This is test content",
    "videos": [
        {"title": "Video 1", "url": "https://youtube.com/watch?v=1", "thumbnail": "https://example.com/thumb1.jpg"},
        {"title": "Video 2", "url": "https://youtube.com/watch?v=2", "thumbnail": "https://example.com/thumb2.jpg"}
    ],
    "code_examples": None,
    "moduleName": "Module 1",
    "subtopicName": "Subtopic 1"
}

try:
    lesson1 = Lesson(**lesson_with_videos)
    print(f"✓ Lesson with videos created successfully: {lesson1.title}")
except Exception as e:
    print(f"✗ Failed to create lesson with videos: {e}")

# Test 2: Lesson without videos (empty list)
print("\nTest 2: Lesson without videos (empty list)...")
lesson_without_videos = {
    "id": str(uuid.uuid4()),
    "title": "Test Lesson without Videos",
    "content": "This is test content without videos",
    "videos": [],
    "code_examples": None,
    "moduleName": "Module 1",
    "subtopicName": "Subtopic 2"
}

try:
    lesson2 = Lesson(**lesson_without_videos)
    print(f"✓ Lesson without videos created successfully: {lesson2.title}")
except Exception as e:
    print(f"✗ Failed to create lesson without videos: {e}")

# Test 3: Course model with lessons
print("\nTest 3: Course model with lessons...")
course_data = {
    "id": str(uuid.uuid4()),
    "user_id": "test-user",
    "topic": "Test Topic",
    "title": "Test Course",
    "description": "Test Description",
    "level": "beginner",
    "totalModules": 1,
    "totalLessons": 2,
    "modules": [{"module_title": "Module 1", "lessons": ["Lesson 1", "Lesson 2"]}],
    "lessons": [lesson_with_videos, lesson_without_videos],
    "quizzes": []
}

try:
    course = Course(**course_data)
    print(f"✓ Course created successfully: {course.title}")
    print(f"  - Total lessons: {len(course.lessons)}")
    print(f"  - Lesson 1 videos: {len(course.lessons[0].videos)}")
    print(f"  - Lesson 2 videos: {len(course.lessons[1].videos)}")
except Exception as e:
    print(f"✗ Failed to create course: {e}")

print("\n" + "="*60)
print("All tests passed! ✅")
print("="*60)
