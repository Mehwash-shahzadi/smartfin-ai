import streamlit as st
from components.chat_ui import create_line_chart, render_progress_bar

st.set_page_config(page_title="Financial Planning", layout="wide")

if not st.session_state.get("authenticated"):
    st.error("Please login to access this page")
    st.stop()

st.title("Financial Planning")

tab1, tab2 = st.tabs(["Create Financial Plan", "Manage Goals"])

with tab1:
    st.subheader("Generate AI-Powered Financial Plan")
    
    with st.form("financial_plan_form"):
        goal_description = st.text_input(
            "Goal Description",
            placeholder="Example: Save for down payment on a house"
        )
        
        col1, col2 = st.columns(2)
        with col1:
            monthly_income = st.number_input(
                "Monthly Income (Rs)",
                value=float(st.session_state.user.get("income", 0)),
                step=1000.0,
                min_value=0.0
            )
            monthly_expenses = st.number_input(
                "Monthly Expenses (Rs)",
                value=float(st.session_state.user.get("expenses", 0)),
                step=1000.0,
                min_value=0.0
            )
        
        with col2:
            time_horizon = st.number_input(
                "Time Horizon (months)",
                min_value=1,
                max_value=120,
                value=12,
                step=1
            )
        
        generate_plan = st.form_submit_button("Generate Plan", width="stretch", type="primary")
        
        if generate_plan:
            # Validation
            if not goal_description:
                st.error("Please enter a goal description!")
            elif monthly_income <= 0:
                st.error("Monthly income must be greater than 0!")
            else:
                with st.spinner("Creating your personalized financial plan..."):
                    result = st.session_state.api_client.create_plan(
                        goal_description,
                        monthly_income,
                        monthly_expenses,
                        time_horizon
                    )
                    
                    if "error" not in result:
                        st.success("Financial plan generated successfully!")
                        
                        plan_content = result.get("plan", "No plan available")
                        st.markdown("### Your Financial Plan")
                        st.info(plan_content)
                        
                        # Visualize savings projection
                        monthly_savings = monthly_income - monthly_expenses
                        if monthly_savings > 0:
                            months = list(range(time_horizon + 1))
                            savings_timeline = [monthly_savings * i for i in months]
                            
                            fig = create_line_chart(
                                months,
                                savings_timeline,
                                f"Savings Projection: {goal_description}",
                                "Month",
                                "Total Savings (Rs)"
                            )
                            
                            if fig:
                                st.plotly_chart(fig, use_container_width=True)
                            
                            st.metric(
                                "Projected Total Savings",
                                f"Rs {monthly_savings * time_horizon:,.2f}",
                                delta=f"Rs {monthly_savings:,.2f} per month"
                            )
                        else:
                            st.warning("Current expenses exceed income. Consider reducing expenses to enable savings.")
                    else:
                        st.error("Failed to generate plan. Please try again.")

with tab2:
    st.subheader("Set New Goal")
    
    with st.form("add_goal_form"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            goal_name = st.text_input("Goal Name", placeholder="Emergency Fund")
        
        with col2:
            target_amount = st.number_input("Target Amount (Rs)", min_value=0.0, step=1000.0)
        
        with col3:
            target_months = st.number_input("Target Timeline (months)", min_value=1, max_value=120, value=12)
        
        add_goal = st.form_submit_button("Add Goal", width="stretch", type="primary")
        
        if add_goal:
            if not goal_name:
                st.error("Please enter a goal name!")
            elif target_amount <= 0:
                st.error("Target amount must be greater than 0!")
            else:
                result = st.session_state.api_client.add_goal(goal_name, target_amount, target_months)
                if "error" not in result:
                    st.success(f"Goal '{goal_name}' added successfully!")
                    st.rerun()
                else:
                    st.error("Failed to add goal. Please try again.")
    
    st.divider()
    st.subheader("Your Goals")
    
    goals = st.session_state.api_client.get_goals()
    
    if goals:
        for idx, goal in enumerate(goals):
            with st.expander(f"{goal['name']}", expanded=True):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Target Amount", f"Rs {goal['target_amount']:,.2f}")
                
                with col2:
                    current_amount = goal.get('current_amount', 0)
                    st.metric("Current Progress", f"Rs {current_amount:,.2f}")
                
                with col3:
                    st.metric("Timeline", f"{goal['months']} months")
                
                # Progress bar
                progress = render_progress_bar(
                    goal.get('current_amount', 0),
                    goal['target_amount'],
                    goal['name']
                )
                
                # Calculate required monthly savings
                remaining = goal['target_amount'] - goal.get('current_amount', 0)
                monthly_required = remaining / goal['months'] if goal['months'] > 0 else 0
                
                st.write(f"**Monthly Savings Required:** Rs {monthly_required:,.2f}")
                
                if progress >= 100:
                    st.success("Goal achieved! Congratulations!")
                elif progress >= 75:
                    st.info("You're almost there! Keep up the good work.")
                elif progress >= 50:
                    st.info("Halfway to your goal. Stay focused!")
                else:
                    st.warning(f"You need to save Rs {remaining:,.2f} more to reach this goal.")
    else:
        st.info("No goals set yet. Create your first financial goal above to start tracking your progress.")