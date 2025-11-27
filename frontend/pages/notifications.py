import streamlit as st
from datetime import datetime

st.set_page_config(page_title="Alerts and Notifications", layout="wide")

if not st.session_state.get("authenticated"):
    st.error("Please login to access this page")
    st.stop()

st.title("Alerts and Notifications")
st.write("Stay informed about your financial health")

# Get user financial data
user = st.session_state.user
income = user.get('income', 0)
fixed_expenses = user.get('expenses', 0)

expenses_summary = st.session_state.api_client.get_expense_summary()
variable_expenses = expenses_summary.get('total', 0)

goals_list = st.session_state.api_client.get_goals()

# Calculate metrics with new logic
budget_for_variables = income - fixed_expenses
total_expenses = fixed_expenses + variable_expenses
monthly_savings = income - total_expenses
variable_budget_usage = (variable_expenses / budget_for_variables * 100) if budget_for_variables > 0 else 0

# Calculate overall goal progress
overall_goal_progress = 0
if goals_list:
    total_target = sum(g['target_amount'] for g in goals_list)
    total_current = sum(g.get('current_amount', 0) for g in goals_list)
    overall_goal_progress = (total_current / total_target * 100) if total_target > 0 else 0

# Status overview
col1, col2, col3 = st.columns(3)

with col1:
    status = "Healthy"
    status_color = "normal"
    if variable_budget_usage > 100:
        status = "Over Budget"
        status_color = "inverse"
    elif variable_budget_usage > 80:
        status = "Warning"
        status_color = "off"
    
    st.metric(
        "Variable Budget Status",
        status,
        delta=f"{variable_budget_usage:.1f}% used",
        delta_color=status_color
    )

with col2:
    st.metric(
        "Monthly Savings",
        f"Rs {monthly_savings:,.2f}",
        delta=f"{(monthly_savings/income*100) if income > 0 else 0:.1f}% of income"
    )

with col3:
    st.metric(
        "Goal Progress",
        f"{overall_goal_progress:.1f}%",
        delta="Overall completion"
    )

st.divider()

# Generate AI alert
st.subheader("Get Personalized Alert")
col1, col2 = st.columns([3, 1])

with col1:
    st.write("Generate an AI-powered alert based on your current financial situation")

with col2:
    if st.button("Generate Alert", width="stretch", type="primary"):
        with st.spinner("Generating personalized alert..."):
            result = st.session_state.api_client.get_alert(
                spending=variable_expenses,
                budget=budget_for_variables,
                goal_progress=overall_goal_progress
            )
            
            if "error" not in result:
                st.session_state['current_alert'] = result.get('alert', 'No alert generated')
                st.rerun()
            else:
                st.error("Failed to generate alert")

# Display current alert
if 'current_alert' in st.session_state:
    st.subheader("Your Personalized Alert")
    
    if variable_budget_usage > 80:
        st.warning(st.session_state['current_alert'])
    else:
        st.success(st.session_state['current_alert'])

st.divider()

# Automated notifications
st.subheader("Active Notifications")

notifications = []

# Variable budget notifications
if variable_expenses > budget_for_variables:
    notifications.append({
        "level": "critical",
        "title": "Variable Budget Exceeded",
        "message": f"Your variable expenses of Rs {variable_expenses:,.2f} have exceeded your budget of Rs {budget_for_variables:,.2f} by Rs {(variable_expenses - budget_for_variables):,.2f}",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
    })
elif variable_expenses > budget_for_variables * 0.8:
    notifications.append({
        "level": "warning",
        "title": "Approaching Variable Budget Limit",
        "message": f"You have used {variable_budget_usage:.1f}% of your variable expense budget. Consider monitoring spending closely.",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
    })
else:
    notifications.append({
        "level": "success",
        "title": "Variable Budget on Track",
        "message": f"Great job! You are managing your variable expenses well. Current usage: {variable_budget_usage:.1f}%",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
    })

# Savings notifications
if monthly_savings < 0:
    notifications.append({
        "level": "critical",
        "title": "Negative Savings",
        "message": f"Your total expenses (Rs {total_expenses:,.2f}) exceed your income (Rs {income:,.2f}) by Rs {abs(monthly_savings):,.2f}. Immediate action required.",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
    })
elif monthly_savings < income * 0.2:
    notifications.append({
        "level": "warning",
        "title": "Low Savings Rate",
        "message": f"Your current savings rate is {(monthly_savings/income*100):.1f}%. Financial experts recommend saving at least 20% of income.",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
    })
else:
    notifications.append({
        "level": "success",
        "title": "Strong Savings Performance",
        "message": f"Excellent! You are saving Rs {monthly_savings:,.2f} which is {(monthly_savings/income*100):.1f}% of your income.",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
    })

# Total expense check
if total_expenses > income:
    notifications.append({
        "level": "critical",
        "title": "Total Expenses Exceed Income",
        "message": f"Fixed expenses: Rs {fixed_expenses:,.2f}, Variable expenses: Rs {variable_expenses:,.2f}. Total: Rs {total_expenses:,.2f} vs Income: Rs {income:,.2f}",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
    })

# Goal notifications
if goals_list:
    for goal in goals_list:
        progress = (goal.get('current_amount', 0) / goal['target_amount'] * 100) if goal['target_amount'] > 0 else 0
        
        if progress >= 100:
            notifications.append({
                "level": "success",
                "title": f"Goal Achieved: {goal['name']}",
                "message": f"Congratulations! You have successfully achieved your goal of Rs {goal['target_amount']:,.2f}",
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
            })
        elif progress >= 75:
            notifications.append({
                "level": "info",
                "title": f"Goal Progress: {goal['name']}",
                "message": f"You are {progress:.1f}% towards your target of Rs {goal['target_amount']:,.2f}. Keep going!",
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
            })

# Display notifications
for notif in notifications:
    if notif['level'] == 'critical':
        with st.container():
            st.error(f"**{notif['title']}**")
            st.write(notif['message'])
            st.caption(f"Time: {notif['timestamp']}")
    elif notif['level'] == 'warning':
        with st.container():
            st.warning(f"**{notif['title']}**")
            st.write(notif['message'])
            st.caption(f"Time: {notif['timestamp']}")
    elif notif['level'] == 'success':
        with st.container():
            st.success(f"**{notif['title']}**")
            st.write(notif['message'])
            st.caption(f"Time: {notif['timestamp']}")
    else:
        with st.container():
            st.info(f"**{notif['title']}**")
            st.write(notif['message'])
            st.caption(f"Time: {notif['timestamp']}")

st.divider()

# Financial tips
st.subheader("Smart Financial Tips")

tips = [
    "Aim to save at least 20% of your monthly income for long-term financial security",
    "Fixed expenses should not exceed 50% of your income (rent, bills, loan payments)",
    "Variable expenses (food, shopping, entertainment) should stay within 30% of income",
    "Review your expenses weekly to identify unnecessary spending patterns",
    "Wait 24 hours before making large purchases to avoid impulse buying",
    "Build an emergency fund covering 6 months of expenses",
    "Track every expense, regardless of size, to maintain accurate financial records",
    "Automate your savings to ensure consistent contributions"
]

col1, col2 = st.columns(2)
for idx, tip in enumerate(tips):
    if idx % 2 == 0:
        col1.info(tip)
    else:
        col2.info(tip)