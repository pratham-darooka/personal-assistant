import streamlit as st
import os
from dotenv import load_dotenv
load_dotenv()

st.set_page_config(
        page_title="sahayak | hr1z0n",
        page_icon="🤖", 
        layout="wide",
        initial_sidebar_state="collapsed",
    )

if __name__ == "__main__":
    if not st.session_state.authenticated: 
        st.session_state.authenticated = False
    with st.container():
        st.title("sahayak")
        st.page_link(page="https://hr1z0n.com", label="_by hr1z0n_", icon="👨‍💻")
        st.markdown("^everyone's personal assistant!")

    st.divider()
    with st.container():
        st.markdown("**Fetaures**:")
        st.markdown("- **sahayak** is your personal, virtual, AI-powered secretary/assistant") 
        st.markdown("- you can ask your sahayak to:")
        l, r = st.columns(2)
        with l:
            st.markdown("-- remember events/memories")
            st.markdown("-- manage your schedule")
            st.markdown("-- translate text")
            st.markdown("-- read you the latest news")
        with r:
            st.markdown("-- remind you about important things")
            st.markdown("-- summarize web articles")
            st.markdown("-- and more...!")
    
    st.divider()
    if st.button("Get Started", type="primary"):
        st.switch_page("pages/onboarding.py")