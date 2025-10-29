import React, { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate, useNavigate } from 'react-router-dom';
import axios from 'axios';
import './App.css';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Configure axios defaults
axios.defaults.headers.common['Content-Type'] = 'application/json';

// Auth Context
const AuthContext = React.createContext();

const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem('token'));
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (token) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
      // You could verify token here if needed
    }
    setLoading(false);
  }, [token]);

  const login = (userData, userToken) => {
    setUser(userData);
    setToken(userToken);
    localStorage.setItem('token', userToken);
    axios.defaults.headers.common['Authorization'] = `Bearer ${userToken}`;
  };

  const logout = () => {
    setUser(null);
    setToken(null);
    localStorage.removeItem('token');
    delete axios.defaults.headers.common['Authorization'];
  };

  return (
    <AuthContext.Provider value={{ user, login, logout, token, loading }}>
      {children}
    </AuthContext.Provider>
  );
};

const useAuth = () => {
  const context = React.useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
};

// Enhanced Loading Component for YouTube Integration
const LoadingSpinner = () => (
  <div className="loading-spinner">
    <div className="spinner"></div>
    <div className="loading-content">
      <h3>🎬 Finding Top YouTube Videos...</h3>
      <p className="loading-details">
        Searching for the most liked and recent educational content from expert creators
      </p>
      <div className="loading-steps">
        <div className="step active">📊 Analyzing engagement metrics...</div>
        <div className="step">🎯 Selecting top 5 videos...</div>
        <div className="step">📚 Generating course content...</div>
      </div>
    </div>
  </div>
);

// Landing Page Component
const LandingPage = () => {
  const navigate = useNavigate();
  const { user } = useAuth();

  if (user) {
    navigate('/dashboard');
    return null;
  }

  return (
    <div className="landing-page">
      <div className="hero-section">
        <div className="hero-content glass-panel">
          <h1 className="hero-title gradient-text">
            AI-Powered Mini Courses
          </h1>
          <p className="hero-subtitle">
            Enter any topic and get a complete course with lessons, videos, and quizzes
          </p>
          <div className="hero-buttons">
            <button 
              className="cta-button primary"
              onClick={() => navigate('/auth')}
            >
              Get Started
            </button>
            <button 
              className="cta-button secondary"
              onClick={() => navigate('/auth')}
            >
              Learn More
            </button>
          </div>
        </div>
      </div>
      
      <div className="features-section">
        <div className="features-grid">
          <div className="feature-card glass-panel">
            <span className="feature-icon">🧠</span>
            <h3>AI-Generated Content</h3>
            <p>Intelligent course creation powered by advanced AI</p>
          </div>
          
          <div className="feature-card glass-panel">
            <span className="feature-icon">📚</span>
            <h3>Structured Lessons</h3>
            <p>Well-organized lessons with clear explanations</p>
          </div>
          
          <div className="feature-card glass-panel">
            <span className="feature-icon">🎥</span>
            <h3>YouTube Integration</h3>
            <p>Top-rated YouTube videos from expert creators, selected based on engagement and recency</p>
          </div>
          
          <div className="feature-card glass-panel">
            <span className="feature-icon">📝</span>
            <h3>Interactive Quizzes</h3>
            <p>Test your knowledge with auto-generated quizzes</p>
          </div>
        </div>
      </div>
    </div>
  );
};

// Auth Component
const AuthPage = () => {
  const [isLogin, setIsLogin] = useState(true);
  const [formData, setFormData] = useState({
    username: '',
    email: '',
    password: ''
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const endpoint = isLogin ? '/auth/login' : '/auth/register';
      const data = isLogin 
        ? { username: formData.username, password: formData.password }
        : formData;

      const response = await axios.post(`${API}${endpoint}`, data);
      login(response.data.user, response.data.token);
      navigate('/dashboard');
    } catch (err) {
      // Handle different error response formats
      let errorMessage = 'Authentication failed';
      
      if (err.response?.data?.detail) {
        const detail = err.response.data.detail;
        
        // If detail is a string, use it directly
        if (typeof detail === 'string') {
          errorMessage = detail;
        }
        // If detail is an array (FastAPI validation errors)
        else if (Array.isArray(detail)) {
          errorMessage = detail.map(e => e.msg || JSON.stringify(e)).join(', ');
        }
        // If detail is an object
        else if (typeof detail === 'object') {
          errorMessage = detail.msg || JSON.stringify(detail);
        }
      } else if (err.message) {
        errorMessage = err.message;
      }
      
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-page">
      <div className="auth-container glass-panel">
        <h1 className="auth-title">{isLogin ? 'Welcome Back' : 'Create Account'}</h1>
        
        <form className="auth-form" onSubmit={handleSubmit}>
          {error && <div className="error-message">{error}</div>}
          
          <div className="form-group">
            <input
              type="text"
              placeholder="Username"
              value={formData.username}
              onChange={(e) => setFormData({...formData, username: e.target.value})}
              required
              className="form-input"
            />
          </div>
          
          {!isLogin && (
            <div className="form-group">
              <input
                type="email"
                placeholder="Email"
                value={formData.email}
                onChange={(e) => setFormData({...formData, email: e.target.value})}
                required
                className="form-input"
              />
            </div>
          )}
          
          <div className="form-group">
            <input
              type="password"
              placeholder="Password"
              value={formData.password}
              onChange={(e) => setFormData({...formData, password: e.target.value})}
              required
              className="form-input"
            />
          </div>
          
          <button 
            type="submit" 
            className="auth-button"
            disabled={loading}
          >
            {loading ? 'Please wait...' : (isLogin ? 'Sign In' : 'Sign Up')}
          </button>
        </form>
        
        <div className="auth-switch">
          {isLogin ? "Don't have an account? " : "Already have an account? "}
          <button 
            className="link-button"
            onClick={() => setIsLogin(!isLogin)}
          >
            {isLogin ? 'Sign Up' : 'Sign In'}
          </button>
        </div>
      </div>
    </div>
  );
};

// Enhanced Dashboard Component with YouTube Badges
const Dashboard = () => {
  const [courses, setCourses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showGenerator, setShowGenerator] = useState(false);
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    fetchCourses();
  }, []);

  const fetchCourses = async () => {
    try {
      const response = await axios.get(`${API}/courses`);
      setCourses(response.data);
    } catch (error) {
      console.error('Error fetching courses:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteCourse = async (courseId, e) => {
    // Stop event propagation to prevent navigation to course detail
    e.stopPropagation();
    
    if (!window.confirm('Are you sure you want to delete this course?')) {
      return;
    }

    try {
      await axios.delete(`${API}/courses/${courseId}`);
      // Refresh the course list
      setCourses(courses.filter(course => course.id !== courseId));
    } catch (error) {
      console.error('Error deleting course:', error);
      alert('Failed to delete course. Please try again.');
    }
  };

  if (loading) {
    return <div className="dashboard-loading">Loading your courses...</div>;
  }

  return (
    <div className="dashboard">
      <div className="dashboard-header modern-header">
        <div className="header-content">
          <div className="header-title-section">
            <h1 className="dashboard-title modern-title">{courses[0]?.topic || 'My Courses'}</h1>
            <p className="dashboard-subtitle">The Best Course For You</p>
          </div>
          <div className="nav-actions">
            <span className="user-greeting">Hello, {user?.username}!</span>
            <button 
              className="btn-primary generate-btn"
              onClick={() => setShowGenerator(true)}
            >
              Generate Course
            </button>
            <button 
              className="btn-secondary"
              onClick={logout}
            >
              Logout
            </button>
          </div>
        </div>
      </div>

      {showGenerator && (
        <CourseGenerator 
          onClose={() => setShowGenerator(false)}
          onCourseGenerated={fetchCourses}
        />
      )}

      <div className="courses-grid">
        {courses.length === 0 ? (
          <div className="empty-state">
            <span className="empty-icon">📚</span>
            <h3>No courses yet</h3>
            <p>Generate your first AI-powered course to get started</p>
            <button 
              className="btn-primary"
              onClick={() => setShowGenerator(true)}
            >
              Create First Course
            </button>
          </div>
        ) : (
          courses.map((course, index) => (
            <div 
              key={course.id} 
              className="course-card modern-card" 
              onClick={() => navigate(`/course/${course.id}`)}
            >
              <button 
                className="delete-course-btn"
                onClick={(e) => handleDeleteCourse(course.id, e)}
                title="Delete course"
              >
                🗑️
              </button>
              
              <div className="card-number">{index + 1}</div>
              
              <div className="card-content">
                <h3 className="card-title">{course.topic || course.title}</h3>
                <p className="card-subtitle">{course.lessons?.length || 0} Videos</p>
              </div>
              
              <button 
                className="card-action-btn"
                onClick={(e) => {
                  e.stopPropagation();
                  navigate(`/course/${course.id}`);
                }}
              >
                Start Now
                <span className="arrow-icon">→</span>
              </button>
            </div>
          ))
        )}
      </div>
    </div>
  );
};

// Course Generator Component
const CourseGenerator = ({ onClose, onCourseGenerated }) => {
  const [topic, setTopic] = useState('');
  const [level, setLevel] = useState('beginner');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!topic.trim()) return;

    setLoading(true);
    setError('');

    try {
      // Generate course
      const generateResponse = await axios.post(`${API}/courses/generate`, {
        topic: topic,
        level: level
      });

      // Save course
      await axios.post(`${API}/courses/save`, generateResponse.data);

      // Refresh course list and close modal
      await onCourseGenerated();
      onClose();
    } catch (err) {
      // Handle different error response formats
      let errorMessage = 'Failed to generate course';
      
      if (err.response?.data?.detail) {
        const detail = err.response.data.detail;
        
        // If detail is a string, use it directly
        if (typeof detail === 'string') {
          errorMessage = detail;
        }
        // If detail is an array (FastAPI validation errors)
        else if (Array.isArray(detail)) {
          errorMessage = detail.map(e => e.msg || JSON.stringify(e)).join(', ');
        }
        // If detail is an object
        else if (typeof detail === 'object') {
          errorMessage = detail.msg || JSON.stringify(detail);
        }
      } else if (err.message) {
        errorMessage = err.message;
      }
      
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="generator-overlay">
      <div className="generator-modal glass-panel">
        <div className="modal-header">
          <h2>Generate New Course</h2>
          <button className="close-btn" onClick={onClose}>×</button>
        </div>
        
        <div className="generator-form">
          {loading ? (
            <LoadingSpinner />
          ) : (
            <form onSubmit={handleSubmit}>
              {error && <div className="error-message">{error}</div>}
              
              <div className="form-group">
                <label>What would you like to learn about?</label>
                <input
                  type="text"
                  placeholder="e.g., JavaScript Promises, Machine Learning, Digital Marketing..."
                  value={topic}
                  onChange={(e) => setTopic(e.target.value)}
                  className="form-input topic-input"
                  required
                />
              </div>

              <div className="form-group">
                <label>Difficulty Level</label>
                <select 
                  value={level} 
                  onChange={(e) => setLevel(e.target.value)}
                  className="form-input"
                >
                  <option value="beginner">Beginner</option>
                  <option value="foundation">Foundation</option>
                  <option value="intermediate">Intermediate</option>
                  <option value="proficient">Proficient</option>
                  <option value="advanced">Advanced</option>
                  <option value="expert">Expert</option>
                  <option value="mastery">Mastery</option>
                </select>
              </div>

              <div className="form-actions">
                <button type="button" className="btn-secondary" onClick={onClose}>
                  Cancel
                </button>
                <button type="submit" className="btn-primary">
                  Generate Course
                </button>
              </div>
            </form>
          )}
        </div>
      </div>
    </div>
  );
};

// Enhanced Course View Component with YouTube Integration
const CourseView = () => {
  const [course, setCourse] = useState(null);
  const [currentLesson, setCurrentLesson] = useState(0);
  const [showQuiz, setShowQuiz] = useState(false);
  const [quizAnswers, setQuizAnswers] = useState({});
  const [quizResult, setQuizResult] = useState(null);
  const [loading, setLoading] = useState(true);
  const { user } = useAuth();
  const navigate = useNavigate();
  
  // Get course ID from URL
  const courseId = window.location.pathname.split('/').pop();

  useEffect(() => {
    fetchCourse();
  }, [courseId]);

  const fetchCourse = async () => {
    try {
      const response = await axios.get(`${API}/courses/${courseId}`);
      setCourse(response.data);
    } catch (error) {
      console.error('Error fetching course:', error);
      navigate('/dashboard');
    } finally {
      setLoading(false);
    }
  };

  const handleQuizSubmit = async () => {
    try {
      const answers = course.quizzes.map((_, index) => quizAnswers[index] || '');
      const response = await axios.post(`${API}/quiz/submit`, {
        course_id: courseId,
        user_id: user.id,
        answers
      });
      setQuizResult(response.data);
    } catch (error) {
      console.error('Error submitting quiz:', error);
    }
  };

  if (loading) {
    return <div className="course-loading">Loading course...</div>;
  }

  if (!course) {
    return <div className="course-error">Course not found</div>;
  }

  return (
    <div className="course-view">
      <div className="course-header">
        <button className="back-btn" onClick={() => navigate('/dashboard')}>
          ← Back to Dashboard
        </button>
        <h1 className="gradient-text">{course.title}</h1>
        <p>{course.description}</p>
        <div className="course-stats">
          <span className="stat">
            <strong>{course.totalModules || 0}</strong> Modules
          </span>
          <span className="stat">
            <strong>{course.totalLessons || course.lessons?.length || 0}</strong> Lessons
          </span>
          <span className="stat">
            <strong>{course.level || 'Beginner'}</strong> Level
          </span>
        </div>
      </div>

      <div className="course-content">
        <div className="course-sidebar glass-panel">
          <h3>Course Content</h3>
          <div className="course-info-mini">
            <p><strong>{course.totalLessons || course.lessons?.length || 0}</strong> Total Lessons</p>
          </div>
          
          <div className="lesson-list">
            {course.lessons && course.lessons.length > 0 ? (
              course.lessons.map((lesson, index) => {
                const hasVideos = lesson.videos && lesson.videos.length > 0;
                return (
                  <button
                    key={lesson.id}
                    className={`lesson-item ${currentLesson === index ? 'active' : ''}`}
                    onClick={() => {setCurrentLesson(index); setShowQuiz(false);}}
                  >
                    <span className="lesson-number">{index + 1}</span>
                    <div className="lesson-info">
                      <span className="lesson-title">{lesson.title}</span>
                      <span className="lesson-meta">
                        {lesson.moduleName && <span className="module-badge">{lesson.moduleName}</span>}
                        {hasVideos ? (
                          <span className="video-count">🎥 {lesson.videos.length}</span>
                        ) : (
                          <span className="no-video">📝 Reading</span>
                        )}
                      </span>
                    </div>
                  </button>
                );
              })
            ) : (
              <div className="no-lessons">No lessons available</div>
            )}
          </div>

          {course.quizzes && course.quizzes.length > 0 && (
            <div className="quiz-item">
              <button
                className={`lesson-item ${showQuiz ? 'active' : ''}`}
                onClick={() => setShowQuiz(true)}
              >
                <span className="lesson-number">📝</span>
                <span className="lesson-title">Course Quiz</span>
              </button>
            </div>
          )}
        </div>

        <div className="course-main glass-panel">
          {showQuiz ? (
            <div className="quiz-section">
              <h2>Course Quiz</h2>
              
              {quizResult ? (
                <div className="quiz-result">
                  <h3>Quiz Results</h3>
                  <div className="score-display">
                    <span className="score">{quizResult.result.score}/{quizResult.result.total_questions}</span>
                    <span className="percentage">{quizResult.percentage}%</span>
                  </div>
                  
                  <div className="result-details">
                    {course.quizzes.map((quiz, index) => (
                      <div key={index} className="question-result">
                        <div className="question">{quiz.question}</div>
                        <div className={`answer ${quizAnswers[index] === quiz.correct_answer ? 'correct' : 'incorrect'}`}>
                          Your answer: {quizAnswers[index] || 'Not answered'}
                        </div>
                        <div className="correct-answer">Correct answer: {quiz.correct_answer}</div>
                        {quiz.explanation && <div className="explanation">{quiz.explanation}</div>}
                      </div>
                    ))}
                  </div>
                </div>
              ) : (
                <div className="quiz-questions">
                  {course.quizzes.map((quiz, index) => (
                    <div key={index} className="quiz-question">
                      <h4>Question {index + 1}</h4>
                      <div className="question-text">{quiz.question}</div>
                      
                      <div className="quiz-options">
                        {quiz.options.map((option, optionIndex) => (
                          <label key={optionIndex} className="quiz-option">
                            <input
                              type="radio"
                              name={`question-${index}`}
                              value={option}
                              onChange={(e) => setQuizAnswers({
                                ...quizAnswers,
                                [index]: e.target.value
                              })}
                            />
                            {option}
                          </label>
                        ))}
                      </div>
                    </div>
                  ))}
                  
                  <button className="btn-primary" onClick={handleQuizSubmit}>
                    Submit Quiz
                  </button>
                </div>
              )}
            </div>
          ) : (
            <div className="lesson-content">
              <h2>{course.lessons[currentLesson]?.title}</h2>
              
              <div className="lesson-text">
                {course.lessons[currentLesson]?.content.split('\n').map((paragraph, index) => (
                  <p key={index}>{paragraph}</p>
                ))}
              </div>
              
              {course.lessons[currentLesson]?.code_examples && (
                <div className="code-section">
                  <h3>Code Examples</h3>
                  <pre className="code-block">
                    <code>{course.lessons[currentLesson].code_examples}</code>
                  </pre>
                </div>
              )}

              {course.lessons[currentLesson]?.videos?.length > 0 && (
                <div className="videos-section enhanced-videos">
                  <h3>🎬 Expert YouTube Videos</h3>
                  <div className="video-grid">
                    {course.lessons[currentLesson].videos.map((video, index) => (
                      <div key={index} className="video-card enhanced">
                        <div className="video-thumbnail-wrapper">
                          <img 
                            src={video.thumbnail} 
                            alt={video.title}
                            className="video-thumbnail"
                            loading="lazy"
                            onError={(e) => {
                              const videoId = video.url.split('v=')[1]?.split('&')[0];
                              if (videoId) {
                                e.target.src = `https://img.youtube.com/vi/${videoId}/hqdefault.jpg`;
                              }
                            }}
                          />
                          <div className="video-overlay">
                            <div className="play-button">▶️</div>
                          </div>
                        </div>
                        <div className="video-info">
                          <h4 className="video-title">{video.title}</h4>
                          <a 
                            href={video.url} 
                            target="_blank" 
                            rel="noopener noreferrer"
                            className="watch-button"
                          >
                            🎥 Watch on YouTube
                          </a>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              <div className="lesson-navigation">
                <button 
                  className="btn-secondary"
                  onClick={() => setCurrentLesson(Math.max(0, currentLesson - 1))}
                  disabled={currentLesson === 0}
                >
                  Previous Lesson
                </button>
                <button 
                  className="btn-secondary"
                  onClick={() => setCurrentLesson(Math.min(course.lessons.length - 1, currentLesson + 1))}
                  disabled={currentLesson === course.lessons.length - 1}
                >
                  Next Lesson
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

// Protected Route Component
const ProtectedRoute = ({ children }) => {
  const { token, loading } = useAuth();
  
  if (loading) {
    return <div className="loading-spinner">Loading...</div>;
  }
  
  return token ? children : <Navigate to="/auth" />;
};

// Main App Component
function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <AuthProvider>
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/auth" element={<AuthPage />} />
            
            <Route path="/dashboard" element={
              <ProtectedRoute>
                <Dashboard />
              </ProtectedRoute>
            } />
            
            <Route path="/course/:courseId" element={
              <ProtectedRoute>
                <CourseView />
              </ProtectedRoute>
            } />
            <Route path="*" element={<Navigate to="/" />} />
          </Routes>
        </AuthProvider>
      </BrowserRouter>
    </div>
  );
}

export default App;
