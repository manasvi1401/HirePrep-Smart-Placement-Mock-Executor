# import google.generativeai as genai
# import streamlit as st

# def show_available_models():
#     st.write("### --- AVAILABLE MODELS ---")
    
#     try:
#         for m in genai.list_models():
#             if 'generateContent' in m.supported_generation_methods:
#                 st.write(f"- `{m.name}`")
#     except Exception as e:
#         st.error("Please enter a valid API key in the sidebar first.")