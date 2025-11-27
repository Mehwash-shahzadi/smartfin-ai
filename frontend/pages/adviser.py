import streamlit as st
from components.chat_ui import render_message_box

st.set_page_config(page_title="Financial Adviser", layout="wide")

if not st.session_state.get("authenticated"):
    st.error("Please login to access this page")
    st.stop()

st.title("Financial Adviser")
st.write("Ask questions about personal finance, budgeting, investments, and savings strategies.")

# Initialize chat messages
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []

# Display chat history
chat_container = st.container()
with chat_container:
    for msg in st.session_state.chat_messages:
        render_message_box(msg["role"], msg["content"], msg.get("timestamp"))

st.divider()

# Input section
with st.form("question_form", clear_on_submit=True):
    user_question = st.text_area(
        "Your Question",
        placeholder="Example: How can I reduce my monthly expenses by 20%?",
        height=100
    )
    
    col1, col2 = st.columns([3, 1])
    with col1:
        include_profile = st.checkbox("Include my financial profile in analysis", value=True)
    with col2:
        submit_button = st.form_submit_button("Get Advice", width="stretch", type="primary")

if submit_button and user_question:
    # Add user message
    st.session_state.chat_messages.append({
        "role": "user",
        "content": user_question,
        "timestamp": None
    })
    
    # Get AI response
    with st.spinner("Analyzing your question..."):
        user_profile = None
        if include_profile:
            user = st.session_state.user
            user_profile = {
                "income": user.get("income", 0),
                "expenses": user.get("expenses", 0)
            }
        
        result = st.session_state.api_client.get_advice(user_question, user_profile)
        
        if "error" not in result:
            advice = result.get("advice", "Unable to generate advice at this time.")
            st.session_state.chat_messages.append({
                "role": "assistant",
                "content": advice,
                "timestamp": None
            })
            
            # Save to database
            st.session_state.api_client.save_chat("user", user_question)
            st.session_state.api_client.save_chat("assistant", advice)
            
            st.success("Response received and saved to history")
        else:
            st.error("Failed to get advice. Please try again later.")
    
    st.rerun()

# Clear chat option
if st.session_state.chat_messages:
    if st.button("Clear Conversation", width="stretch", type="secondary"):
        st.session_state.chat_messages = []
        st.rerun()