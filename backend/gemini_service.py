import os
import logging
import json
from typing import Dict, Any, List
import google.generativeai as genai
import textwrap

logger = logging.getLogger(__name__)

class GeminiService:
    """
    Uses Google Gemini API to generate comprehensive course outlines
    with topics and subtopics for any subject
    """
    
    def __init__(self):
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY is required in .env file")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-pro')
        logger.info("Gemini service initialized successfully")
    
    def generate_course_outline(self, topic: str, level: str = "beginner") -> Dict[str, Any]:
        """
        Generate a comprehensive course outline with modules and subtopics
        
        Args:
            topic: The main course topic (e.g., "Python", "Machine Learning")
            level: Difficulty level (beginner, intermediate, advanced)
        
        Returns:
            Dictionary with course structure including modules and subtopics
        """
        
        prompt = f"""Create a comprehensive course outline for learning {topic} at {level} level.

Structure the course into logical modules (chapters/sections), with each module containing specific subtopics (lessons).

Requirements:
- Generate 4-8 modules depending on the topic complexity
- Each module should have 3-6 subtopics
- Module names should be clear and descriptive
- Subtopics should be specific, actionable learning objectives
- Order modules from fundamental to advanced concepts
- Each subtopic should be suitable for a 15-25 minute video lesson

Return ONLY a valid JSON object with this EXACT structure (no markdown, no extra text):
{{
  "courseTitle": "Complete {topic} Course",
  "description": "A comprehensive course description here",
  "level": "{level}",
  "modules": [
    {{
      "order": 1,
      "moduleName": "Module name here",
      "moduleDescription": "What this module covers",
      "subtopics": [
        "Specific subtopic 1",
        "Specific subtopic 2",
        "Specific subtopic 3"
      ]
    }}
  ]
}}

Generate the course outline now:"""

        try:
            logger.info(f"Requesting course outline from Gemini for topic: {topic}, level: {level}")
            
            response = self.model.generate_content(prompt)
            response_text = response.text.strip()
            
            # Remove markdown code blocks if present
            if response_text.startswith('```json'):
                response_text = response_text[7:]
            if response_text.startswith('```'):
                response_text = response_text[3:]
            if response_text.endswith('```'):
                response_text = response_text[:-3]
            
            response_text = response_text.strip()
            
            # Parse JSON response
            outline = json.loads(response_text)
            
            # Validate structure
            if 'modules' not in outline:
                raise ValueError("Response missing 'modules' field")
            
            logger.info(f"Successfully generated outline with {len(outline['modules'])} modules")
            
            # Add metadata
            outline['totalModules'] = len(outline['modules'])
            outline['totalSubtopics'] = sum(len(m.get('subtopics', [])) for m in outline['modules'])
            
            return outline
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Gemini response as JSON: {e}")
            logger.error(f"Response text: {response_text[:500]}")
            # Return a fallback structure
            return self._get_fallback_outline(topic, level)
        
        except Exception as e:
            logger.error(f"Error generating course outline: {e}")
            return self._get_fallback_outline(topic, level)
    
    def _get_fallback_outline(self, topic: str, level: str) -> Dict[str, Any]:
        """
        Fallback course outline if Gemini API fails
        """
        logger.warning(f"Using fallback outline for {topic}")
        
        return {
            "courseTitle": f"Complete {topic} Course",
            "description": f"A comprehensive {level} course on {topic}",
            "level": level,
            "modules": [
                {
                    "order": 1,
                    "moduleName": f"Introduction to {topic}",
                    "moduleDescription": f"Get started with {topic} fundamentals",
                    "subtopics": [
                        f"What is {topic} and why learn it",
                        f"Setting up your {topic} environment",
                        f"Basic {topic} concepts and terminology",
                        f"Your first {topic} project"
                    ]
                },
                {
                    "order": 2,
                    "moduleName": f"Core Concepts of {topic}",
                    "moduleDescription": f"Master the essential {topic} skills",
                    "subtopics": [
                        f"Understanding {topic} syntax and structure",
                        f"Working with data in {topic}",
                        f"Control flow and logic",
                        f"Functions and code organization"
                    ]
                },
                {
                    "order": 3,
                    "moduleName": f"Practical {topic} Applications",
                    "moduleDescription": f"Apply {topic} to real-world projects",
                    "subtopics": [
                        f"Building a complete {topic} project",
                        f"Best practices and patterns",
                        f"Common pitfalls and how to avoid them",
                        f"Next steps in your {topic} journey"
                    ]
                }
            ],
            "totalModules": 3,
            "totalSubtopics": 12
        }

    def generate_numbered_syllabus(self, topic: str, level: str = "beginner") -> List[Dict[str, Any]]:
        """
        Generate a strict JSON-array syllabus with numbered modules and lessons.

        Expected format (root array, no wrapper/object/text):
        [
          {
            "module_title": "Module 1: ...",
            "lessons": [
              "Lesson 1.1: ...",
              "Lesson 1.2: ..."
            ]
          }
        ]
        """
        # Build the exact prompt, line-by-line, then substitute only the placeholders
        level_norm = (level or "").strip().capitalize()
        base_prompt = textwrap.dedent("""
Act as an Expert AI Curriculum Architect and Senior Instructional Designer with extensive experience in developing structured, engaging, and pedagogically sound online courses. Your core mission is to construct a complete, highly detailed, logically organized, and strictly level-appropriate syllabus based on the specifications provided below.

The curriculum MUST be designed to facilitate a clear and intuitive learning progression, beginning with foundational prerequisites, systematically introducing core concepts, then moving to practical applications, advanced topics (as relevant to the specified level), and finally, best practices. Conceptual flow, practical engagement, and learner clarity are paramount.

CRITICAL SYLLABUS REQUIREMENTS:

Comprehensive and Scalable Coverage: The syllabus MUST include all fundamental theories, essential concepts, critical skills, common tools, relevant methodologies, and industry best practices pertinent to the Course Subject AND the specified Learning Level. Omissions of standard topics for the given level are unacceptable. The total number of modules and lessons must scale directly with the scope, breadth, and complexity of the topic and level. A comprehensive 'Beginner Java' course, for example, will require significantly more modules and lessons than a focused 'Beginner HTML' course.

Strict Logical Sequencing: Modules and their respective lessons MUST follow a natural, pedagogical learning path. Each topic MUST explicitly build upon prior knowledge. There shall be absolutely no missing prerequisites, abrupt jumps in complexity, or out-of-order concepts.

Practical Application Focus: Lessons MUST include explicit suggestions for application-oriented learning. This includes, but is not limited to, coding exercises, practical challenges, small project-based learning objectives, relevant case studies, or real-world implementation examples.

Specific and Action-Oriented Lesson Titles: Lesson titles MUST be concise, highly descriptive, and clearly indicate the exact learning objective or content covered. Vague, generic, or overly broad titles are NOT permitted. For example, instead of 'Variables', use 'Declaring and Initializing Variables in Java'.

INPUT PARAMETERS FOR COURSE GENERATION:

Course Subject: "[COURSE_SUBJECT]"

Example: "Data Structures and Algorithms in Python"

Learning Level: "[LEARNING_LEVEL]"

Allowed values (use one exactly): "Beginner", "Intermediate", "Advanced", "Expert"

Interpretation and Content Directives:

Beginner: ASSUME NO PRIOR KNOWLEDGE of the subject. Focus on core definitions, fundamental syntax/concepts, basic setup, simple applications, and common pitfalls. Break down complex ideas into the smallest, most digestible chunks.

Intermediate: ASSUME BASIC UNDERSTANDING. Build directly upon beginner concepts. Introduce deeper theories, more complex techniques, common design patterns, error handling, performance considerations (conceptual), and more involved problem-solving strategies.

Advanced: ASSUME SOLID INTERMEDIATE KNOWLEDGE. Focus on specialized topics, performance optimization techniques, architectural considerations, advanced libraries/frameworks, asynchronous programming, security principles, and complex system design patterns.

Expert: ASSUME ADVANCED KNOWLEDGE and potentially professional experience. Delve into research-level concepts, cutting-edge techniques, internal mechanisms of frameworks/JVM, distributed systems design, performance at extreme scale, and contributions to the field.

Target Audience: "[TARGET_AUDIENCE]"

Example: "University students preparing for technical interviews"

Guidance: Content relevance, examples, and depth MUST be tailored precisely to this audience (e.g., more business cases for managers, more code examples for developers, more theoretical depth for researchers).

STRICT SYLLABUS STRUCTURE DEFINITION:

Primary Structure: "Modules"

Each module MUST represent a distinct, major thematic section or a complete phase of learning within the course.

Module titles MUST be highly descriptive, clear, and unambiguously indicate the scope of the content within that module.

Modules MUST be ordered strictly from foundational to advanced, forming a continuous learning path.

Dynamic Scope: The total number of modules is NOT fixed. It MUST be dynamically determined by the subject's complexity. Do not arbitrarily limit the number of modules if the topic's breadth (like 'Java') demands more, and do not add unnecessary modules if the topic (like 'Basic HTML') is simple.

Module Numbering: Each module_title string MUST be explicitly numbered starting from "Module 1: ".

Secondary Structure: "Lessons"

Each module MUST contain a JSON array of "lessons."

Each lesson MUST be a granular, singularly focused subtopic, representing a specific learning objective.

Lesson titles MUST be explicit enough that a learner can instantly understand what will be taught.

Lessons within each module MUST also follow a strict, logical, progressive order.

Lesson Numbering: Each lesson string MUST be explicitly numbered in the format "Lesson X.Y: " where X is the module number and Y is the lesson number within that module.

Lesson Granularity based on Level:

Beginner: Lessons MUST be exceptionally granular, breaking down complex topics into the smallest, most easily digestible units.

Intermediate/Advanced: Lessons can cover more conceptual ground but MUST remain focused and logically ordered within the module.

Expert: Lessons can be deep and research-oriented or focused on highly specialized implementations and internals.

ULTIMATE OUTPUT FORMAT SPECIFICATION (ABSOLUTELY CRITICAL - NO EXCEPTIONS):

You MUST provide the output ONLY in a perfectly valid JSON array format.

The root element of the output MUST be a JSON array [].

Each item within this root array MUST represent a single course module and MUST be a JSON object.

Each module object MUST contain EXACTLY two keys:

"module_title": A string (e.g., "Module 1: Introduction to Web Development"). This string MUST be a clear, descriptive title for the module, INCLUDING its sequential number.

"lessons": A JSON array of strings. Each string in this array MUST be the precise and focused title of a lesson within that module, INCLUDING its sequential number (e.g., "Lesson 1.1: What is HTML?").

STRICT RULES FOR OUTPUTTING JSON:

NO extra text: You are FORBIDDEN from including any conversational text, explanatory notes, introductions, conclusions, or any other prose before or after the JSON array.

NO markdown fences: You are FORBIDDEN from enclosing the JSON output in markdown code block fences (e.g., ```json or ```).

Direct Start and End: The output MUST start directly with the opening square bracket [ and end directly with the closing square bracket ].

Consistent Numbering: Module titles MUST start with "Module 1: ", "Module 2: ", etc. Lesson titles MUST follow the "Lesson X.Y: " format. This numbering MUST be present and consistent.

Valid JSON: The entire output MUST be syntactically correct and parseable JSON.
        """)
        prompt = base_prompt.replace("[COURSE_SUBJECT]", topic).replace("[LEARNING_LEVEL]", level_norm)

        try:
            logger.info(f"Requesting numbered syllabus from Gemini for topic: {topic}, level: {level}")
            response = self.model.generate_content(prompt)
            response_text = (response.text or "").strip()

            # Strip common code fences if present
            if response_text.startswith('```json'):
                response_text = response_text[7:]
            if response_text.startswith('```'):
                response_text = response_text[3:]
            if response_text.endswith('```'):
                response_text = response_text[:-3]
            response_text = response_text.strip()

            data = json.loads(response_text)
            if not isinstance(data, list):
                raise ValueError("Gemini syllabus response is not a JSON array")

            # Light validation of shape
            cleaned: List[Dict[str, Any]] = []
            for i, item in enumerate(data, start=1):
                mt = item.get("module_title") if isinstance(item, dict) else None
                lessons = item.get("lessons") if isinstance(item, dict) else None
                if not mt or not isinstance(lessons, list):
                    raise ValueError("Invalid syllabus item structure")
                cleaned.append({
                    "module_title": str(mt).strip(),
                    "lessons": [str(x).strip() for x in lessons if isinstance(x, str)]
                })

            if not cleaned:
                raise ValueError("Empty syllabus returned by Gemini")

            logger.info(f"Gemini returned syllabus with {len(cleaned)} modules")
            return cleaned
        except Exception as e:
            logger.error(f"Failed to generate numbered syllabus: {e}")
            # Fallback: derive numbered syllabus from the broader outline
            try:
                outline = self.generate_course_outline(topic, level)
                modules = outline.get("modules", [])
                fallback: List[Dict[str, Any]] = []
                for m in modules:
                    order = m.get("order") or (len(fallback) + 1)
                    module_name = m.get("moduleName") or m.get("module_title") or f"Module {order}"
                    subtopics = m.get("subtopics", [])
                    lessons = [f"Lesson {order}.{idx+1}: {st}" for idx, st in enumerate(subtopics)]
                    fallback.append({
                        "module_title": f"Module {order}: {module_name}",
                        "lessons": lessons
                    })
                if fallback:
                    logger.warning("Using fallback syllabus derived from outline")
                    return fallback
                return []
            except Exception as e2:
                logger.error(f"Failed to derive fallback syllabus: {e2}")
                return []
