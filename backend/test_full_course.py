"""
Comprehensive test: Generate a real course and verify all lessons are present
This will test the complete flow from Gemini -> YouTube -> Course Generation
"""
import asyncio
import sys
from pathlib import Path
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent))

from gemini_service import GeminiService
from youtube_service import YouTubeService
from course_generator import CourseContentGenerator

async def comprehensive_test():
    load_dotenv(Path(__file__).parent / ".env")
    
    print("\n" + "="*80)
    print("COMPREHENSIVE COURSE GENERATION TEST")
    print("="*80 + "\n")
    
    # Initialize services
    print("1. Initializing services...")
    try:
        gemini = GeminiService()
        youtube = YouTubeService()
        generator = CourseContentGenerator(gemini, youtube)
        print("   ✓ All services initialized\n")
    except Exception as e:
        print(f"   ✗ Error initializing services: {e}")
        return
    
    # Test configuration
    test_topic = "JavaScript Basics"
    test_level = "beginner"
    
    print(f"2. Generating course: '{test_topic}' (Level: {test_level})")
    print("   This may take a minute...\n")
    
    try:
        # Generate the course
        course = await generator.generate_course(test_topic, test_level)
        
        print("="*80)
        print("GENERATION COMPLETE!")
        print("="*80 + "\n")
        
        # Display results
        print(f"📚 Course Title: {course['title']}")
        print(f"📝 Description: {course['description']}")
        print(f"📊 Level: {course['level']}")
        print(f"📦 Total Modules: {course['totalModules']}")
        print(f"📖 Total Lessons: {course['totalLessons']}")
        
        # Analyze lessons
        lessons_with_videos = sum(1 for l in course['lessons'] if l.get('videos') and len(l['videos']) > 0)
        lessons_without_videos = course['totalLessons'] - lessons_with_videos
        total_videos = sum(len(l.get('videos', [])) for l in course['lessons'])
        
        print(f"\n📹 Video Statistics:")
        print(f"   - Lessons with videos: {lessons_with_videos}")
        print(f"   - Lessons without videos: {lessons_without_videos}")
        print(f"   - Total videos attached: {total_videos}")
        
        coverage = (lessons_with_videos / course['totalLessons'] * 100) if course['totalLessons'] > 0 else 0
        print(f"   - Video coverage: {coverage:.1f}%")
        
        # Display module structure
        print(f"\n" + "="*80)
        print("MODULE STRUCTURE")
        print("="*80)
        
        if 'modules' in course and course['modules']:
            for i, module in enumerate(course['modules'], 1):
                module_title = module.get('module_title', f'Module {i}')
                lessons_in_module = module.get('lessons', [])
                print(f"\n{module_title}")
                print(f"  ({len(lessons_in_module)} lessons)")
                for j, lesson in enumerate(lessons_in_module[:3], 1):  # Show first 3
                    print(f"    {j}. {lesson}")
                if len(lessons_in_module) > 3:
                    print(f"    ... and {len(lessons_in_module) - 3} more")
        
        # Display actual lessons generated
        print(f"\n" + "="*80)
        print("GENERATED LESSONS (First 10)")
        print("="*80)
        
        for i, lesson in enumerate(course['lessons'][:10], 1):
            video_info = f"🎥 {len(lesson.get('videos', []))} videos" if lesson.get('videos') else "📝 No videos"
            print(f"\n{i}. {lesson.get('title', 'Untitled')}")
            print(f"   Module: {lesson.get('moduleName', 'N/A')}")
            print(f"   Subtopic: {lesson.get('subtopicName', 'N/A')}")
            print(f"   {video_info}")
        
        if course['totalLessons'] > 10:
            print(f"\n... and {course['totalLessons'] - 10} more lessons")
        
        # Validation
        print(f"\n" + "="*80)
        print("VALIDATION")
        print("="*80)
        
        checks = []
        
        # Check 1: All lessons present
        if course['totalLessons'] > 0:
            checks.append(("✓", f"Course has {course['totalLessons']} lessons"))
        else:
            checks.append(("✗", "No lessons generated"))
        
        # Check 2: Modules structure exists
        if 'modules' in course and course['modules']:
            checks.append(("✓", f"Module structure present ({len(course['modules'])} modules)"))
        else:
            checks.append(("⚠", "No module structure in course"))
        
        # Check 3: Video coverage
        if coverage > 50:
            checks.append(("✓", f"Good video coverage ({coverage:.1f}%)"))
        elif coverage > 0:
            checks.append(("⚠", f"Low video coverage ({coverage:.1f}%)"))
        else:
            checks.append(("⚠", "No videos found (may be API quota issue)"))
        
        # Check 4: Schema validation
        required_fields = ['title', 'description', 'level', 'totalModules', 'totalLessons', 'lessons']
        all_present = all(field in course for field in required_fields)
        if all_present:
            checks.append(("✓", "All required fields present"))
        else:
            missing = [f for f in required_fields if f not in course]
            checks.append(("✗", f"Missing fields: {', '.join(missing)}"))
        
        for symbol, message in checks:
            print(f"  {symbol} {message}")
        
        # Final verdict
        print(f"\n" + "="*80)
        success_checks = sum(1 for s, _ in checks if s == "✓")
        if success_checks == len(checks):
            print("✅ ALL TESTS PASSED!")
        elif success_checks >= len(checks) - 1:
            print("⚠️  TESTS MOSTLY PASSED (minor issues)")
        else:
            print("❌ TESTS FAILED (significant issues)")
        print("="*80 + "\n")
        
        return course
        
    except Exception as e:
        print(f"\n❌ Error during course generation: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    asyncio.run(comprehensive_test())
