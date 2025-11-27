import streamlit as st
from utils.api_client import APIClient

st.set_page_config(
    page_title="SmartFin AI - Financial Management",
    page_icon="chart_with_upwards_trend",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 0.5rem;
        text-align: center;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
        text-align: center;
    }
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3em;
        font-weight: 500;
    }
    .auth-container {
        max-width: 600px;
        margin: 0 auto;
        padding: 2rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "api_client" not in st.session_state:
    st.session_state.api_client = APIClient()
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "user" not in st.session_state:
    st.session_state.user = None
if "token" not in st.session_state:
    st.session_state.token = None

# Authentication page
if not st.session_state.authenticated:
    st.markdown('<p class="main-header">SmartFin AI</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Intelligent Financial Management Platform</p>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown('<div class="auth-container">', unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["Sign In", "Create Account"])
        
        with tab1:
            st.subheader("Welcome Back")
            with st.form("login_form"):
                login_email = st.text_input("Email Address", placeholder="your.email@example.com")
                login_password = st.text_input("Password", type="password", placeholder="Enter your password")
                login_button = st.form_submit_button("Sign In", width="stretch")
                
                if login_button:
                    if login_email and login_password:
                        with st.spinner("Authenticating..."):
                            result = st.session_state.api_client.login(login_email, login_password)
                            if "error" not in result and "token" in result:
                                st.session_state.authenticated = True
                                st.session_state.user = result.get("user")
                                st.session_state.token = result.get("token")
                                st.success("Login successful!")
                                st.rerun()
                            else:
                                st.error("Invalid email or password.")
                    else:
                        st.warning("Please enter both email and password")
        
        with tab2:
            st.subheader("Create New Account")
            with st.form("register_form"):
                reg_name = st.text_input("Full Name", placeholder="John Doe")
                reg_email = st.text_input("Email Address", placeholder="john.doe@example.com")
                reg_password = st.text_input("Password", type="password", placeholder="Choose a strong password")
                
                st.info("**Monthly Income**: Your total monthly earnings\n\n**Planned Expenses**: Fixed expenses like rent, bills (not variable expenses like food)")
                
                col_a, col_b = st.columns(2)
                with col_a:
                    reg_income = st.number_input("Monthly Income (Rs)", min_value=0.0, step=5000.0, value=0.0)
                with col_b:
                    reg_expenses = st.number_input("Planned Fixed Expenses (Rs)", min_value=0.0, step=5000.0, value=0.0)
                
                register_button = st.form_submit_button("Create Account", width="stretch")
                
                if register_button:
                    if reg_name and reg_email and reg_password:
                        with st.spinner("Creating your account..."):
                            result = st.session_state.api_client.register(
                                reg_name, reg_email, reg_password, reg_income, reg_expenses
                            )
                            if "error" not in result and "token" in result:
                                st.session_state.authenticated = True
                                st.session_state.user = result.get("user")
                                st.session_state.token = result.get("token")
                                st.success("Account created successfully!")
                                st.rerun()
                            else:
                                error_msg = result.get("detail", "Registration failed.")
                                st.error(error_msg)
                    else:
                        st.warning("Please fill in all required fields")
        
        st.markdown('</div>', unsafe_allow_html=True)

# Main application
else:
    # Sidebar
    with st.sidebar:
        st.title("Navigation")
        
        user_name = st.session_state.user.get('name', 'User')
        st.write(f"**Logged in as:** {user_name}")
        st.write(f"**Email:** {st.session_state.user.get('email', '')}")
        
        st.divider()
        
        st.subheader("Financial Overview")
        income = st.session_state.user.get('income', 0)
        fixed_expenses = st.session_state.user.get('expenses', 0)
        
        st.metric("Monthly Income", f"Rs {income:,.2f}")
        st.metric("Fixed Expenses", f"Rs {fixed_expenses:,.2f}")
        
        # Calculate actual tracked expenses
        expenses_summary = st.session_state.api_client.get_expense_summary()
        tracked_expenses = expenses_summary.get('total', 0)
        
        st.metric("Variable Expenses", f"Rs {tracked_expenses:,.2f}")
        
        total_expenses = fixed_expenses + tracked_expenses
        savings = income - total_expenses
        
        st.metric("Total Expenses", f"Rs {total_expenses:,.2f}")
        st.metric("Savings", f"Rs {savings:,.2f}", 
                 delta=f"{(savings/income*100) if income > 0 else 0:.1f}%")
        
        st.divider()
        
        if st.button("Logout", width="stretch", type="secondary"):
            st.session_state.authenticated = False
            st.session_state.user = None
            st.session_state.token = None
            st.rerun()
    
    # Main content
    st.title("Financial Dashboard")
    
    # Get all financial data
    income = st.session_state.user.get('income', 0)
    fixed_expenses = st.session_state.user.get('expenses', 0)
    expenses_summary = st.session_state.api_client.get_expense_summary()
    variable_expenses = expenses_summary.get('total', 0)
    total_expenses = fixed_expenses + variable_expenses
    money_left = income - total_expenses
    
    # Quick stats
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Monthly Income",
            value=f"Rs {income:,.2f}",
            delta="Total Budget"
        )
    
    with col2:
        st.metric(
            label="Fixed Expenses",
            value=f"Rs {fixed_expenses:,.2f}",
            delta="Rent, Bills, etc"
        )
    
    with col3:
        st.metric(
            label="Variable Expenses",
            value=f"Rs {variable_expenses:,.2f}",
            delta="Food, Shopping, etc"
        )
    
    with col4:
        st.metric(
            label="Money Left",
            value=f"Rs {money_left:,.2f}",
            delta=f"{(money_left/income*100) if income > 0 else 0:.1f}%",
            delta_color="normal" if money_left >= 0 else "inverse"
        )
    
    # Budget explanation
    st.info(f"""
    **Budget Breakdown:**
    - Total Income: Rs {income:,.2f}
    - Fixed Expenses (Planned): Rs {fixed_expenses:,.2f}
    - Variable Expenses (Tracked): Rs {variable_expenses:,.2f}
    - **Available Balance: Rs {money_left:,.2f}**
    
    Your variable expenses (food, healthcare, shopping) are tracked separately from fixed expenses.
    """)
    
    # Status message
    if money_left < 0:
        st.error(f"Warning: You are Rs {abs(money_left):,.2f} over budget!")
    elif money_left < income * 0.1:
        st.warning(f"Alert: Only Rs {money_left:,.2f} remaining!")
    else:
        st.success(f"Good! You have Rs {money_left:,.2f} available.")
    
    st.divider()
    
    # Navigation cards
    st.subheader("Quick Actions")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        with st.container():
            st.markdown("### Financial Adviser")
            st.write("Get personalized financial advice from AI")
            if st.button("Open Adviser", key="nav_adviser", width="stretch"):
                st.switch_page("pages/adviser.py")
    
    with col2:
        with st.container():
            st.markdown("### Expense Tracking")
            st.write("Track variable expenses like food, shopping")
            if st.button("Track Expenses", key="nav_expenses", width="stretch"):
                st.switch_page("pages/expenses.py")
    
    with col3:
        with st.container():
            st.markdown("### Goal Planning")
            st.write("Set and monitor financial goals")
            if st.button("Plan Goals", key="nav_planning", width="stretch"):
                st.switch_page("pages/planning.py")
    
    st.write("")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        with st.container():
            st.markdown("### Investment Portfolio")
            st.write("Monitor investments and returns")
            if st.button("View Portfolio", key="nav_investments", width="stretch"):
                st.switch_page("pages/investments.py")
    
    with col2:
        with st.container():
            st.markdown("### Alerts & Notifications")
            st.write("Stay informed about financial health")
            if st.button("View Alerts", key="nav_notifications", width="stretch"):
                st.switch_page("pages/notifications.py")
    
    with col3:
        with st.container():
            st.markdown("### Conversation History")
            st.write("Review past consultations")
            if st.button("View History", key="nav_history", width="stretch"):
                st.switch_page("pages/history.py")
    
    st.divider()
    st.caption("SmartFin AI - Intelligent Financial Management")