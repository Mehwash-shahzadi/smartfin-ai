import streamlit as st
import pandas as pd
from components.chat_ui import create_pie_chart, create_bar_chart

st.set_page_config(page_title="Expense Tracking", layout="wide")

if not st.session_state.get("authenticated"):
    st.error("Please login to access this page")
    st.stop()

st.title("Expense Tracking")
st.write("Track variable expenses like food, shopping, healthcare, entertainment")

# Get user data
user_income = st.session_state.user.get('income', 0)
fixed_expenses = st.session_state.user.get('expenses', 0)

# Get tracked variable expenses
expenses = st.session_state.api_client.get_expenses()
summary = st.session_state.api_client.get_expense_summary()
variable_expenses = summary.get('total', 0)

# Calculate totals
total_expenses = fixed_expenses + variable_expenses
money_left = user_income - total_expenses
budget_for_variables = user_income - fixed_expenses

# Show budget overview
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Monthly Income", f"Rs {user_income:,.2f}")

with col2:
    st.metric("Fixed Expenses", f"Rs {fixed_expenses:,.2f}", help="Rent, bills, etc (planned)")

with col3:
    st.metric("Variable Budget", f"Rs {budget_for_variables:,.2f}", help="Available for food, shopping, etc")

with col4:
    st.metric("Variable Spent", f"Rs {variable_expenses:,.2f}", 
             delta=f"{(variable_expenses/budget_for_variables*100) if budget_for_variables > 0 else 0:.1f}% used",
             delta_color="inverse" if variable_expenses > budget_for_variables else "normal")

st.info(f"""
**Budget Logic:**
- Your income: Rs {user_income:,.2f}
- Fixed expenses (rent, bills): Rs {fixed_expenses:,.2f}
- **Budget for variable expenses: Rs {budget_for_variables:,.2f}**
- You've spent: Rs {variable_expenses:,.2f}
- **Remaining: Rs {(budget_for_variables - variable_expenses):,.2f}**
""")

# Warning messages
if variable_expenses > budget_for_variables:
    st.error(f"You are Rs {(variable_expenses - budget_for_variables):,.2f} over your variable expense budget!")
elif variable_expenses > budget_for_variables * 0.9:
    st.warning(f"Alert: You've used {(variable_expenses/budget_for_variables*100):.1f}% of your variable budget!")
elif variable_expenses > budget_for_variables * 0.75:
    st.info(f"You've used {(variable_expenses/budget_for_variables*100):.1f}% of your variable budget.")
else:
    st.success(f"Good! You have Rs {(budget_for_variables - variable_expenses):,.2f} left for variable expenses.")

st.divider()

# Tabs for different operations
tab1, tab2, tab3 = st.tabs(["Add Expense", "Update Expense", "Delete Expense"])

with tab1:
    st.subheader("Add New Variable Expense")
    with st.form("add_expense_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            category = st.selectbox(
                "Category",
                ["Food", "Transport", "Entertainment", "Healthcare", "Shopping", "Education", "Other"]
            )
        
        with col2:
            amount = st.number_input("Amount (Rs)", min_value=0.0, step=100.0, format="%.2f")
        
        submit_expense = st.form_submit_button("Add Expense", width="stretch", type="primary")
        
        if submit_expense and amount > 0:
            new_total = variable_expenses + amount
            
            if new_total > budget_for_variables:
                st.warning(f"Adding this will exceed your variable budget by Rs {(new_total - budget_for_variables):,.2f}!")
            
            result = st.session_state.api_client.add_expense(category.lower(), amount)
            if "error" not in result:
                st.success(f"Added Rs {amount:,.2f} to {category}")
                st.rerun()
            else:
                st.error("Failed to add expense")

with tab2:
    st.subheader("Update Existing Expense")
    
    if expenses:
        # Create a list of expenses for selection
        expense_options = [f"ID: {exp['id']} - {exp['category'].title()}: Rs {exp['amount']:,.2f}" for exp in expenses]
        
        selected_expense = st.selectbox("Select Expense to Update", expense_options)
        
        if selected_expense:
            # Extract expense ID
            expense_id = int(selected_expense.split(":")[1].split("-")[0].strip())
            selected_exp = next((exp for exp in expenses if exp['id'] == expense_id), None)
            
            if selected_exp:
                with st.form("update_expense_form"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        new_category = st.selectbox(
                            "New Category",
                            ["Food", "Transport", "Entertainment", "Healthcare", "Shopping", "Education", "Other"],
                            index=["food", "transport", "entertainment", "healthcare", "shopping", "education", "other"].index(selected_exp['category'].lower()) if selected_exp['category'].lower() in ["food", "transport", "entertainment", "healthcare", "shopping", "education", "other"] else 0
                        )
                    
                    with col2:
                        new_amount = st.number_input(
                            "New Amount (Rs)", 
                            min_value=0.0, 
                            step=100.0, 
                            value=float(selected_exp['amount']),
                            format="%.2f"
                        )
                    
                    update_button = st.form_submit_button("Update Expense", width="stretch", type="primary")
                    
                    if update_button:
                        result = st.session_state.api_client.update_expense(
                            expense_id, 
                            new_amount, 
                            new_category.lower()
                        )
                        if "error" not in result:
                            st.success("Expense updated successfully!")
                            st.rerun()
                        else:
                            st.error("Failed to update expense")
    else:
        st.info("No expenses to update")

with tab3:
    st.subheader("Delete Expense")
    
    if expenses:
        # Create a list of expenses for selection
        expense_options = [f"ID: {exp['id']} - {exp['category'].title()}: Rs {exp['amount']:,.2f}" for exp in expenses]
        
        selected_expense_del = st.selectbox("Select Expense to Delete", expense_options, key="delete_select")
        
        if selected_expense_del:
            # Extract expense ID
            expense_id_del = int(selected_expense_del.split(":")[1].split("-")[0].strip())
            
            st.warning(f"Are you sure you want to delete this expense?")
            st.write(selected_expense_del)
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("Confirm Delete", width="stretch", type="primary"):
                    result = st.session_state.api_client.delete_expense(expense_id_del)
                    if "error" not in result:
                        st.success("Expense deleted successfully!")
                        st.rerun()
                    else:
                        st.error("Failed to delete expense")
            
            with col2:
                if st.button("Cancel", width="stretch", type="secondary"):
                    st.info("Delete operation cancelled")
    else:
        st.info("No expenses to delete")

st.divider()

# Display expenses
if expenses:
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Expense Summary")
        st.metric("Total Variable Expenses", f"Rs {variable_expenses:,.2f}")
        
        budget_used_pct = (variable_expenses / budget_for_variables * 100) if budget_for_variables > 0 else 0
        st.progress(min(budget_used_pct / 100, 1.0), text=f"Variable Budget Used: {budget_used_pct:.1f}%")
        
        by_category = summary.get('by_category', {})
        if by_category:
            fig = create_pie_chart(by_category, "Variable Expenses by Category")
            if fig:
                st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("All Transactions")
        
        # Show all expenses in a nice table
        df = pd.DataFrame(expenses)
        
        if not df.empty:
            df_display = df[['id', 'category', 'amount']].copy()
            df_display['category'] = df_display['category'].str.title()
            df_display['amount'] = df_display['amount'].apply(lambda x: f"Rs {x:,.2f}")
            df_display.columns = ['ID', 'Category', 'Amount']
            
            st.dataframe(df_display, hide_index=True, use_container_width=True, height=300)
        
        if st.button("Get AI Analysis", width="stretch", type="secondary"):
            expense_dict = {exp['category']: exp['amount'] for exp in expenses}
            with st.spinner("Analyzing..."):
                result = st.session_state.api_client.track_expenses(expense_dict)
                if "error" not in result:
                    st.info("**AI Analysis:**\n\n" + result.get("analysis", ""))
    
    # Category breakdown
    st.divider()
    st.subheader("Category Breakdown")
    
    if by_category:
        breakdown_df = pd.DataFrame(list(by_category.items()), columns=['Category', 'Amount'])
        breakdown_df['Category'] = breakdown_df['Category'].str.title()
        breakdown_df['Percentage'] = (breakdown_df['Amount'] / breakdown_df['Amount'].sum() * 100).round(2)
        breakdown_df = breakdown_df.sort_values('Amount', ascending=False)
        
        col1, col2 = st.columns([2, 1])
        with col1:
            fig = create_bar_chart(
                dict(zip(breakdown_df['Category'], breakdown_df['Amount'])),
                "Spending by Category",
                "Category",
                "Amount (Rs)"
            )
            if fig:
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.dataframe(
                breakdown_df.style.format({'Amount': 'Rs {:,.2f}', 'Percentage': '{:.2f}%'}),
                hide_index=True,
                use_container_width=True
            )

else:
    st.info("No variable expenses tracked yet. Add your first expense in the 'Add Expense' tab!")