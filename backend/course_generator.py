import uuid
from datetime import datetime
from typing import List, Dict, Any
import logging

class CourseContentGenerator:
    """
    Creates a comprehensive course by getting outline from Gemini API
    and fetching videos for each subtopic from YouTube.
    """

    def __init__(self, gemini_service, youtube_service):
        self.gemini = gemini_service
        self.youtube = youtube_service

    async def generate_course(self, topic: str, level: str = "beginner") -> Dict[str, Any]:
        """
        Generate a complete course:
        1. Get course outline from Gemini API (modules + subtopics)
        2. For each subtopic, fetch videos from YouTube
        3. Create lessons from videos
        """
        logging.info(f"Getting syllabus from Gemini for topic: {topic}, level: {level}")
        
        # Get strict ordered syllabus (array of modules with numbered titles and lessons)
        syllabus_modules = self.gemini.generate_numbered_syllabus(topic, level)
        if not syllabus_modules:
            logging.warning("Numbered syllabus was empty; falling back to broader outline")
            outline = self.gemini.generate_course_outline(topic, level)
            modules_outline = outline.get('modules', [])
            # Convert outline to syllabus-like structure
            syllabus_modules = []
            for m in modules_outline:
                order = m.get('order') or (len(syllabus_modules) + 1)
                module_name = m.get('moduleName') or f"Module {order}"
                lessons = [f"Lesson {order}.{i+1}: {st}" for i, st in enumerate(m.get('subtopics', []))]
                syllabus_modules.append({
                    "module_title": f"Module {order}: {module_name}",
                    "lessons": lessons
                })

        # Derive title/description without another LLM call to keep latency predictable
        course_title = f"{topic} Course ({level.capitalize()})"
        course_description = f"A structured {level} course on {topic} with ordered modules and lessons, each linked to top YouTube resources."

        logging.info(f"Gemini syllabus has {len(syllabus_modules)} modules")
        
        # Generate lessons preserving exact module/lesson order
        all_lessons: List[Dict[str, Any]] = []
        lesson_number = 1
        
        for module in syllabus_modules:
            raw_module_title = module.get('module_title', '')
            clean_module_name = self._clean_module_title(raw_module_title)
            lessons = module.get('lessons', [])
            logging.info(f"Processing module: {clean_module_name} with {len(lessons)} lessons")

            for lesson_title in lessons:
                clean_subtopic = self._clean_lesson_title(lesson_title)
                logging.info(f"Fetching videos for lesson: {clean_subtopic}")
                
                # Try with just the subtopic first (most specific)
                videos = await self.youtube.get_videos_for_subtopic(topic, clean_subtopic, max_results=2)

                # If no videos, try with module context
                if not videos:
                    logging.warning(f"No videos found for lesson: {clean_subtopic}, trying with module context...")
                    videos = await self.youtube.get_videos_for_subtopic(topic, f"{clean_module_name} {clean_subtopic}", max_results=2)

                # If still no videos, try just the module
                if not videos:
                    logging.warning(f"Still no videos, trying module-level query: {clean_module_name}...")
                    videos = await self.youtube.get_videos_for_subtopic(topic, clean_module_name, max_results=1)

                # Final fallback: try main topic
                if not videos:
                    logging.warning(f"Still no videos, trying main topic: {topic}...")
                    videos = await self.youtube.get_videos_for_subtopic(topic, topic, max_results=1)

                # ALWAYS create the lesson, even if videos is empty
                # This ensures every lesson from Gemini syllabus appears in the course
                lesson = self._make_lesson_from_videos(
                    lesson_number,
                    topic,
                    videos,  # May be empty list
                    module_name=clean_module_name,
                    subtopic_name=clean_subtopic,
                    lesson_title=lesson_title,
                    level=level
                )
                all_lessons.append(lesson)
                lesson_number += 1
        
        logging.info(f"Generated {len(all_lessons)} total lessons across {len(syllabus_modules)} modules")
        
        return {
            "title": course_title,
            "description": course_description,
            "level": level,
            "totalModules": len(syllabus_modules),
            "totalLessons": len(all_lessons),
            "modules": syllabus_modules,
            "lessons": all_lessons,
            "quizzes": []
        }

    def _make_lesson(self, num: int, topic: str, video: Dict[str, Any], 
                     module_name: str = None, subtopic_name: str = None) -> Dict[str, Any]:
        vid_id = video["video_id"]
        title = video["title"]
        url = video["url"]
        thumb = video["thumbnail"]
        pub = datetime.fromisoformat(video["published_at"].replace("Z","+00:00"))
        date = pub.strftime("%b %d, %Y")
        desc = (video.get("description","") or "").strip()
        summary = desc.split(".")[0] + "." if desc else "Review video for key insights."

        # Include module and subtopic info if provided
        lesson_title = f"{module_name} - {subtopic_name}: {title}" if module_name and subtopic_name else title

        bullets = [
            f"Understand the core concept: {self._core_concept(title, subtopic_name or topic)}",
            "See a practical example demonstrated",
            "Learn step-by-step implementation"
        ]
        exercise = f"Watch the video and outline 3 steps to implement {(subtopic_name or topic).lower()}."

        content_parts = [f"# Lesson {num}: {title}"]
        
        if module_name:
            content_parts.append(f"**Module**: {module_name}")
        if subtopic_name:
            content_parts.append(f"**Subtopic**: {subtopic_name}")
        
        content_parts.extend([
            f"**Source**: {video['channel_title']} ({date})",
            "",
            "## What You'll Learn",
            *[f"- {b}" for b in bullets],
            "",
            "## Key Takeaways",
            summary,
            "",
            "## Practice",
            exercise,
            "",
            f"**Watch Here**: {url}"
        ])

        content = "\n".join(content_parts)

        return {
            "id": str(uuid.uuid4()),
            "title": lesson_title,
            "content": content,
            "moduleName": module_name,
            "subtopicName": subtopic_name,
            "videos": [{"title": title, "url": url, "thumbnail": thumb}],
            "code_examples": None
        }

    def _core_concept(self, title: str, topic: str) -> str:
        if ":" in title:
            return title.split(":",1)[1].strip()
        return title if topic.lower() in title.lower() else topic

    def _make_lesson_from_videos(self, num: int, topic: str, videos: List[Dict[str, Any]],
                                 module_name: str, subtopic_name: str, lesson_title: str, level: str) -> Dict[str, Any]:
        # Use the provided lesson title (already numbered) and include multiple videos
        bullets = [
            f"Understand the core concept: {self._core_concept(subtopic_name, subtopic_name)}",
            "See practical demonstrations from expert creators" if videos else "Research and explore this topic independently",
            "Apply the steps in your own project"
        ]

        # If no videos, create placeholder lesson
        if not videos:
            return {
                "id": str(uuid.uuid4()),
                "title": lesson_title,
                "content": f"No videos found for {subtopic_name}. Please refer to reading material.",
                "videos": [],
                "code_examples": None,
                "moduleName": module_name,
                "subtopicName": subtopic_name
            }
        # Otherwise, attach videos and extract content from top 3
        top_videos = videos[:3]
        extracted_content = self._extract_video_content(top_videos)
        return {
            "id": str(uuid.uuid4()),
            "title": lesson_title,
            "content": extracted_content,
            "videos": top_videos,
            "code_examples": None,
            "moduleName": module_name,
            "subtopicName": subtopic_name
        }
    def _extract_video_content(self, videos):
        # Extract and summarize content from top videos
        # This is a placeholder. Replace with actual extraction logic (e.g., transcript, summary)
        contents = []
        for v in videos:
            summary = v.get("description", "No summary available.")
            contents.append(f"Video: {v.get('title', '')}\nSummary: {summary}")
        return "\n\n".join(contents)

        content_parts = [f"# {lesson_title}"]
        if module_name:
            content_parts.append(f"**Module**: {module_name}")
        if subtopic_name:
            content_parts.append(f"**Lesson Focus**: {subtopic_name}")
        
        if not videos:
            content_parts.append(f"*Note: Video resources are being curated for this lesson. Please explore the topic through documentation and tutorials.*")
        
        content_parts.extend([
            "",
            "## What You'll Learn",
            *[f"- {b}" for b in bullets],
            "",
            "## Practice",
            exercise
        ])

        content = "\n".join(content_parts)

        video_items = [{
            "title": v.get("title", "Video"),
            "url": v.get("url"),
            "thumbnail": v.get("thumbnail")
        } for v in videos if v]

        return {
            "id": str(uuid.uuid4()),
            "title": f"{module_name} - {lesson_title}",
            "content": content,
            "moduleName": module_name,
            "subtopicName": subtopic_name,
            "videos": video_items,
            "code_examples": None
        }

    def _clean_module_title(self, module_title: str) -> str:
        # Remove leading numbering like "Module N:" if present
        if ":" in module_title:
            return module_title.split(":", 1)[1].strip()
        return module_title.strip()

    def _clean_lesson_title(self, lesson_title: str) -> str:
        # Remove leading numbering like "Lesson N.M:" if present
        if ":" in lesson_title:
            return lesson_title.split(":", 1)[1].strip()
        return lesson_title.strip()
