import streamlit as st

if __name__ == "__main__":
    if not st.session_state.authenticated:
        st.session_state.authenticated = False
    st.header("welcome to sahayak!")
    
    st.divider()
    with st.container():
        st.markdown("**how it works?**")
        st.markdown("- sahayak is your ai-powered personal assistant that helps you manage your life.")
        st.markdown("- you can text it, or even send it a voice message to remember things.")
        
        
        