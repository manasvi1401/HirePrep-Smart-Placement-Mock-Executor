import streamlit as st
import PyPDF2
import pandas as pd
import time
import os
import google.generativeai as genai

# Custom Visualizations
from visual import create_skill_radar

# Backend Modules
from resume_analyzer import analyze_resume, extract_text_from_file, resume_chat_response
from code_evaluator import evaluate_code, generate_leetcode_problem, run_local_code
from tech_interviewer import tech_chat_response, evaluate_tech_transcript
from hr_interviewer import hr_chat_response, evaluate_hr_transcript
from aptitude_generator import generate_aptitude_test
from gd_interviewer import get_gd_topic, gd_chat_response, evaluate_gd_transcript
import database

# Audio Handling
from audio_recorder_streamlit import audio_recorder
from speech_handler import transcribe_audio, generate_ai_audio

# ==========================================
# 1. PAGE SETUP & CSS
# ==========================================
st.set_page_config(
    page_title="HirePrep | AI Mock Executor", 
    page_icon="⚡", 
    layout="wide", 
    initial_sidebar_state="expanded"
)

database.init_db()

def load_css(file_name="style.css"):
    try:
        with open(file_name) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        pass

load_css()

st.markdown('<h1 class="main-title">HirePrep AI</h1>', unsafe_allow_html=True)
st.markdown('<p style="text-align: center; color: #94A3B8; margin-bottom: 2rem;">Smart Mock Placement Executor.</p>', unsafe_allow_html=True)

# ==========================================
# 2. GLOBAL SESSION STATES
# ==========================================
if 'user_id' not in st.session_state:
    st.session_state.user_id = None
    st.session_state.username = None

if 'scores' not in st.session_state:
    st.session_state.scores = {
        'ATS Match': 0, 
        'Coding': 0, 
        'Technical Interview': 0, 
        'HR Interview': 0, 
        'Group Discussion': 0, 
        'Aptitude': 0
    }

# ==========================================
# 3. SIDEBAR CONFIG & AUTHENTICATION
# ==========================================
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/2103/2103259.png", width=60)
    
    # --- API KEY INPUT ---
    st.header("⚙️ System Config")
    api_key_input = st.text_input("Gemini API Key", type="password", help="Enter your Google AI Studio API key here.")
    
    if api_key_input:
        # Configure Gemini globally for the entire app session
        genai.configure(api_key=api_key_input)
        st.success("API Key activated!", icon="✅")
    else:
        st.warning("Please enter your Gemini API Key to unlock AI features.")
        st.stop() # Stops the rest of the app from running without a key
        
    st.divider()
    
    # --- USER PORTAL ---
    st.header("🔐 User Portal")
    if st.session_state.user_id is None:
        auth_mode = st.radio("Choose Action", ["Login", "Sign Up"], horizontal=True)
        auth_username = st.text_input("Username")
        auth_password = st.text_input("Password", type="password")
        
        if st.button("Authenticate", use_container_width=True, type="primary"):
            if auth_mode == "Sign Up":
                if database.create_user(auth_username, auth_password):
                    st.success("Account created! Please log in.")
                else:
                    st.error("Username already exists.")
            else:
                user_id = database.authenticate_user(auth_username, auth_password)
                if user_id:
                    st.session_state.user_id = user_id
                    st.session_state.username = auth_username
                    st.toast(f"Welcome back, {auth_username}! 👋")
                    st.rerun() 
                else:
                    st.error("Invalid credentials.")
    else:
        st.success(f"Active Session: **{st.session_state.username}**")
        if st.button("Secure Logout", use_container_width=True):
            st.session_state.user_id = None
            st.session_state.username = None
            st.rerun()

# ==========================================
# 4. TAB NAVIGATION
# ==========================================
tab_ats, tab_code, tab_tech, tab_hr, tab_apt, tab_gd, tab_report = st.tabs([
    "📄 Resume (ATS)", 
    "💻 Coding Sandbox", 
    "⚙️ Tech Interview", 
    "🎤 HR Manager", 
    "🧠 Aptitude", 
    "🗣️ GD", 
    "📊 Final Report"
])

# ==========================================
# TAB 1: RESUME ANALYZER
# ==========================================
with tab_ats:
    st.markdown('<h2 style="color:#E2E8F0; font-size:1.5rem;">Semantic ATS Engine & AI Coach</h2>', unsafe_allow_html=True)
    
    if "resume_chat_history" not in st.session_state:
        st.session_state.resume_chat_history = []
    if "parsed_resume_text" not in st.session_state:
        st.session_state.parsed_resume_text = ""
    if "parsed_jd_text" not in st.session_state:
        st.session_state.parsed_jd_text = ""
    if "ats_evaluation" not in st.session_state:
        st.session_state.ats_evaluation = None

    with st.container(border=True):
        col1, col2 = st.columns(2, gap="large")
        
        with col1:
            uploaded_file = st.file_uploader("Upload Profile (PDF/Word)", type=["pdf", "docx", "doc"])
            jd_file = st.file_uploader("Upload Job Description (PDF/Word)", type=["pdf", "docx", "doc"])
        with col2:
            job_description = st.text_area("Or Paste Job Description:", height=150, placeholder="Paste the job requirements here...")
        
        if st.button("Run ATS Analysis Pipeline", type="primary"):
            jd_text = ""
            if jd_file:
                jd_text = extract_text_from_file(jd_file)
            elif job_description:
                jd_text = job_description

            if uploaded_file and jd_text:
                with st.spinner("Extracting semantic tokens and matching context..."):
                    resume_text = extract_text_from_file(uploaded_file)
                    st.session_state.parsed_resume_text = resume_text
                    st.session_state.parsed_jd_text = jd_text
                    
                    evaluation = analyze_resume(resume_text, jd_text)
                    if "error" not in evaluation:
                        st.session_state.ats_evaluation = evaluation
                        st.session_state.scores['ATS Match'] = evaluation.get('ats_score', 0)
                        st.balloons()
                    else:
                        st.error(f"⚠️ ATS Engine Error: {evaluation['error']}")
            else:
                st.warning("Please upload a resume and provide a job description.")

    if st.session_state.ats_evaluation:
        eval_data = st.session_state.ats_evaluation
        
        st.markdown("---")
        st.success(f"### 🎯 ATS Match Score: {eval_data.get('ats_score', 0)}%")
        st.progress(eval_data.get('ats_score', 0) / 100)
        
        st.markdown("#### 📋 Executive Summary")
        st.info(eval_data.get('improvement_roadmap', 'No roadmap provided.'))
        
        col_res1, col_res2 = st.columns(2)
        
        with col_res1:
            with st.container(border=True):
                st.markdown("#### ✅ Matched Skills")
                for skill in eval_data.get('matched_skills', []):
                    st.markdown(f"- {skill}")
            
            with st.container(border=True):
                st.markdown("#### 💡 Recommended to Learn")
                for skill in eval_data.get('recommended_skills_to_learn', []):
                    st.markdown(f"- {skill}")
                    
        with col_res2:
            with st.container(border=True):
                st.markdown("#### ❌ Missing Skills")
                for skill in eval_data.get('missing_skills', []):
                    st.markdown(f"- {skill}")
                    
            with st.container(border=True):
                st.markdown("#### 🚩 Potential Red Flags")
                flags = eval_data.get('red_flags', [])
                if not flags or flags == ['None']:
                    st.markdown("- None detected! Looks clean.")
                else:
                    for flag in flags:
                        st.markdown(f"- {flag}")

        with st.container(border=True):
            st.markdown("#### 📝 Formatting & Project Suggestions")
            for tip in eval_data.get('resume_formatting_tips', []):
                st.markdown(f"- **Formatting:** {tip}")
            for proj in eval_data.get('project_suggestions', []):
                st.markdown(f"- **Project Idea:** {proj}")

        st.markdown("---")
        st.markdown("### 💬 Chat with your AI Resume Coach")
        st.caption("Ask specific questions like 'How can I reword my first project to sound more impactful?' or 'What Udemy course should I take for the missing skills?'")
        
        for message in st.session_state.resume_chat_history:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
        
        if prompt := st.chat_input("Ask your AI Resume Coach a question..."):
            st.session_state.resume_chat_history.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
            
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    response = resume_chat_response(
                        st.session_state.parsed_resume_text,
                        st.session_state.parsed_jd_text,
                        st.session_state.resume_chat_history
                    )
                    st.markdown(response)
            
            st.session_state.resume_chat_history.append({"role": "assistant", "content": response})

# ==========================================
# TAB 2: CODING ASSESSMENT
# ==========================================
with tab_code:
    st.markdown('<h2 style="color:#E2E8F0; font-size:1.5rem;">Algorithm Design Sandbox</h2>', unsafe_allow_html=True)
    with st.container(border=True):
        col_top, col_comp, col_diff = st.columns([2, 2, 1])
        
        with col_top:
            expanded_topics = [
                "Arrays & Hashing", "Two Pointers", "Sliding Window", 
                "Dynamic Programming", "Trees", "Graphs", "Sorting & Searching"
            ]
            topic = st.selectbox("Algorithmic Topic Focus:", expanded_topics)
            
        with col_comp:
            comp_code = st.text_input("Target Company (Optional):", placeholder="e.g., Microsoft")
            
        with col_diff:
            difficulty = st.selectbox("Complexity Level:", ["Easy", "Medium", "Hard"])
            
        if st.button("Generate Challenge", use_container_width=True, type="primary"):
            with st.spinner("Compiling sandbox environment..."):
                topic_query = f"{topic} (Target Company Theme: {comp_code})" if comp_code else topic
                st.session_state.current_problem = generate_leetcode_problem(topic_query, difficulty)
                st.session_state.code_submitted = False
                st.session_state.pop('eval_results', None)  # Clear old results on new challenge
                st.session_state.coding_start_time = time.time()
                st.rerun()

    if 'current_problem' in st.session_state and "error" not in st.session_state.current_problem:
        prob = st.session_state.current_problem
        
        with st.container(border=True):
            st.info(f"### {prob.get('title', 'Coding Problem')}\n\n**Description:** {prob.get('problem_statement', '')}")
            
            lang_choice = st.selectbox("Select Language:", ["Python", "C", "C++", "Java"])
            candidate_code = st.text_area(f"Code Editor ({lang_choice}):", height=300, value=st.session_state.get('current_code', ''))
            
            col_run, col_eval = st.columns(2)
            with col_run:
                if st.button("Run Code Locally", use_container_width=True):
                    if candidate_code:
                        with st.spinner(f"Executing {lang_choice}..."):
                            output = run_local_code(candidate_code, lang_choice)
                            st.subheader("Console Output:")
                            st.code(output if output else "Executed successfully (no output).")
                            
            with col_eval:
                if st.button("Submit Code & Evaluate Architecture", type="primary", use_container_width=True):
                    if candidate_code:
                        with st.spinner("Running test cases and analyzing Big-O complexity..."):
                            problem_context = prob.get('problem_statement', '')
                            results = evaluate_code(problem_context, candidate_code, language=lang_choice)
                            
                            if "error" not in results:
                                st.session_state.scores['Coding'] = results.get('score', 0)
                                st.session_state.eval_results = results  # Persist in session state
                                st.session_state.code_submitted = True
                                st.session_state.current_code = candidate_code
                                st.rerun()
                            else:
                                st.error(f"Execution Error: {results['error']}")

        # Display persistent feedback if evaluation results exist in session state
        if st.session_state.get('code_submitted') and 'eval_results' in st.session_state:
            with st.container(border=True):
                results = st.session_state.eval_results
                st.success(f"**Score:** {results.get('score', 0)}/100")
                
                with st.expander("Runtime & Memory Analysis", expanded=True):
                    st.json(results)

# ==========================================
# TAB 3: TECHNICAL INTERVIEW
# ==========================================
with tab_tech:
    st.markdown('<h2 style="color:#E2E8F0; font-size:1.5rem;">CS Fundamentals Voice Panel</h2>', unsafe_allow_html=True)
    
    if 'cs_chat_active' not in st.session_state:
        st.session_state.cs_chat_active = False
    if 'cs_chat_history' not in st.session_state:
        st.session_state.cs_chat_history = []
    if 'cs_eval_results' not in st.session_state:
        st.session_state.cs_eval_results = None

    if st.session_state.cs_eval_results:
        with st.container(border=True):
            st.success(f"Final Technical Score: **{st.session_state.cs_eval_results.get('score', 0)}/100**")
            st.json(st.session_state.cs_eval_results)
            if st.button("🚀 Start Another Technical Interview", type="primary"):
                st.session_state.cs_eval_results = None
                st.session_state.cs_chat_history = []
                st.rerun()

    elif not st.session_state.cs_chat_active:
        with st.container(border=True):
            col_role, col_comp, col_diff = st.columns([2, 2, 1])
            with col_role:
                role = st.text_input("Target Position Title:", "AI & Backend Engineer", key="cs_chat_role")
            with col_comp:
                target_company_cs = st.text_input("Target Company:", "Google", key="cs_comp")
            with col_diff:
                cs_difficulty = st.selectbox("Strictness:", ["Easy", "Medium", "Hard"], key="cs_diff")
            
            resume_file_cs = st.file_uploader("Upload Resume (Optional Context):", type=["pdf"], key="res_upload_cs")
            resume_text_cs = ""
            if resume_file_cs:
                pdf_reader = PyPDF2.PdfReader(resume_file_cs)
                resume_text_cs = "".join([page.extract_text() for page in pdf_reader.pages])

            if st.button("Initialize Interview Panel", type="primary"):
                company_context = f" at {target_company_cs}" if target_company_cs else ""
                st.session_state.cs_target_role = f"{cs_difficulty} Level {role}{company_context}"
                st.session_state.cs_chat_history = []
                
                with st.spinner("Connecting to Principal Engineer..."):
                    first_q = tech_chat_response(st.session_state.cs_target_role, [], resume_text_cs)
                    st.session_state.cs_chat_history.append({"role": "assistant", "content": first_q})
                    st.session_state.cs_chat_active = True
                    audio_file_path_cs = generate_ai_audio(first_q)
                    st.session_state.latest_cs_audio = audio_file_path_cs
                    st.rerun()
    else:
        with st.container(border=True):
            for msg in st.session_state.cs_chat_history:
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])
            
            st.write("")
            col_text, col_voice = st.columns([4, 1])
            with col_text:
                dynamic_cs_key = f"cs_text_{len(st.session_state.cs_chat_history)}"
                user_text_answer_cs = st.text_input("Type your technical response:", key=dynamic_cs_key)
                submit_text_cs = st.button("Send Text", key=f"cs_btn_{len(st.session_state.cs_chat_history)}")
            with col_voice:
                st.write("Voice Input:")
                audio_bytes_cs = audio_recorder(text="", icon_size="2x", key=f"cs_audio_{len(st.session_state.cs_chat_history)}")
        
        final_answer_cs = None
        if submit_text_cs and user_text_answer_cs:
            final_answer_cs = user_text_answer_cs
        elif audio_bytes_cs:
            with st.spinner("Processing audio..."):
                transcribed_text_cs = transcribe_audio(audio_bytes_cs)
                if not transcribed_text_cs.startswith("error:"):
                    final_answer_cs = transcribed_text_cs
                    st.toast("Audio captured successfully!")
                else:
                    st.error(transcribed_text_cs)

        if final_answer_cs:
            st.session_state.cs_chat_history.append({"role": "user", "content": final_answer_cs})
            with st.spinner("Interviewer is evaluating..."):
                ai_reply_cs = tech_chat_response(st.session_state.cs_target_role, st.session_state.cs_chat_history)
                st.session_state.cs_chat_history.append({"role": "assistant", "content": ai_reply_cs})
            
            audio_file_path_cs = generate_ai_audio(ai_reply_cs)
            st.session_state.latest_cs_audio = audio_file_path_cs
            st.rerun()
            
        if 'latest_cs_audio' in st.session_state and st.session_state.latest_cs_audio:
            st.audio(st.session_state.latest_cs_audio, format="audio/mp3", autoplay=True)
            st.session_state.latest_cs_audio = None
                    
        st.markdown("---")
        if st.button("Terminate Session & Evaluate", type="primary", key="cs_end_btn"):
            with st.spinner("Analyzing transcript for technical accuracy..."):
                results = evaluate_tech_transcript(st.session_state.cs_chat_history)
                st.session_state.scores['Technical Interview'] = results.get('score', 0)
                st.session_state.cs_eval_results = results 
                st.session_state.cs_chat_active = False 
                st.rerun()                                                                                                                                                           

# ==========================================
# TAB 4: HR BEHAVIORAL INTERVIEW
# ==========================================
with tab_hr:
    st.markdown('<h2 style="color:#E2E8F0; font-size:1.5rem;">Behavioral Dynamics & Soft Skills 🎤</h2>', unsafe_allow_html=True)
    
    if 'hr_chat_active' not in st.session_state:
        st.session_state.hr_chat_active = False
    if 'hr_chat_history' not in st.session_state:
        st.session_state.hr_chat_history = []
    if 'hr_eval_results' not in st.session_state:
        st.session_state.hr_eval_results = None

    if st.session_state.hr_eval_results:
        with st.container(border=True):
            st.success(f"Final HR Score: **{st.session_state.hr_eval_results.get('score', 0)}/100**")
            st.json(st.session_state.hr_eval_results)
            if st.button("🚀 Start Another HR Interview", type="primary"):
                st.session_state.hr_eval_results = None
                st.session_state.hr_chat_history = []
                st.rerun()

    elif not st.session_state.hr_chat_active:
        with st.container(border=True):
            col_role, col_comp, col_diff = st.columns([2, 2, 1])
            with col_role:
                target_role_hr = st.text_input("Role Context:", "AI & Backend Engineer", key="hr_chat_role")
            with col_comp:
                target_company_hr = st.text_input("Target Company:", "Amazon", key="hr_comp")
            with col_diff:
                hr_difficulty = st.selectbox("Strictness:", ["Easy", "Medium", "Hard"], key="hr_diff")
                
            resume_file_hr = st.file_uploader("Upload Resume (Optional Context):", type=["pdf"], key="res_upload_hr")
            resume_text_hr = ""
            if resume_file_hr:
                pdf_reader = PyPDF2.PdfReader(resume_file_hr)
                resume_text_hr = "".join([page.extract_text() for page in pdf_reader.pages])

            if st.button("Start HR Dialogue", type="primary"):
                company_context = f" at {target_company_hr}" if target_company_hr else ""
                st.session_state.hr_target_role = f"{hr_difficulty} Level {target_role_hr}{company_context}"
                st.session_state.hr_chat_history = []
                
                with st.spinner(f"HR Manager is joining..."):
                    first_q = hr_chat_response(st.session_state.hr_target_role, [], resume_text_hr)
                    st.session_state.hr_chat_history.append({"role": "assistant", "content": first_q})
                    st.session_state.hr_chat_active = True
                    audio_file_path = generate_ai_audio(first_q)
                    st.session_state.latest_ai_audio = audio_file_path
                    st.rerun()
    else:
        with st.container(border=True):
            for msg in st.session_state.hr_chat_history:
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])
            
            st.write("")
            col_text, col_voice = st.columns([4, 1])
            with col_text:
                dynamic_hr_key = f"hr_text_{len(st.session_state.hr_chat_history)}"
                user_text_answer = st.text_input("Type your response (Use STAR method):", key=dynamic_hr_key)
                submit_text = st.button("Send Text", key=f"hr_btn_{len(st.session_state.hr_chat_history)}")
            with col_voice:
                st.write("Voice Input:")
                audio_bytes = audio_recorder(text="", icon_size="2x", key=f"hr_audio_{len(st.session_state.hr_chat_history)}")
        
        final_answer = None
        if submit_text and user_text_answer:
            final_answer = user_text_answer
        elif audio_bytes:
            with st.spinner("Processing audio..."):
                transcribed_text = transcribe_audio(audio_bytes)
                if not transcribed_text.startswith("error:"):
                    final_answer = transcribed_text
                    st.toast("Audio captured successfully!")
                else:
                    st.error(transcribed_text)

        if final_answer:
            st.session_state.hr_chat_history.append({"role": "user", "content": final_answer})
            with st.spinner("HR Manager is writing notes..."):
                ai_reply = hr_chat_response(st.session_state.hr_target_role, st.session_state.hr_chat_history)
                st.session_state.hr_chat_history.append({"role": "assistant", "content": ai_reply})
                
            audio_file_path = generate_ai_audio(ai_reply)
            st.session_state.latest_ai_audio = audio_file_path
            st.rerun()
            
        if 'latest_ai_audio' in st.session_state and st.session_state.latest_ai_audio:
            st.audio(st.session_state.latest_ai_audio, format="audio/mp3", autoplay=True)
            st.session_state.latest_ai_audio = None
                    
        st.markdown("---")
        if st.button("Conclude Interview & Evaluate", type="primary"):
            with st.spinner("Scoring STAR methodology and communication..."):
                results = evaluate_hr_transcript(st.session_state.hr_chat_history)
                st.session_state.scores['HR Interview'] = results.get('score', 0)
                st.session_state.hr_eval_results = results 
                st.session_state.hr_chat_active = False 
                st.rerun()

# ==========================================
# TAB 5: APTITUDE ASSESSMENT
# ==========================================
with tab_apt:
    st.markdown('<h2 style="color:#E2E8F0; font-size:1.5rem;">Continuous Aptitude Assessment 🧠</h2>', unsafe_allow_html=True)
    
    if 'apt_state' not in st.session_state:
        st.session_state.apt_state = {
            'Reasoning': {'q': None, 'submitted': False, 'correct': 0, 'total': 0, 'diff': 'Easy', 'finished': False},
            'Quant': {'q': None, 'submitted': False, 'correct': 0, 'total': 0, 'diff': 'Easy', 'finished': False}
        }
        
    apt_tab1, apt_tab2 = st.tabs(["🧩 Logical Reasoning", "📊 Quantitative Aptitude"])
    
    partitions = [
        ("Logical Reasoning", apt_tab1, "Reasoning"),
        ("Quantitative Aptitude", apt_tab2, "Quant")
    ]
    
    for full_name, sub_tab, short_name in partitions:
        with sub_tab:
            state = st.session_state.apt_state[short_name]
            
            with st.container(border=True):
                col_diff, col_score = st.columns([3, 1])
                with col_diff:
                    new_diff = st.selectbox(
                        "Difficulty Level:", ["Easy", "Medium", "Hard"], 
                        index=["Easy", "Medium", "Hard"].index(state['diff']), 
                        key=f"diff_{short_name}"
                    )
                    if new_diff != state['diff']:
                        state['diff'] = new_diff
                with col_score:
                    st.metric("Running Score", f"{state['correct']} / {state['total']}")
            
            if state.get('finished'):
                st.success(f"🏁 You have concluded the {full_name} section with a score of {state['correct']}/{state['total']}.")
                if st.button("Restart Section", key=f"restart_{short_name}"):
                    state['finished'] = False
                    state['correct'] = 0
                    state['total'] = 0
                    state['q'] = None
                    st.rerun()
            else:
                if state['q'] is None:
                    if st.button(f"Generate First {short_name} Question", key=f"start_{short_name}", type="primary"):
                        with st.spinner("Compiling challenge..."):
                            q_data = generate_aptitude_test(full_name, state['diff'], 1) 
                            if isinstance(q_data, list) and len(q_data) > 0:
                                state['q'] = q_data[0]
                                state['submitted'] = False
                                st.rerun()
                            else:
                                st.error(f"⚠️ AI Generation Failed. Please click Generate again.")
                else:
                    with st.container(border=True):
                        st.markdown(f"**Question:** {state['q']['question']}")
                        ans_key = f"ans_{short_name}_{state['total']}"
                        user_ans = st.radio("Select your answer:", state['q']['options'], key=ans_key, index=None)
                        
                        if not state['submitted']:
                            if st.button("Submit Answer", key=f"sub_{short_name}", type="primary"):
                                if user_ans:
                                    state['submitted'] = True
                                    state['total'] += 1
                                    
                                    if user_ans == state['q']['correct_answer']:
                                        state['correct'] += 1
                                        st.session_state.apt_state[short_name]['last_result'] = "Correct"
                                    else:
                                        st.session_state.apt_state[short_name]['last_result'] = "Incorrect"
                                        
                                    tot_apt = st.session_state.apt_state['Reasoning']['total'] + st.session_state.apt_state['Quant']['total']
                                    corr_apt = st.session_state.apt_state['Reasoning']['correct'] + st.session_state.apt_state['Quant']['correct']
                                    st.session_state.scores['Aptitude'] = int((corr_apt / tot_apt) * 100) if tot_apt > 0 else 0
                                    st.rerun()
                                else:
                                    st.warning("Please select an option before submitting.")
                        else:
                            if state.get('last_result') == "Correct":
                                st.success(f"✅ Correct! The answer is **{state['q']['correct_answer']}**.")
                            else:
                                st.error(f"❌ Incorrect. The correct answer was: **{state['q']['correct_answer']}**.")
                                
                            col_next, col_finish = st.columns(2)
                            with col_next:
                                if st.button("Generate Next Question ⏭️", key=f"next_{short_name}", type="primary", use_container_width=True):
                                    with st.spinner("Fetching next challenge..."):
                                        q_data = generate_aptitude_test(full_name, state['diff'], 1)
                                        if isinstance(q_data, list) and len(q_data) > 0:
                                            state['q'] = q_data[0]
                                            state['submitted'] = False
                                            st.rerun()
                                        else:
                                            st.error("⚠️ AI Generation Failed. Please click Generate Next Question again.")
                            with col_finish:
                                if st.button("Finish Section 🏁", key=f"finish_{short_name}", use_container_width=True):
                                    state['finished'] = True
                                    st.rerun()

# ==========================================
# TAB 6: GROUP DISCUSSION
# ==========================================
with tab_gd:
    st.markdown('<h2 style="color:#E2E8F0; font-size:1.5rem;">Virtual Group Discussion 🗣️</h2>', unsafe_allow_html=True)
    
    if 'gd_active' not in st.session_state:
        st.session_state.gd_active = False
    if 'gd_history' not in st.session_state:
        st.session_state.gd_history = []
    if 'gd_topic' not in st.session_state:
        st.session_state.gd_topic = ""
    if 'gd_eval_results' not in st.session_state:
        st.session_state.gd_eval_results = None

    if st.session_state.gd_eval_results:
        with st.container(border=True):
            st.success(f"Final GD Score: **{st.session_state.gd_eval_results.get('score', 0)}/100**")
            st.json(st.session_state.gd_eval_results)
            if st.button("🚀 Start Another Group Discussion", type="primary"):
                st.session_state.gd_eval_results = None
                st.session_state.gd_history = []
                st.rerun()

    elif not st.session_state.gd_active:
        with st.container(border=True):
            st.markdown("Join a live panel with AI candidates and a Moderator.")
            col_comp, col_diff = st.columns([2, 1])
            
            with col_comp:
                target_company_gd = st.text_input("Target Company Context (Optional):", "Deloitte", key="gd_comp")
            with col_diff:
                gd_difficulty = st.selectbox("Debate Complexity:", ["Easy", "Medium", "Hard"], key="gd_diff")
            
            if st.button("Enter Group Discussion Room", type="primary", use_container_width=True):
                raw_topic = get_gd_topic()
                company_context = f", Company: {target_company_gd}" if target_company_gd else ""
                st.session_state.gd_topic = f"{raw_topic} (Level: {gd_difficulty}{company_context})"
                st.session_state.gd_history = []
                
                with st.spinner("Moderator is introducing the topic..."):
                    intro_text = f"Welcome everyone. Our topic today is: {raw_topic}. The floor is open, who would like to start?"
                    st.session_state.gd_history.append({"role": "assistant", "speaker": "Moderator", "content": intro_text})
                    
                    audio_file_path = generate_ai_audio(intro_text, "Moderator")
                    st.session_state.latest_gd_audio = audio_file_path
                    st.session_state.gd_active = True
                    st.rerun()
    else:
        with st.container(border=True):
            st.info(f"**Current Topic:** {st.session_state.gd_topic}")
            
            for msg in st.session_state.gd_history:
                if msg["role"] == "user":
                    with st.chat_message("user"):
                        st.markdown(f"**You:** {msg['content']}")
                else:
                    with st.chat_message("assistant"):
                        st.markdown(f"**{msg['speaker']}:** {msg['content']}")
            
            st.write("")
            col_listen, col_text, col_voice = st.columns([1, 2, 1])
            
            with col_listen:
                st.write("Let the AI debate:")
                if st.button("Listen to Next Speaker 🎧", key=f"gd_listen_{len(st.session_state.gd_history)}"):
                    with st.spinner("Waiting for someone to speak..."):
                        ai_reply = gd_chat_response(st.session_state.gd_topic, st.session_state.gd_history)
                        st.session_state.gd_history.append({"role": "assistant", "speaker": ai_reply["speaker"], "content": ai_reply["content"]})
                        
                        audio_file_path = generate_ai_audio(ai_reply["content"], ai_reply["speaker"])
                        st.session_state.latest_gd_audio = audio_file_path
                        st.rerun()

            with col_text:
                dynamic_gd_key = f"gd_text_{len(st.session_state.gd_history)}"
                user_text_answer_gd = st.text_input("Jump in (Text):", key=dynamic_gd_key)
                submit_text_gd = st.button("Speak", key=f"gd_btn_{len(st.session_state.gd_history)}")
                
            with col_voice:
                st.write("Jump in (Voice):")
                audio_bytes_gd = audio_recorder(text="", icon_size="2x", key=f"gd_audio_{len(st.session_state.gd_history)}")
        
        final_answer_gd = None
        if submit_text_gd and user_text_answer_gd:
            final_answer_gd = user_text_answer_gd
        elif audio_bytes_gd:
            with st.spinner("Processing your voice..."):
                transcribed_text_gd = transcribe_audio(audio_bytes_gd)
                if not transcribed_text_gd.startswith("error:"):
                    final_answer_gd = transcribed_text_gd
                else:
                    st.error(transcribed_text_gd)

        if final_answer_gd:
            st.session_state.gd_history.append({"role": "user", "content": final_answer_gd})
            with st.spinner("Others are reacting..."):
                ai_reply = gd_chat_response(st.session_state.gd_topic, st.session_state.gd_history)
                st.session_state.gd_history.append({"role": "assistant", "speaker": ai_reply["speaker"], "content": ai_reply["content"]})
                
                audio_file_path = generate_ai_audio(ai_reply["content"], ai_reply["speaker"])
                st.session_state.latest_gd_audio = audio_file_path
            st.rerun()
            
        if 'latest_gd_audio' in st.session_state and st.session_state.latest_gd_audio:
            st.audio(st.session_state.latest_gd_audio, format="audio/mp3", autoplay=True)
            st.session_state.latest_gd_audio = None
                    
        st.markdown("---")
        if st.button("Conclude Group Discussion 🏁", type="primary", use_container_width=True):
            with st.spinner("Moderator is grading your participation..."):
                results = evaluate_gd_transcript(st.session_state.gd_history)
                st.session_state.scores['Group Discussion'] = results.get('score', 0)
                st.session_state.gd_eval_results = results 
                st.session_state.gd_active = False 
                st.rerun()

# ==========================================
# TAB 7: MASTER ANALYTICS DASHBOARD
# ==========================================
with tab_report:
    st.markdown('<h2 style="color:#E2E8F0; font-size:1.5rem;">Performance Analytics Hub</h2>', unsafe_allow_html=True)
    
    scores = st.session_state.scores
    total_score = sum(scores.values())
    active_modules = sum(1 for v in scores.values() if v > 0) 
    average_score = int(total_score / active_modules) if active_modules > 0 else 0

    col_metric, col_chart = st.columns([1, 1], gap="large")
    
    with col_metric:
        with st.container(border=True):
            st.metric(label="Current Session Average", value=f"{average_score}%")
            st.divider()
            
            st.markdown('<h4 style="color:#F8FAFC; margin-bottom:15px;">Module Breakdown</h4>', unsafe_allow_html=True)
            for category, score in scores.items():
                st.caption(f"**{category}** ({score}/100)")
                st.progress(score / 100)
                
            st.write("")
            
            if st.session_state.user_id:
                if st.button("💾 Sync Data to Cloud (Save Mock)", type="primary", use_container_width=True):
                    database.save_scores(
                        st.session_state.user_id, 
                        scores['ATS Match'], scores['Coding'], 
                        scores['Technical Interview'], scores['HR Interview'], 
                        scores['Group Discussion'],
                        scores['Aptitude'], average_score
                    )
                    st.toast("Data securely saved!", icon="✅")
                
                if st.button("🔄 Clear & Start New Session", use_container_width=True):
                    st.session_state.scores = {k: 0 for k in st.session_state.scores}
                    # UPDATED CLEAR LIST to handle ATS, Chat, and Audio
                    keys_to_clear = [
                        'cs_chat_active', 'cs_chat_history', 'cs_eval_results',
                        'hr_chat_active', 'hr_chat_history', 'hr_eval_results',
                        'gd_active', 'gd_history', 'gd_eval_results', 'gd_topic',
                        'current_problem', 'code_submitted', 'tech_chat_history',
                        'quiz_data', 'quiz_submitted', 'apt_state',
                        'resume_chat_history', 'parsed_resume_text',
                        'parsed_jd_text', 'ats_evaluation',
                        'latest_cs_audio', 'latest_ai_audio', 'latest_gd_audio',
                        'coding_start_time', 'current_code'
                    ]
                    for key in keys_to_clear:
                        if key in st.session_state:
                            del st.session_state[key]
                    st.rerun()
            else:
                st.info("Log in via the sidebar to save your progress.")

    with col_chart:
        with st.container(border=True):
            st.markdown('<h4 style="color:#F8FAFC; text-align:center;">Current Skill Radar</h4>', unsafe_allow_html=True)
            
            radar_fig = create_skill_radar(scores)
            st.pyplot(radar_fig, use_container_width=True)

    if st.session_state.user_id:
        st.markdown('<h3 style="color:#C084FC; margin-top:2rem;">🗂️ Past Mock Sessions Log</h3>', unsafe_allow_html=True)
        try:
            detailed_data = database.get_detailed_history(st.session_state.user_id)
            if detailed_data:
                df = pd.DataFrame(detailed_data, columns=[
                    "Date & Time", "ATS Match", "Coding", "Tech Panel", 
                    "HR Panel", "Group Discussion", "Aptitude", "Overall Average"
                ])
                
                st.dataframe(
                    df.style.background_gradient(cmap="Purples", subset=["Overall Average"]), 
                    use_container_width=True, 
                    hide_index=True
                )
            else:
                st.info("No detailed session data found yet.")
        except Exception as e:
            st.error(f"Could not load past sessions. Did you update database.py? Error: {e}")