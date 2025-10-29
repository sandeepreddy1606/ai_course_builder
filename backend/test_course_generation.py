"""
Test script to verify that ALL lessons from Gemini syllabus appear in generated course
"""
import asyncio
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from gemini_service import GeminiService
from youtube_service import YouTubeService
from course_generator import CourseContentGenerator

async def test_course_generation():
    # Load environment
    load_dotenv(Path(__file__).parent / ".env")
    
    # Initialize services
    print("Initializing services...")
    gemini = GeminiService()
    youtube = YouTubeService()
    generator = CourseContentGenerator(gemini, youtube)
    
    # Test with a simple topic
    test_topic = "React Hooks"
    test_level = "beginner"
    
    print(f"\n{'='*60}")
    print(f"Testing Course Generation: {test_topic} ({test_level})")
    print(f"{'='*60}\n")
    
    # Step 1: Get syllabus from Gemini
    print("Step 1: Fetching syllabus from Gemini...")
    syllabus = gemini.generate_numbered_syllabus(test_topic, test_level)
    
    total_syllabus_lessons = sum(len(module.get('lessons', [])) for module in syllabus)
    print(f"\n✓ Gemini returned {len(syllabus)} modules with {total_syllabus_lessons} total lessons")
    
    for i, module in enumerate(syllabus, 1):
        module_title = module.get('module_title', 'Unknown')
        lessons = module.get('lessons', [])
        print(f"\n  Module {i}: {module_title}")
        for j, lesson in enumerate(lessons, 1):
            print(f"    {j}. {lesson}")
    
    # Step 2: Generate full course
    print(f"\n{'='*60}")
    print("Step 2: Generating complete course with videos...")
    print(f"{'='*60}\n")
    
    course = await generator.generate_course(test_topic, test_level)
    
    # Step 3: Verify results
    print(f"\n{'='*60}")
    print("Step 3: Verification Results")
    print(f"{'='*60}\n")
    
    print(f"Course Title: {course['title']}")
    print(f"Description: {course['description']}")
    print(f"Level: {course['level']}")
    print(f"Total Modules: {course['totalModules']}")
    print(f"Total Lessons Generated: {course['totalLessons']}")
    print(f"Expected Lessons (from syllabus): {total_syllabus_lessons}")
    
    # Check if counts match
    if course['totalLessons'] == total_syllabus_lessons:
        print(f"\n✅ SUCCESS: All {total_syllabus_lessons} lessons from Gemini syllabus are present!")
    else:
        print(f"\n❌ MISMATCH: Generated {course['totalLessons']} lessons but expected {total_syllabus_lessons}")
        print("   This should not happen with the new implementation!")
    
    # Show lessons with video status
    print(f"\n{'='*60}")
    print("Lesson Details:")
    print(f"{'='*60}\n")
    
    lessons_with_videos = 0
    lessons_without_videos = 0
    
    for lesson in course['lessons']:
        video_count = len(lesson.get('videos', []))
        status = f"✓ {video_count} videos" if video_count > 0 else "⚠ No videos (placeholder)"
        
        if video_count > 0:
            lessons_with_videos += 1
        else:
            lessons_without_videos += 1
        
        print(f"{lesson['title']}")
        print(f"  Status: {status}")
        print(f"  Module: {lesson.get('moduleName', 'N/A')}")
        print(f"  Subtopic: {lesson.get('subtopicName', 'N/A')}")
        print()
    
    # Summary
    print(f"\n{'='*60}")
    print("Summary:")
    print(f"{'='*60}")
    print(f"Total Lessons: {course['totalLessons']}")
    print(f"Lessons with Videos: {lessons_with_videos}")
    print(f"Lessons without Videos (placeholders): {lessons_without_videos}")
    
    coverage = (lessons_with_videos / course['totalLessons'] * 100) if course['totalLessons'] > 0 else 0
    print(f"Video Coverage: {coverage:.1f}%")
    
    if course['totalLessons'] == total_syllabus_lessons:
        print("\n✅ TEST PASSED: Every lesson from Gemini syllabus is in the generated course!")
    else:
        print("\n❌ TEST FAILED: Lesson count mismatch!")
    
    return course

if __name__ == "__main__":
    asyncio.run(test_course_generation())
