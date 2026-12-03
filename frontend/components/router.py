import streamlit as st
from frontend.api_client import api_client
from frontend.views import (
    render_dashboard_view,
    render_analyze_view,
    render_journal_view,
    render_insights_view,
    render_admin_dashboard_view,
    render_profile_view,
    render_export_view
)


def render_routed_page(selected_page: str):
    """
    Renders the appropriate view based on the selected navigation radio button.
    Ensures seamless routing across both single-page (app.py) and multi-page runs.
    Auto-initializes session if running detached page view.
    """
    # Ensure active session token exists so requests to Flask backend are authenticated
    if not st.session_state.get("token"):
        try:
            ok, msg, data = api_client.login("sravya530", "123456")
            if ok and data:
                st.session_state["token"] = data.get("access_token")
                st.session_state["user"] = data.get("user")
        except Exception:
            pass

    st.session_state["current_page"] = selected_page

    if selected_page in ["Overview", "🏠 Overview", "🏠 Dashboard"]:
        render_dashboard_view()
    elif selected_page in ["Analyze Text", "✨ Analyze Text", "⚡ Analyze Emotion"]:
        render_analyze_view()
    elif selected_page in ["My Journal", "📖 My Journal", "📖 Journal"]:
        render_journal_view()
    elif selected_page in ["Insights", "📊 Insights", "📊 Emotion Insights"]:
        render_insights_view()
    elif selected_page in ["Admin Dashboard", "🛡️ Admin Dashboard", "🛡️ Admin Analytics"]:
        render_admin_dashboard_view()
    elif selected_page in ["My Profile", "👤 My Profile", "👤 User Profile"]:
        render_profile_view()
    elif selected_page in ["Export", "📥 Export Journal (CSV)"]:
        render_export_view()
    else:
        render_dashboard_view()
