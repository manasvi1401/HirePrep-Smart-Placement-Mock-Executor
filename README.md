HirePrep-Smart-Placement-Mock-Executor
An AI platform for placement mock, featuring ATS resume parsing, coding, aptitude tests and voice-based technical, HR & GD rounds.

HirePrep AI is an advanced, AI-powered mock interview and technical assessment platform designed to help candidates prepare for software engineering roles. Built using Streamlit and powered by Google's Gemini 2.5 Flash model, the platform provides an interactive, end-to-end simulation of real-world hiring processes.

🌟 Key Features 📄 Resume Analyzer (resume_analyzer.py): Evaluates candidate resumes against job descriptions, identifying strengths, keyword gaps, and actionable improvement tips.

💻 Algorithm Design Sandbox (code_evaluator.py):

Generates custom LeetCode-style coding challenges tailored to specific topics (Arrays, Dynamic Programming, Graphs, etc.), difficulty levels, and target companies.

Provides a local code execution sandbox for Python and a multi-language code editor (Python, C, C++, Java).

Performs automated AI evaluation for code correctness, architecture, runtime/memory analysis, and Big-O complexity scoring.

🎙️ Technical & HR Interviewers (tech_interviewer.py, hr_interviewer.py): Conducts dynamic, context-aware conversational mock interviews to test both deep technical foundations and behavioral/situational readiness.

📊 Aptitude Module (aptitude.py): Tests quantitative, logical, and verbal reasoning skills with dynamic question generation and instant evaluation.

🛠️ Tech Stack Frontend & UI: Streamlit

AI Backend: Google GenAI SDK (gemini-2.5-flash)

Language: Python 3.9+
