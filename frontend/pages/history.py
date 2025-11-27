import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Conversation History", layout="wide")

if not st.session_state.get("authenticated"):
    st.error("Please login to access this page")
    st.stop()

st.title("Conversation History")
st.write("Review your past consultations with the financial adviser")

# Fetch chat history
chat_history = st.session_state.api_client.get_chat_history(limit=100)

if chat_history:
    # Statistics
    total_messages = len(chat_history)
    user_messages = sum(1 for msg in chat_history if msg.get('role') == 'user')
    assistant_messages = sum(1 for msg in chat_history if msg.get('role') == 'assistant')
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Messages", total_messages)
    
    with col2:
        st.metric("Your Questions", user_messages)
    
    with col3:
        st.metric("AI Responses", assistant_messages)
    
    st.divider()
    
    # Search and filter
    col1, col2 = st.columns([3, 1])
    
    with col1:
        search_term = st.text_input(
            "Search conversations",
            placeholder="Enter keywords to search..."
        )
    
    with col2:
        display_limit = st.selectbox(
            "Show messages",
            [10, 25, 50, 100],
            index=2
        )
    
    # Filter messages
    filtered_messages = chat_history[-display_limit:]
    
    if search_term:
        filtered_messages = [
            msg for msg in filtered_messages
            if search_term.lower() in msg.get('content', '').lower()
        ]
    
    st.divider()
    
    # Display conversations
    st.subheader(f"Conversation Log ({len(filtered_messages)} messages)")
    
    if filtered_messages:
        for msg in filtered_messages:
            role = msg.get('role', 'user')
            content = msg.get('content', '')
            timestamp = msg.get('timestamp', '')
            
            # Format timestamp
            time_display = ""
            if timestamp:
                try:
                    if isinstance(timestamp, str):
                        dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                    else:
                        dt = timestamp
                    time_display = dt.strftime("%B %d, %Y at %I:%M %p")
                except:
                    time_display = str(timestamp)
            
            # Display message
            if role == "user":
                st.markdown(f"**You** · {time_display}")
                st.info(content)
            else:
                st.markdown(f"**Financial Adviser** · {time_display}")
                st.success(content)
            
            st.write("")
        
        st.divider()
        
        # Export functionality
        st.subheader("Export History")
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.write("Download your conversation history for offline access and record keeping")
        
        with col2:
            if st.button("Export to CSV", width="stretch", type="primary"):
                df = pd.DataFrame(filtered_messages)
                
                # Format dataframe
                if not df.empty:
                    df_export = df[['role', 'content', 'timestamp']].copy()
                    df_export.columns = ['Role', 'Message', 'Timestamp']
                    
                    csv_data = df_export.to_csv(index=False)
                    
                    st.download_button(
                        label="Download CSV File",
                        data=csv_data,
                        file_name=f"chat_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv",
                        width="stretch"
                    )
    
    else:
        st.info("No messages found matching your search criteria")

else:
    st.info("No conversation history available yet")
    
    st.write("")
    st.subheader("Get Started")
    st.write("""
    Start a conversation with the AI Financial Adviser to receive personalized guidance on:
    
    - Budgeting and expense management
    - Investment strategies and portfolio allocation
    - Savings goals and financial planning
    - Debt management and credit improvement
    - Retirement planning and wealth building
    """)
    
    if st.button("Start Conversation", width="stretch", type="primary"):
        st.switch_page("pages/adviser.py")

st.divider()
st.caption("All conversations are securely stored and encrypted. Your financial data is never shared with third parties.")