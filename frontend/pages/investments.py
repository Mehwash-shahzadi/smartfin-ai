import streamlit as st
import pandas as pd
from components.chat_ui import create_pie_chart

st.set_page_config(page_title="Investment Portfolio", layout="wide")

if not st.session_state.get("authenticated"):
    st.error("Please login to access this page")
    st.stop()

st.title("Investment Portfolio")
st.write("Track and monitor your investment holdings")

# Add investment section
st.subheader("Add New Investment")
with st.form("add_investment_form"):
    col1, col2 = st.columns(2)
    
    with col1:
        investment_name = st.text_input(
            "Investment Name",
            placeholder="Apple Stock, Index Fund, Gold ETF, etc."
        )
    
    with col2:
        investment_value = st.number_input(
            "Current Value (Rs)",
            min_value=0.0,
            step=1000.0,
            format="%.2f"
        )
    
    submit_investment = st.form_submit_button("Add Investment", width="stretch", type="primary")
    
    if submit_investment and investment_name and investment_value > 0:
        result = st.session_state.api_client.add_investment(investment_name, investment_value)
        if "error" not in result:
            st.success(f"Successfully added {investment_name} worth Rs {investment_value:,.2f}")
            st.rerun()
        else:
            st.error("Failed to add investment. Please try again.")

st.divider()

# Display portfolio
investments = st.session_state.api_client.get_investments()

if investments:
    # Calculate portfolio metrics
    total_value = sum(inv['value'] for inv in investments)
    num_investments = len(investments)
    avg_investment = total_value / num_investments if num_investments > 0 else 0
    
    # Portfolio overview
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Portfolio Value", f"Rs {total_value:,.2f}")
    
    with col2:
        st.metric("Number of Investments", num_investments)
    
    with col3:
        st.metric("Average Investment Size", f"Rs {avg_investment:,.2f}")
    
    st.divider()
    
    # Visualizations
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Portfolio Distribution")
        
        # Create pie chart
        investment_dict = {inv['name']: inv['value'] for inv in investments}
        fig = create_pie_chart(investment_dict, "Investment Allocation")
        if fig:
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Investment Holdings")
        
        # Create dataframe
        df = pd.DataFrame(investments)
        df_display = df[['name', 'value']].copy()
        df_display['percentage'] = (df_display['value'] / total_value * 100).round(2)
        df_display = df_display.sort_values('value', ascending=False)
        df_display.columns = ['Investment', 'Value (Rs)', 'Portfolio %']
        
        st.dataframe(
            df_display.style.format({
                'Value (Rs)': 'Rs {:,.2f}',
                'Portfolio %': '{:.2f}%'
            }),
            hide_index=True,
            use_container_width=True
        )
        
        # AI insights button
        if st.button("Get Portfolio Analysis", width="stretch", type="secondary"):
            with st.spinner("Analyzing your portfolio..."):
                investment_summary = ", ".join([f"{inv['name']}: Rs {inv['value']:,.2f}" for inv in investments])
                query = f"Analyze my investment portfolio and provide insights: {investment_summary}"
                
                result = st.session_state.api_client.get_advice(query, None)
                if "error" not in result:
                    st.info("**Portfolio Analysis:**\n\n" + result.get('advice', 'No analysis available'))
                else:
                    st.error("Failed to get portfolio analysis")
    
    # Detailed holdings table
    st.divider()
    st.subheader("Detailed Holdings")
    
    detailed_df = pd.DataFrame(investments)
    detailed_df['percentage'] = (detailed_df['value'] / total_value * 100).round(2)
    detailed_df = detailed_df.sort_values('value', ascending=False)
    
    st.dataframe(
        detailed_df[['id', 'name', 'value', 'percentage']].style.format({
            'value': 'Rs {:,.2f}',
            'percentage': '{:.2f}%'
        }),
        column_config={
            "id": "ID",
            "name": "Investment Name",
            "value": "Current Value",
            "percentage": "Portfolio Weight"
        },
        hide_index=True,
        use_container_width=True
    )

else:
    st.info("No investments tracked yet. Start building your portfolio by adding your first investment above.")
    
    with st.expander("Why track investments?"):
        st.write("""
        **Benefits of tracking your investments:**
        - Monitor portfolio performance in one place
        - Understand your asset allocation
        - Make informed investment decisions
        - Track progress towards financial goals
        - Get AI-powered insights on your holdings
        """)