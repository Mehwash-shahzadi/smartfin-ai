import streamlit as st
import plotly.graph_objects as go
import plotly.express as px

def render_metric_card(label, value, delta=None, help_text=None):
    """Render a metric with optional delta and help text"""
    st.metric(label=label, value=value, delta=delta, help=help_text)

def render_message_box(role, content, timestamp=None):
    """Render a chat message with proper styling"""
    if role == "user":
        with st.chat_message("user"):
            st.write(content)
            if timestamp:
                st.caption(f"Sent: {timestamp}")
    else:
        with st.chat_message("assistant"):
            st.write(content)
            if timestamp:
                st.caption(f"Received: {timestamp}")

def create_pie_chart(data_dict, title):
    """Create a pie chart from dictionary data"""
    if not data_dict:
        return None
    
    labels = list(data_dict.keys())
    values = list(data_dict.values())
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.3,
        marker=dict(colors=px.colors.qualitative.Set3)
    )])
    
    fig.update_layout(
        title=title,
        showlegend=True,
        height=400
    )
    
    return fig

def create_bar_chart(data_dict, title, x_label, y_label):
    """Create a bar chart from dictionary data"""
    if not data_dict:
        return None
    
    fig = go.Figure(data=[go.Bar(
        x=list(data_dict.keys()),
        y=list(data_dict.values()),
        marker_color='indianred'
    )])
    
    fig.update_layout(
        title=title,
        xaxis_title=x_label,
        yaxis_title=y_label,
        height=400
    )
    
    return fig

def create_line_chart(x_data, y_data, title, x_label, y_label):
    """Create a line chart for time series or projections"""
    fig = go.Figure(data=[go.Scatter(
        x=x_data,
        y=y_data,
        mode='lines+markers',
        line=dict(color='royalblue', width=3),
        marker=dict(size=8)
    )])
    
    fig.update_layout(
        title=title,
        xaxis_title=x_label,
        yaxis_title=y_label,
        height=400,
        hovermode='x unified'
    )
    
    return fig

def show_alert(message, alert_type="info"):
    """Display alert messages"""
    if alert_type == "success":
        st.success(message)
    elif alert_type == "warning":
        st.warning(message)
    elif alert_type == "error":
        st.error(message)
    else:
        st.info(message)

def render_progress_bar(current, target, label):
    """Render a progress bar with label"""
    progress = min((current / target * 100) if target > 0 else 0, 100)
    st.progress(progress / 100, text=f"{label}: {progress:.1f}% complete")
    return progress