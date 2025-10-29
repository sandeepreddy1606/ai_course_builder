"""
Utility to parse and display course syllabus in a readable format
"""
import json
import sys

# Sample syllabus in the expected format
sample_syllabus = [
  {
    "module_title": "Module 1: Java Environment Setup & First Program",
    "lessons": [
      "Lesson 1.1: What is Java? Understanding the JVM, JRE, and JDK",
      "Lesson 1.2: Installing the Java Development Kit (JDK)",
      "Lesson 1.3: Choosing and Setting Up an Integrated Development Environment (IDE) like IntelliJ IDEA Community or Eclipse",
      "Lesson 1.4: Writing Your Very First Java Program: 'Hello, World!'",
      "Lesson 1.5: Compiling and Running Java Programs (Command Line & IDE)",
      "Lesson 1.6: Deconstructing the Basic Java Program Structure: Class, main Method, and Statements"
    ]
  },
  {
    "module_title": "Module 2: Variables, Data Types, and Operators",
    "lessons": [
      "Lesson 2.1: Understanding Variables: Declaration, Initialization, and Scope",
      "Lesson 2.2: Exploring Primitive Data Types (byte, short, int, long, float, double, boolean, char) in Detail",
      "Lesson 2.3: The `String` Class: Working with Text Data and Common Methods",
      "Lesson 2.4: Arithmetic Operators (+, -, *, /, %, ++, --) and Order of Operations",
      "Lesson 2.5: Relational Operators (==, !=, >, <, >=, <=) for Comparisons",
      "Lesson 2.6: Logical Operators (&&, ||, !) for Complex Conditions",
      "Lesson 2.7: Assignment Operators (=, +=, -=, etc.) and Type Casting (Implicit & Explicit)"
    ]
  },
  {
    "module_title": "Module 3: Control Flow: Decision Making",
    "lessons": [
      "Lesson 3.1: The `if` Statement: Executing Code Conditionally",
      "Lesson 3.2: The `if-else` Statement: Providing Alternatives",
      "Lesson 3.3: `else if` Ladder: Handling Multiple Conditions Efficiently",
      "Lesson 3.4: Nested `if` Statements: Decisions Within Decisions",
      "Lesson 3.5: The `switch` Statement: A Cleaner Way for Multiple Choice",
      "Lesson 3.6: Practical Exercise: Building a Simple Grade Calculator"
    ]
  },
  {
    "module_title": "Module 4: Control Flow: Looping Constructs",
    "lessons": [
      "Lesson 4.1: The `for` Loop: Iterating a Fixed Number of Times",
      "Lesson 4.2: The `while` Loop: Repeating While a Condition is True",
      "Lesson 4.3: The `do-while` Loop: Guaranteed At Least One Execution",
      "Lesson 4.4: Using `break` to Exit Loops Prematurely",
      "Lesson 4.5: Using `continue` to Skip Current Loop Iterations",
      "Lesson 4.6: Nested Loops: Iterating Through Multi-Dimensional Data",
      "Lesson 4.7: Practical Exercise: Generating a Multiplication Table"
    ]
  },
  {
    "module_title": "Module 5: Introduction to Arrays",
    "lessons": [
      "Lesson 5.1: What are Arrays? Storing Multiple Values of the Same Type",
      "Lesson 5.2: Declaring, Creating, and Initializing One-Dimensional Arrays",
      "Lesson 5.3: Accessing and Modifying Array Elements by Index",
      "Lesson 5.4: Iterating Through Arrays using `for` Loop and Enhanced `for-each` Loop",
      "Lesson 5.5: Common Array Operations: Sum, Average, Min, Max",
      "Lesson 5.6: Introduction to Multi-dimensional (2D) Arrays",
      "Lesson 5.7: Practical Challenge: Implementing a Basic Grid/Board Game"
    ]
  },
  {
    "module_title": "Module 6: Reusable Code with Methods (Functions)",
    "lessons": [
      "Lesson 6.1: Defining Your Own Methods: Syntax and Structure",
      "Lesson 6.2: Calling Methods and Understanding Execution Flow",
      "Lesson 6.3: Method Parameters: Passing Data to Methods",
      "Lesson 6.4: Return Types: Getting Data Back from Methods (including `void`)",
      "Lesson 6.5: Method Overloading: Creating Methods with the Same Name but Different Parameters",
      "Lesson 6.6: Understanding `static` Methods and Their Use Cases",
      "Lesson 6.7: Coding Exercise: Creating a Library of Utility Methods"
    ]
  },
  {
    "module_title": "Module 7: Object-Oriented Programming (OOP) Fundamentals - Part 1",
    "lessons": [
      "Lesson 7.1: Introduction to OOP: Why OOP? Core Principles Overview",
      "Lesson 7.2: Classes: The Blueprint for Objects",
      "Lesson 7.3: Objects: Instances of a Class and Their Lifecycle",
      "Lesson 7.4: Defining Class Attributes (Fields) and Behaviors (Methods)",
      "Lesson 7.5: Constructors: Special Methods for Object Initialization",
      "Lesson 7.6: Default vs. Parameterized Constructors",
      "Lesson 7.7: The `this` Keyword: Referring to the Current Object"
    ]
  },
  {
    "module_title": "Module 8: Object-Oriented Programming (OOP) Fundamentals - Part 2",
    "lessons": [
      "Lesson 8.1: Encapsulation: Data Hiding and the Role of `private` Access Modifier",
      "Lesson 8.2: Implementing Getters and Setters for Controlled Data Access",
      "Lesson 8.3: Access Modifiers: `public`, `private`, `protected`, and Default Reviewed",
      "Lesson 8.4: Packages: Organizing Classes and Controlling Access",
      "Lesson 8.5: Importing Classes from Other Packages",
      "Lesson 8.6: Practical Project: Building a Simple `BankAccount` Class"
    ]
  },
  {
    "module_title": "Module 9: Exception Handling",
    "lessons": [
      "Lesson 9.1: Understanding Errors in Java: Compile-time vs. Runtime (Exceptions)",
      "Lesson 9.2: What are Exceptions? The Exception Hierarchy (Checked vs. Unchecked)",
      "Lesson 9.3: Handling Exceptions with `try-catch` Blocks",
      "Lesson 9.4: The `finally` Block: Ensuring Code Execution",
      "Lesson 9.5: Throwing Your Own Exceptions with the `throw` Keyword",
      "Lesson 9.6: Common Runtime Exceptions and How to Deal with Them (e.g., `NullPointerException`)",
      "Lesson 9.7: Basic Debugging in IDEs for Tracing Program Flow and Exceptions"
    ]
  },
  {
    "module_title": "Module 10: Basic Input/Output and Simple File Operations",
    "lessons": [
      "Lesson 10.1: Reading User Input from the Console using the `Scanner` Class",
      "Lesson 10.2: Displaying Output to the Console with `System.out.println()` and `printf()`",
      "Lesson 10.3: Introduction to File I/O: Reading Text Files (FileReader, BufferedReader)",
      "Lesson 10.4: Writing Text to Files (FileWriter, BufferedWriter)",
      "Lesson 10.5: Understanding and Handling `IOException` during File Operations",
      "Lesson 10.6: Mini Project: Creating a Basic File Logger"
    ]
  },
  {
    "module_title": "Module 11: Introduction to Collections and Generics (Basic)",
    "lessons": [
      "Lesson 11.1: Why Use Collections? Limitations of Raw Arrays",
      "Lesson 11.2: The `ArrayList`: A Dynamic, Resizable Array",
      "Lesson 11.3: Basic `ArrayList` Operations (add, get, set, remove, size)",
      "Lesson 11.4: Introduction to Generics: Type Safety with Collections",
      "Lesson 11.5: Iterating Through `ArrayList` with `for` and `for-each` Loops",
      "Lesson 11.6: Practical Exercise: Managing a List of Student Names"
    ]
  },
  {
    "module_title": "Module 12: Building a Complete Beginner Java Project",
    "lessons": [
      "Lesson 12.1: Project Design: Console-Based Inventory Management System",
      "Lesson 12.2: Creating `Item` Class with Attributes and Methods",
      "Lesson 12.3: Implementing `Inventory` Class using `ArrayList`",
      "Lesson 12.4: Building a Menu-Driven User Interface for the System",
      "Lesson 12.5: Incorporating Error Handling for User Inputs",
      "Lesson 12.6: Saving and Loading Inventory Data to/from a Text File",
      "Lesson 12.7: Final Project Review and Debugging",
      "Lesson 12.8: Next Steps in Java: Where to Learn More (Intermediate OOP, Frameworks, etc.)"
    ]
  }
]

def list_course_syllabus(syllabus_data):
    """
    Parse and display course syllabus in a readable format
    """
    total_modules = len(syllabus_data)
    total_lessons = sum(len(module.get('lessons', [])) for module in syllabus_data)
    
    print("=" * 80)
    print("COURSE SYLLABUS OVERVIEW")
    print("=" * 80)
    print(f"\nTotal Modules: {total_modules}")
    print(f"Total Lessons: {total_lessons}")
    print("\n" + "=" * 80)
    print("DETAILED BREAKDOWN")
    print("=" * 80 + "\n")
    
    for module_idx, module in enumerate(syllabus_data, 1):
        module_title = module.get('module_title', f'Module {module_idx}')
        lessons = module.get('lessons', [])
        
        print(f"\n📚 {module_title}")
        print(f"   ({len(lessons)} lessons)")
        print("   " + "-" * 76)
        
        for lesson_idx, lesson in enumerate(lessons, 1):
            print(f"   {lesson_idx}. {lesson}")
        
        print()
    
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"Total Modules: {total_modules}")
    print(f"Total Lessons: {total_lessons}")
    print(f"Average Lessons per Module: {total_lessons/total_modules:.1f}")
    print("=" * 80)

def extract_topics_and_subtopics(syllabus_data):
    """
    Extract clean topics (module names) and subtopics (lesson names without numbering)
    """
    print("\n" + "=" * 80)
    print("TOPICS AND SUBTOPICS (Clean Format)")
    print("=" * 80 + "\n")
    
    for module in syllabus_data:
        # Extract clean module title (remove "Module N: " prefix)
        raw_module = module.get('module_title', '')
        clean_module = raw_module.split(':', 1)[1].strip() if ':' in raw_module else raw_module
        
        print(f"\n📌 TOPIC: {clean_module}")
        print("   " + "─" * 76)
        print("   SUBTOPICS:")
        
        lessons = module.get('lessons', [])
        for lesson in lessons:
            # Extract clean lesson title (remove "Lesson X.Y: " prefix)
            clean_lesson = lesson.split(':', 1)[1].strip() if ':' in lesson else lesson
            print(f"   • {clean_lesson}")

if __name__ == "__main__":
    # Check if JSON file provided as argument
    if len(sys.argv) > 1:
        try:
            with open(sys.argv[1], 'r', encoding='utf-8') as f:
                syllabus = json.load(f)
            print(f"Loaded syllabus from: {sys.argv[1]}\n")
        except Exception as e:
            print(f"Error loading file: {e}")
            print("Using sample syllabus instead.\n")
            syllabus = sample_syllabus
    else:
        print("Using sample Java syllabus\n")
        syllabus = sample_syllabus
    
    # Display full syllabus
    list_course_syllabus(syllabus)
    
    # Display clean topics and subtopics
    extract_topics_and_subtopics(syllabus)
