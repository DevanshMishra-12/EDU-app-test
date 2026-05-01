import React, { useState, useEffect, useMemo } from "react";
import {
  askQuestion,
  askTopicQuestion,
  fetchWebContent,
  getDashboard,
  processPdf,
  searchTopic,
  submitQuiz,
} from "./api";
import logo from "./assets/edu-cap-logo.png";

const metricLabels = [
  { key: "total_attempts", label: "Total Attempts" },
  { key: "total_correct", label: "Correct Answers" },
  { key: "total_wrong", label: "Wrong Answers" },
];
const pages = ["home", "doc-analyzer", "topic-explore", "profile", "signup"];

const pageSections = {
  home: [
    { id: "home-overview", label: "Overview" },
    { id: "home-features", label: "Features" },
    { id: "home-tech", label: "Technology" },
    { id: "home-difference", label: "Why Different" },
  ],
  "doc-analyzer": [
    { id: "doc-upload", label: "Upload PDF" },
    { id: "doc-summary", label: "Quick Summary" },
    { id: "doc-quiz", label: "Quiz" },
    { id: "doc-progress", label: "Your Progress" },
  ],
  "topic-explore": [
    { id: "topic-input", label: "Enter Topic" },
    { id: "topic-summary", label: "Quick Summary" },
    { id: "topic-courses", label: "Recommended Courses" },
    { id: "topic-sites", label: "Websites & YouTube" },
    { id: "topic-chat", label: "Ask Question" },
  ],
};

const defaultDashboard = {
  summary: { total_attempts: 0, total_correct: 0, total_wrong: 0, accuracy: 0 },
  weak_topics: [],
  mode: "normal",
  rag_ready: false,
  chapter_count: 0,
  chapters: [],
};

function normalizeDashboard(raw) {
  const summary = raw?.summary || {};
  const chapters = Array.isArray(raw?.chapters) ? raw.chapters : [];

  return {
    summary: {
      total_attempts: Number(summary.total_attempts || 0),
      total_correct: Number(summary.total_correct || 0),
      total_wrong: Number(summary.total_wrong || 0),
      accuracy: Number(summary.accuracy || 0),
    },
    weak_topics: Array.isArray(raw?.weak_topics) ? raw.weak_topics : [],
    mode: typeof raw?.mode === "string" ? raw.mode : "normal",
    rag_ready: Boolean(raw?.rag_ready),
    chapter_count: Number(raw?.chapter_count || chapters.length),
    chapters: chapters.map((chapter, index) => ({
      index: Number(chapter?.index ?? index),
      title: chapter?.title || `Chapter ${index + 1}`,
      content: chapter?.content || "",
      quiz: Array.isArray(chapter?.quiz) ? chapter.quiz : [],
      difficulty: chapter?.difficulty || "normal",
    })),
  };
}

function MetricCard({ label, value, accent = false }) {
  return (
    <article className={accent ? "metric-card accent" : "metric-card"}>
      <span>{label}</span>
      <strong>{value}</strong>
    </article>
  );
}

function StatusBanner({ message, kind = "info" }) {
  if (!message) {
    return null;
  }

  const className = kind === "error" ? "status-banner error" : "status-banner";
  return <div className={className}>{message}</div>;
}

function TopNav({ activePage, onChangePage, theme, onToggleTheme, user, onLogout }) {
  return (
    <nav className="top-nav">
      <div className="brand">
        <div className="brand-logo" aria-hidden="true">
          <img src={logo} alt="Edu-cap.ai logo" />
        </div>
        <div className="brand-copy">
          <span className="brand-title">Edu-cap.ai</span>
          <span className="brand-tagline">Smart Study Companion</span>
        </div>
      </div>
      {user ? (
        <div className="main-links">
          <button
            type="button"
            className={activePage === "home" ? "main-link active" : "main-link"}
            onClick={() => onChangePage("home")}
          >
            <span aria-hidden="true">🏠</span>
            Home
          </button>
          <button
            type="button"
            className={activePage === "doc-analyzer" ? "main-link active" : "main-link"}
            onClick={() => onChangePage("doc-analyzer")}
          >
            <span aria-hidden="true">📄</span>
            Doc Analyzer
          </button>
          <button
            type="button"
            className={activePage === "topic-explore" ? "main-link active" : "main-link"}
            onClick={() => onChangePage("topic-explore")}
          >
            <span aria-hidden="true">🧭</span>
            Topic Explore
          </button>
        </div>
      ) : null}
      <div className="top-actions">
        <button type="button" className="theme-toggle-button" onClick={onToggleTheme}>
          {theme === "dark" ? "☀️ Light" : "🌙 Dark"}
        </button>
        {user ? (
          <>
            <span className="user-badge">{user.name}</span>
            <button type="button" className="sign-in-button" onClick={onLogout}>
              Logout
            </button>
          </>
        ) : (
          <>
            <button
              type="button"
              className={activePage === "signup" ? "sign-in-button active" : "sign-in-button"}
              onClick={() => onChangePage("signup")}
            >
              Sign Up
            </button>
            <button
              type="button"
              className={activePage === "profile" ? "sign-in-button active" : "sign-in-button"}
              onClick={() => onChangePage("profile")}
            >
              Sign In
            </button>
          </>
        )}
      </div>
    </nav>
  );
}

function SubNav({ items }) {
  return (
    <nav className="sub-nav">
      {items.map((item) => (
        <a key={item.id} href={`#${item.id}`} className="sub-link">
          {item.label}
        </a>
      ))}
    </nav>
  );
}

function HomeVisuals() {
  return (
    <section className="panel home-visual-panel" aria-label="Project architecture visuals">
      <div className="panel-heading">
        <h2>How the platform works</h2>
        <span>Architecture + Flow</span>
      </div>
      <div className="visual-grid">
        <article className="visual-card">
          <h3>System Architecture</h3>
          <svg viewBox="0 0 900 420" role="img" aria-label="System architecture diagram">
            <defs>
              <linearGradient id="cardBlue" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stopColor="#83deff" stopOpacity="0.45" />
                <stop offset="100%" stopColor="#6e87ff" stopOpacity="0.35" />
              </linearGradient>
            </defs>
            <rect x="30" y="60" width="240" height="110" rx="18" fill="url(#cardBlue)" />
            <text x="55" y="105" fill="#eaf4ff" fontSize="24" fontWeight="700">
              React Frontend
            </text>
            <text x="55" y="135" fill="#bee9ff" fontSize="16">
              Home / Doc Analyzer / Topic Explore
            </text>

            <rect x="330" y="60" width="240" height="110" rx="18" fill="url(#cardBlue)" />
            <text x="375" y="105" fill="#eaf4ff" fontSize="24" fontWeight="700">
              FastAPI Layer
            </text>
            <text x="365" y="135" fill="#bee9ff" fontSize="16">
              /api endpoints + orchestration
            </text>

            <rect x="630" y="60" width="240" height="110" rx="18" fill="url(#cardBlue)" />
            <text x="665" y="105" fill="#eaf4ff" fontSize="24" fontWeight="700">
              AI Services
            </text>
            <text x="650" y="135" fill="#bee9ff" fontSize="16">
              RAG + Quiz + Web Explore
            </text>

            <rect x="180" y="250" width="240" height="110" rx="18" fill="url(#cardBlue)" />
            <text x="235" y="295" fill="#eaf4ff" fontSize="24" fontWeight="700">
              PDF Content
            </text>
            <text x="212" y="325" fill="#bee9ff" fontSize="16">
              chapters, quiz, progress state
            </text>

            <rect x="500" y="250" width="240" height="110" rx="18" fill="url(#cardBlue)" />
            <text x="560" y="295" fill="#eaf4ff" fontSize="24" fontWeight="700">
              Web Sources
            </text>
            <text x="530" y="325" fill="#bee9ff" fontSize="16">
              courses, sites, topic answers
            </text>

            <path d="M270 115H330" stroke="#8fcdff" strokeWidth="4" />
            <path d="M570 115H630" stroke="#8fcdff" strokeWidth="4" />
            <path d="M450 170V250" stroke="#8fcdff" strokeWidth="4" />
            <path d="M300 250L390 170" stroke="#8fcdff" strokeWidth="4" />
            <path d="M620 250L530 170" stroke="#8fcdff" strokeWidth="4" />
          </svg>
        </article>

        <article className="visual-card">
          <h3>Learning Journey Flow</h3>
          <div className="big-flow">
            <div className="flow-step">
              <strong>01</strong>
              <span>Upload PDF / Enter Topic</span>
            </div>
            <div className="flow-arrow">→</div>
            <div className="flow-step">
              <strong>02</strong>
              <span>Analyze and Generate Summary</span>
            </div>
            <div className="flow-arrow">→</div>
            <div className="flow-step">
              <strong>03</strong>
              <span>Practice with Quiz + Q&A</span>
            </div>
            <div className="flow-arrow">→</div>
            <div className="flow-step">
              <strong>04</strong>
              <span>Track Progress and Improve</span>
            </div>
          </div>
        </article>
      </div>
    </section>
  );
}

function formatDifficultyLabel(value) {
  if (!value) {
    return "Unknown";
  }

  return `${value.charAt(0).toUpperCase()}${value.slice(1)}`;
}

function App() {
  const [currentUser, setCurrentUser] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem("eduCapCurrentUser") || "null");
    } catch {
      return null;
    }
  });
  const [activePage, setActivePage] = useState(() => {
    try {
      return currentUser ? "home" : "signup";
    } catch {
      return "signup";
    }
  });
  const [authMode, setAuthMode] = useState(currentUser ? "signin" : "signup");
  const [authMessage, setAuthMessage] = useState("");
  const [dashboard, setDashboard] = useState(defaultDashboard);
  const [selectedFiles, setSelectedFiles] = useState([]);
  const [activeChapter, setActiveChapter] = useState(0);
  const [answersByChapter, setAnswersByChapter] = useState({});
  const [quizResult, setQuizResult] = useState(null);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [loading, setLoading] = useState(true);
  const [theme, setTheme] = useState("dark");
  useEffect(() => {
    document.body.dataset.theme = theme;
  }, [theme]);
  const [uploading, setUploading] = useState(false);
  const [asking, setAsking] = useState(false);
  const [searchingTopic, setSearchingTopic] = useState(false);
  const [loadingTopicContent, setLoadingTopicContent] = useState(false);
  const [askingTopic, setAskingTopic] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [topicQuery, setTopicQuery] = useState("");
  const [topicData, setTopicData] = useState({ articles: [], courses: [] });
  const [selectedTopicUrl, setSelectedTopicUrl] = useState("");
  const [selectedTopicContent, setSelectedTopicContent] = useState("");
  const [topicSummary, setTopicSummary] = useState("");
  const [topicQuestion, setTopicQuestion] = useState("");
  const [topicAnswer, setTopicAnswer] = useState("");

  function getStoredUsers() {
    try {
      return JSON.parse(localStorage.getItem("eduCapUsers") || "{}");
    } catch {
      return {};
    }
  }

  function saveStoredUsers(users) {
    try {
      localStorage.setItem("eduCapUsers", JSON.stringify(users));
    } catch {
      // ignore storage errors
    }
  }

  function loginUser(user) {
    setCurrentUser(user);
    setAuthMessage("Welcome back, " + user.name + "!");
    localStorage.setItem("eduCapCurrentUser", JSON.stringify(user));
    setActivePage("home");
  }

  function handleSignUp(event) {
    event.preventDefault();
    setAuthMessage("");
    const formData = new FormData(event.target);
    const name = formData.get("name")?.toString().trim();
    const email = formData.get("email")?.toString().trim().toLowerCase();
    const password = formData.get("password")?.toString();

    if (!name || !email || !password) {
      setAuthMessage("Please complete all sign-up fields.");
      return;
    }

    const users = getStoredUsers();
    if (users[email]) {
      setAuthMessage("An account already exists with that email.");
      return;
    }

    const user = { name, email, password };
    saveStoredUsers({ ...users, [email]: user });
    loginUser(user);
  }

  function handleSignIn(event) {
    event.preventDefault();
    setAuthMessage("");
    const formData = new FormData(event.target);
    const email = formData.get("email")?.toString().trim().toLowerCase();
    const password = formData.get("password")?.toString();

    if (!email || !password) {
      setAuthMessage("Please enter both email and password.");
      return;
    }

    const users = getStoredUsers();
    const account = users[email];
    if (!account || account.password !== password) {
      setAuthMessage("Email or password is incorrect.");
      return;
    }

    loginUser(account);
  }

  function handleLogout() {
    setCurrentUser(null);
    setAuthMode("signup");
    setAuthMessage("You have been signed out.");
    setActivePage("signup");
    localStorage.removeItem("eduCapCurrentUser");
  }

  useEffect(() => {
    if (currentUser) {
      loadDashboard();
    }
  }, [currentUser]);

  async function loadDashboard() {
    try {
      setLoading(true);
      setError("");
      const data = await getDashboard();
      const safeDashboard = normalizeDashboard(data);
      setDashboard(safeDashboard);
      if (safeDashboard.chapters.length > 0) {
        setActiveChapter((current) => Math.min(current, safeDashboard.chapters.length - 1));
      }
    } catch (loadError) {
      setError(loadError.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleUpload(event) {
    event.preventDefault();
    if (selectedFiles.length === 0) {
      setError("Select at least one PDF before processing.");
      return;
    }

    try {
      setUploading(true);
      setError("");
      setQuizResult(null);
      setAnswer("");
      const payload = await processPdf(selectedFiles);
      setDashboard(normalizeDashboard(payload?.dashboard));
      setActiveChapter(0);
      setAnswersByChapter({});
    } catch (uploadError) {
      setError(uploadError.message);
    } finally {
      setUploading(false);
    }
  }

  async function handleAsk(event) {
    event.preventDefault();
    if (!question.trim()) {
      setError("Enter a question before asking AI.");
      return;
    }

    try {
      setAsking(true);
      setError("");
      const payload = await askQuestion(question);
      setAnswer(payload.answer);
    } catch (askError) {
      setError(askError.message);
    } finally {
      setAsking(false);
    }
  }

  function updateAnswer(chapterIndex, questionIndex, value) {
    setAnswersByChapter((current) => ({
      ...current,
      [chapterIndex]: {
        ...(current[chapterIndex] || {}),
        [questionIndex]: value,
      },
    }));
  }

  async function handleQuizSubmit() {
    const chapter = dashboard.chapters[activeChapter];
    if (!chapter) {
      return;
    }

    const answersMap = answersByChapter[chapter.index] || {};
    const orderedAnswers = chapter.quiz.map((_, index) => answersMap[index] || "");

    if (orderedAnswers.some((entry) => !entry)) {
      setError("Answer every quiz question before submitting.");
      return;
    }

    try {
      setSubmitting(true);
      setError("");
      const payload = await submitQuiz(chapter.index, orderedAnswers);
      setQuizResult(payload);
      setDashboard(normalizeDashboard(payload?.dashboard));
    } catch (submitError) {
      setError(submitError.message);
    } finally {
      setSubmitting(false);
    }
  }

  async function handleTopicSearch(event) {
    event.preventDefault();
    if (!topicQuery.trim()) {
      setError("Enter a topic name first.");
      return;
    }

    try {
      setSearchingTopic(true);
      setError("");
      setTopicAnswer("");
      const payload = await searchTopic(topicQuery.trim(), "Both");
      setTopicData({
        articles: Array.isArray(payload.articles) ? payload.articles : [],
        courses: Array.isArray(payload.courses) ? payload.courses : [],
      });
      const firstUrl = payload.articles?.[0] || payload.courses?.[0] || "";
      setSelectedTopicUrl(firstUrl);
      if (firstUrl) {
        await loadTopicContent(firstUrl);
      } else {
        setSelectedTopicContent("");
        setTopicSummary("");
      }
    } catch (topicError) {
      setError(topicError.message);
    } finally {
      setSearchingTopic(false);
    }
  }

  async function loadTopicContent(url) {
    if (!url) return;
    try {
      setLoadingTopicContent(true);
      setError("");
      const payload = await fetchWebContent(url);
      setSelectedTopicUrl(url);
      setSelectedTopicContent(payload.content || "");
      setTopicSummary(payload.explanation || "No summary available for this source.");
    } catch (contentError) {
      setError(contentError.message);
    } finally {
      setLoadingTopicContent(false);
    }
  }

  async function handleTopicQuestion(event) {
    event.preventDefault();
    if (!topicQuestion.trim()) {
      setError("Enter a question for topic chat.");
      return;
    }
    if (!selectedTopicContent) {
      setError("Load a website source first to ask contextual questions.");
      return;
    }

    try {
      setAskingTopic(true);
      setError("");
      const payload = await askTopicQuestion(selectedTopicContent, topicQuestion.trim());
      setTopicAnswer(payload.answer || "");
    } catch (topicAskError) {
      setError(topicAskError.message);
    } finally {
      setAskingTopic(false);
    }
  }

  const currentChapter = dashboard.chapters[activeChapter];
  const accuracyPercent = Math.round((dashboard.summary.accuracy || 0) * 100);
  const currentAnswers = currentChapter ? answersByChapter[currentChapter.index] || {} : {};
  const answeredCount = currentChapter
    ? currentChapter.quiz.filter((_, index) => Boolean(currentAnswers[index])).length
    : 0;
  const questionCount = currentChapter ? currentChapter.quiz.length : 0;
  const completionPercent =
    questionCount === 0 ? 0 : Math.round((answeredCount / questionCount) * 100);
  const homeSections = pageSections.home;
  const docSections = pageSections["doc-analyzer"];
  const topicSections = pageSections["topic-explore"];
  const websiteLinks = useMemo(
    () =>
      topicData.articles.filter((url) => !/youtube\.com|youtu\.be/i.test(url)).slice(0, 8),
    [topicData.articles]
  );
  const youtubeLinks = useMemo(
    () =>
      [...topicData.articles, ...topicData.courses].filter((url) =>
        /youtube\.com|youtu\.be/i.test(url)
      ),
    [topicData]
  );

  const isAuthenticated = Boolean(currentUser);
  const authError = authMessage && /incorrect|exists|required|complete/.test(authMessage.toLowerCase()) ? "error" : "info";

  if (!isAuthenticated) {
    return (
      <div className={`app-shell ${theme}-theme`}>
        <div className="auth-page">
          <section className="panel auth-preview-panel">
            <div className="auth-preview-header">
              <div className="preview-avatar">D</div>
              <div>
                <p className="eyebrow">Preview Profile</p>
                <h2>Edu-cap.ai Learner</h2>
                <p className="section-lead">AI Student · Joined Apr 2026</p>
              </div>
            </div>
            <div className="preview-badges">
              <span className="pill normal">normal</span>
              <span className="pill easy">easy</span>
            </div>
            <div className="auth-stats-grid">
              <article className="stat-card">
                <span>0</span>
                <small>Completed</small>
              </article>
              <article className="stat-card">
                <span>0%</span>
                <small>Accuracy</small>
              </article>
              <article className="stat-card">
                <span>1</span>
                <small>Streak</small>
              </article>
            </div>
            <div className="profile-info-card">
              <div className="panel-heading compact">
                <h3>Weak Topics</h3>
                <span>0 topics</span>
              </div>
              <p className="muted">No weak topics yet.</p>
            </div>
            <div className="auth-summary-grid">
              <div>
                <span>Learning Mode</span>
                <strong>normal</strong>
              </div>
              <div>
                <span>Difficulty</span>
                <strong>easy</strong>
              </div>
              <div>
                <span>PDFs Processed</span>
                <strong>0</strong>
              </div>
              <div>
                <span>Total Sessions</span>
                <strong>0</strong>
              </div>
            </div>
          </section>

          <section className="panel auth-form-panel">
            <header className="panel-heading">
              <h2>{authMode === "signup" ? "Create Account" : "Welcome Back"}</h2>
              <p className="section-lead">{authMode === "signup" ? "Register to save learning progress." : "Sign in to continue your study journey."}</p>
            </header>
            <div className="auth-switch">
              <button
                type="button"
                className={authMode === "signup" ? "auth-tab active" : "auth-tab"}
                onClick={() => {
                  setAuthMode("signup");
                  setAuthMessage("");
                }}
              >
                Sign Up
              </button>
              <button
                type="button"
                className={authMode === "signin" ? "auth-tab active" : "auth-tab"}
                onClick={() => {
                  setAuthMode("signin");
                  setAuthMessage("");
                }}
              >
                Sign In
              </button>
            </div>
            {authMode === "signup" ? (
              <form className="sign-in-form" onSubmit={handleSignUp}>
                <label className="input-group">
                  <span>Name</span>
                  <input type="text" name="name" required placeholder="Your full name" />
                </label>
                <label className="input-group">
                  <span>Email</span>
                  <input type="email" name="email" required placeholder="you@example.com" />
                </label>
                <label className="input-group">
                  <span>Password</span>
                  <input type="password" name="password" required placeholder="Create a strong password" />
                </label>
                <button type="submit" className="skeuomorph-button">Create Account</button>
              </form>
            ) : (
              <form className="sign-in-form" onSubmit={handleSignIn}>
                <label className="input-group">
                  <span>Email</span>
                  <input type="email" name="email" required placeholder="you@example.com" />
                </label>
                <label className="input-group">
                  <span>Password</span>
                  <input type="password" name="password" required placeholder="Enter your password" />
                </label>
                <button type="submit" className="skeuomorph-button">Sign In</button>
              </form>
            )}
            <p className="form-note">
              {authMode === "signup"
                ? "Already registered? Switch to Sign In."
                : "Need an account? Switch to Sign Up."}
            </p>
          </section>
        </div>
        <StatusBanner message={authMessage} kind={authError} />
      </div>
    );
  }

  return (
      <div className={`app-shell ${theme}-theme`}>
      <TopNav
        activePage={activePage}
        theme={theme}
        user={currentUser}
        onLogout={handleLogout}
        onToggleTheme={() => setTheme(theme === "dark" ? "light" : "dark")}
        onChangePage={(nextPage) => {
          setActivePage(nextPage);
          window.scrollTo({ top: 0, behavior: "smooth" });
        }}
      />

      {activePage === "home" ? (
        <>
          <header className="hero">
            <div className="hero-copy">
              <p className="eyebrow">Smart Learning Platform</p>
              <h1>Master any subject with AI</h1>
              <p className="hero-text">
                Learn faster with guided document analysis, AI-powered topic exploration, and a clean study experience built for students.
              </p>
              <div className="hero-actions">
                <button type="button" className="skeuomorph-button" onClick={() => setActivePage("doc-analyzer")}>Doc Analyzer</button>
                <button type="button" className="secondary-button" onClick={() => setActivePage("topic-explore")}>Topic Explorer</button>
              </div>
            </div>
          </header>

          <section id="homepage-intro" className="panel home-section-panel">
            <div className="panel-heading">
              <h2>Intro</h2>
            </div>
            <p className="section-lead">
              Edu-cap.ai helps you study smarter by turning content into clear summaries, quizzes, and topic-based learning support.
            </p>
            <p>
              Start with a simple workflow: upload study material, review AI-powered insights, and use the same platform to explore related subjects.
            </p>
            <div className="section-actions">
              <button type="button" className="skeuomorph-button" onClick={() => setActivePage("doc-analyzer")}>Go to Doc Analyzer</button>
            </div>
          </section>

          <section id="doc-analyzer-intro" className="panel home-section-panel">
            <div className="panel-heading">
              <h2>Doc Analyzer</h2>
            </div>
            <p className="section-lead">Analyze documents, create chapters, and generate quizzes from PDFs.</p>
            <p>
              Upload your study documents to extract structured content, review summaries, and build practice questions for better retention.
            </p>
            <div className="section-actions">
              <button type="button" className="skeuomorph-button" onClick={() => setActivePage("doc-analyzer")}>Open Doc Analyzer</button>
            </div>
          </section>

          <section id="topic-explorer-intro" className="panel home-section-panel">
            <div className="panel-heading">
              <h2>Topic Explorer</h2>
            </div>
            <p className="section-lead">Search topics, get curated sources, and ask questions with context.</p>
            <p>
              Explore any subject using AI-backed research, course recommendations, and source-based answers to help you learn faster.
            </p>
            <div className="section-actions">
              <button type="button" className="skeuomorph-button" onClick={() => setActivePage("topic-explore")}>Open Topic Explorer</button>
            </div>
          </section>
        </>
      ) : null}

      {activePage === "doc-analyzer" ? (
        <>
          <header className="hero">
            <div className="hero-copy">
              <p className="eyebrow">Page 1</p>
              <h1>Doc Analyzer</h1>
              <p className="hero-text">
                Upload PDFs, generate quiz-ready chapters, ask document questions, and track
                learning performance.
              </p>
            </div>
          </header>
          <SubNav items={docSections} />

          <section id="doc-upload" className="panel">
            <div className="panel-heading">
              <h2>Upload PDF</h2>
              <span>{selectedFiles.length} selected</span>
            </div>
            <p className="section-lead">Bring your study documents and start structured analysis.</p>
            <form className="upload-panel embedded" onSubmit={handleUpload}>
              <label className="upload-label" htmlFor="pdf-upload">
                Upload Learning PDFs
              </label>
              <input
                id="pdf-upload"
                type="file"
                accept=".pdf"
                multiple
                onChange={(event) => setSelectedFiles(Array.from(event.target.files || []))}
              />
              <div className="upload-meta">
                <span>Backend status: {dashboard.rag_ready ? "Document Ready" : "Waiting"}</span>
                <button type="submit" disabled={uploading}>
                  {uploading ? "Processing..." : "Process Documents"}
                </button>
              </div>
            </form>
          </section>

          <section id="doc-summary" className="panel">
            <div className="panel-heading">
              <h2>Quick Summary</h2>
              <span className={`mode-pill ${dashboard.mode}`}>{dashboard.mode}</span>
            </div>
            <p className="section-lead">Snapshot of your current learning performance.</p>
            <div className="metrics-grid">
              {metricLabels.map((item) => (
                <MetricCard key={item.key} label={item.label} value={dashboard.summary[item.key]} />
              ))}
              <MetricCard label="Accuracy" value={`${accuracyPercent}%`} accent />
            </div>
            <div className="accuracy-track" aria-label="Overall accuracy percentage">
              <div className="accuracy-fill" style={{ width: `${accuracyPercent}%` }} />
            </div>
            <div className="tiny-chart" aria-label="Learning metrics chart">
              <div className="chart-col">
                <span
                  className="chart-bar attempts"
                  style={{ height: `${Math.min(100, dashboard.summary.total_attempts * 10)}%` }}
                />
                <small>Attempts</small>
              </div>
              <div className="chart-col">
                <span
                  className="chart-bar correct"
                  style={{ height: `${Math.min(100, dashboard.summary.total_correct * 10)}%` }}
                />
                <small>Correct</small>
              </div>
              <div className="chart-col">
                <span
                  className="chart-bar wrong"
                  style={{ height: `${Math.min(100, dashboard.summary.total_wrong * 10)}%` }}
                />
                <small>Wrong</small>
              </div>
            </div>
            <div className="weak-topics">
              <div className="panel-heading compact">
                <h3>Weak Topics</h3>
                <span>{dashboard.weak_topics.length}</span>
              </div>
              {dashboard.weak_topics.length === 0 ? (
                <p className="muted">No weak chapters yet. Start a quiz to generate progress data.</p>
              ) : (
                dashboard.weak_topics.map((topic) => (
                  <div className="topic-row" key={topic.chapter}>
                    <span>{topic.chapter}</span>
                    <strong>{Math.round(topic.accuracy * 100)}%</strong>
                  </div>
                ))
              )}
            </div>
          </section>

          <section id="doc-quiz" className="panel">
            <div className="panel-heading">
              <h2>Quiz based on document</h2>
              <span>{dashboard.chapter_count} chapters</span>
            </div>
            <p className="section-lead">Practice chapter-wise and improve weak areas quickly.</p>
            <div className="chapter-list">
              {dashboard.chapters.length === 0 ? (
                <p className="muted">Process a PDF to generate chapter cards and quizzes.</p>
              ) : (
                dashboard.chapters.map((chapter, index) => (
                  <button
                    key={chapter.index}
                    className={index === activeChapter ? "chapter-item active" : "chapter-item"}
                    onClick={() => {
                      setActiveChapter(index);
                      setQuizResult(null);
                    }}
                    type="button"
                  >
                    <span>{chapter.title}</span>
                    <small>{formatDifficultyLabel(chapter.difficulty)}</small>
                  </button>
                ))
              )}
            </div>
            {currentChapter ? (
              <>
                <div className="quiz-progress">
                  <div className="panel-heading compact">
                    <h3>Quiz Progress</h3>
                    <span>
                      {answeredCount}/{questionCount} answered
                    </span>
                  </div>
                  <div className="progress-track">
                    <div className="progress-fill" style={{ width: `${completionPercent}%` }} />
                  </div>
                </div>
                <div className="quiz-block">
                  {currentChapter.quiz.map((questionItem, questionIndex) => (
                    <div className="question-card" key={questionItem.question}>
                      <p>{questionItem.question}</p>
                      <div className="options-grid">
                        {questionItem.options.map((option) => {
                          const checked =
                            answersByChapter[currentChapter.index]?.[questionIndex] === option;

                          return (
                            <label
                              className={checked ? "option-pill checked" : "option-pill"}
                              key={option}
                            >
                              <input
                                type="radio"
                                name={`chapter-${currentChapter.index}-question-${questionIndex}`}
                                checked={checked}
                                onChange={() =>
                                  updateAnswer(currentChapter.index, questionIndex, option)
                                }
                              />
                              <span>{option}</span>
                            </label>
                          );
                        })}
                      </div>
                    </div>
                  ))}
                  <button
                    className="submit-quiz"
                    onClick={handleQuizSubmit}
                    disabled={submitting || questionCount === 0}
                  >
                    {submitting ? "Evaluating..." : "Submit Quiz"}
                  </button>
                  {quizResult ? (
                    <div className="result-card">
                      <h3>{quizResult.percentage}% score</h3>
                      <p>Difficulty now: {quizResult.difficulty}</p>
                      {quizResult.results.map((result) => (
                        <div className="result-row" key={result.question}>
                          <span>{result.question}</span>
                          <strong>{result.is_correct ? "Correct" : `Correct: ${result.correct}`}</strong>
                        </div>
                      ))}
                    </div>
                  ) : null}
                </div>
              </>
            ) : null}
          </section>

          <section id="doc-progress" className="panel">
            <div className="panel-heading">
              <h2>Your Progress / Result</h2>
              <span>{accuracyPercent}%</span>
            </div>
            <p className="section-lead">Track understanding and ask targeted follow-up questions.</p>
            <article className="chapter-content">
              {currentChapter
                ? currentChapter.content
                : "No chapter selected yet. Upload and process a PDF to start your learning path."}
            </article>
            <div className="qa-panel">
              <div className="panel-heading compact">
                <h3>Ask from document</h3>
                <span className={dashboard.rag_ready ? "ready-dot" : "idle-dot"}>
                  {dashboard.rag_ready ? "Ready" : "Waiting"}
                </span>
              </div>
              <form className="question-form" onSubmit={handleAsk}>
                <label className="sr-only" htmlFor="question-box">
                  Ask a question
                </label>
                <textarea
                  id="question-box"
                  value={question}
                  onChange={(event) => setQuestion(event.target.value)}
                  placeholder="Ask anything from the processed PDF..."
                />
                <button
                  type="submit"
                  disabled={asking || !dashboard.rag_ready || !question.trim()}
                  title={
                    !dashboard.rag_ready
                      ? "Upload and process PDFs first."
                      : "Ask a question from your uploaded material."
                  }
                >
                  {asking ? "Thinking..." : "Ask AI"}
                </button>
              </form>
              <div className="answer-box">
                {answer || "Your retrieved answer will appear here after the document is processed."}
              </div>
            </div>
          </section>
        </>
      ) : null}

      {activePage === "profile" ? (
        <section className="panel profile-section">
          <header className="panel-heading">
            <h2>Sign In</h2>
            <p className="section-lead">Enter your credentials to access personalized learning, progress tracking, and saved quizzes.</p>
          </header>
          <form className="sign-in-form" onSubmit={(e) => { e.preventDefault(); /* handle sign in */ }}>
            <label className="input-group">
              <span>Email</span>
              <input type="email" name="email" required placeholder="you@example.com" />
            </label>
            <label className="input-group">
              <span>Password</span>
              <input type="password" name="password" required placeholder="Enter your password" />
            </label>
            <button type="submit" className="skeuomorph-button">Sign In</button>
            <p className="form-note">Need an account? Contact your administrator or select the signup option when available.</p>
          </form>
        </section>
      ) : null}

      {activePage === "signup" ? (
        <section className="panel profile-section">
          <header className="panel-heading">
            <h2>Sign Up</h2>
            <p className="section-lead">Create a new account to save progress, quizzes, and personalized recommendations.</p>
          </header>
          <form className="sign-in-form" onSubmit={(e) => { e.preventDefault(); /* handle sign up */ }}>
            <label className="input-group">
              <span>Name</span>
              <input type="text" name="name" required placeholder="Your full name" />
            </label>
            <label className="input-group">
              <span>Email</span>
              <input type="email" name="email" required placeholder="you@example.com" />
            </label>
            <label className="input-group">
              <span>Password</span>
              <input type="password" name="password" required placeholder="Create a strong password" />
            </label>
            <button type="submit" className="skeuomorph-button">Create Account</button>
            <p className="form-note">Already registered? Switch to Sign In to access your account.</p>
          </form>
        </section>
      ) : null}

      {activePage === "topic-explore" ? (
        <>
          <SubNav items={topicSections} />




          <section id="topic-input" className="panel">
            <div className="panel-heading">
              <h2>Enter topic name</h2>
            </div>
            <p className="section-lead">Start with any topic and fetch learning resources instantly.</p>
            <form className="question-form" onSubmit={handleTopicSearch}>
              <textarea
                value={topicQuery}
                onChange={(event) => setTopicQuery(event.target.value)}
                placeholder="e.g. JavaScript closures, data structures, digital marketing"
              />
              <button type="submit" disabled={searchingTopic || !topicQuery.trim()}>
                {searchingTopic ? "Searching..." : "Explore Topic"}
              </button>
            </form>
          </section>

          <section id="topic-summary" className="panel">
            <div className="panel-heading">
              <h2>Quick Summary</h2>
              <span>{loadingTopicContent ? "Loading source..." : "Ready"}</span>
            </div>
            <p className="section-lead">AI-generated explanation from your selected source.</p>
            <div className="answer-box">
              {topicSummary || "Select and load a resource to get an AI summary for the topic."}
            </div>
            <div className="insight-strip">
              <span>Insights generated</span>
              <strong>{topicSummary ? "1 active summary" : "No summary yet"}</strong>
            </div>
          </section>

          <section id="topic-courses" className="panel">
            <div className="panel-heading">
              <h2>Recommended Courses</h2>
              <span>{topicData.courses.length}</span>
            </div>
            <p className="section-lead">Curated course links related to your topic.</p>
            <div className="resource-list">
              {topicData.courses.length === 0 ? (
                <p className="muted">No course recommendations yet. Search a topic first.</p>
              ) : (
                topicData.courses.map((url) => (
                  <button
                    className="resource-item"
                    type="button"
                    onClick={() => loadTopicContent(url)}
                    key={url}
                  >
                    {url}
                  </button>
                ))
              )}
            </div>
          </section>

          <section id="topic-sites" className="panel">
            <div className="panel-heading">
              <h2>Recommended Website and YouTube</h2>
              <span>{websiteLinks.length + youtubeLinks.length}</span>
            </div>
            <p className="section-lead">Choose a source to generate summary and contextual Q&A.</p>
            <h3>Websites</h3>
            <div className="resource-list">
              {websiteLinks.length === 0 ? (
                <p className="muted">No website links yet.</p>
              ) : (
                websiteLinks.map((url) => (
                  <button
                    className={selectedTopicUrl === url ? "resource-item active" : "resource-item"}
                    type="button"
                    onClick={() => loadTopicContent(url)}
                    key={url}
                  >
                    {url}
                  </button>
                ))
              )}
            </div>
            <h3>YouTube</h3>
            <div className="resource-list">
              {youtubeLinks.length === 0 ? (
                <p className="muted">No YouTube links yet.</p>
              ) : (
                youtubeLinks.map((url) => (
                  <button
                    className={selectedTopicUrl === url ? "resource-item active" : "resource-item"}
                    type="button"
                    onClick={() => loadTopicContent(url)}
                    key={url}
                  >
                    {url}
                  </button>
                ))
              )}
            </div>
          </section>

          <section id="topic-chat" className="panel">
            <div className="panel-heading">
              <h2>Ask Question</h2>
            </div>
            <p className="section-lead">Ask follow-up questions grounded in selected topic content.</p>
            <form className="question-form" onSubmit={handleTopicQuestion}>
              <textarea
                value={topicQuestion}
                onChange={(event) => setTopicQuestion(event.target.value)}
                placeholder="Ask follow-up question from the selected topic source..."
              />
              <button type="submit" disabled={askingTopic || !topicQuestion.trim()}>
                {askingTopic ? "Thinking..." : "Ask Topic AI"}
              </button>
            </form>
            <div className="answer-box">
              {topicAnswer || "Your topic-specific answer will appear here."}
            </div>
          </section>
        </>
      ) : null}

      <StatusBanner message={error} kind="error" />
      <StatusBanner message={loading ? "Loading dashboard..." : ""} />
      {!pages.includes(activePage) ? (
        <div className="panel">
          <p>Invalid page selected.</p>
          <button
            type="button"
            className="submit-quiz"
            onClick={() => setActivePage("home")}
            style={{ marginTop: "12px" }}
          >
            Go Home
          </button>
        </div>
      ) : null}
      <footer className="app-footer">
        <span>Edu-cap.ai</span>
        <small>React + FastAPI + Streamlit legacy mode</small>
      </footer>
    </div>
  );
}

export default App;
