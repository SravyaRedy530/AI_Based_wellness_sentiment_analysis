"""
MoodMentor - Standalone Admin Dashboard Application (Milestone 3)
Dedicated standalone dashboard for platform supervisors and mentors.
Shows user adoption, DistilBERT SLA telemetry, recommendation acceptance formulas,
and the complete relational audit trails and feedback ledgers.
"""
import os
import sys
import streamlit as st

# Ensure project root is available in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from frontend.views.insights_view import render_admin_dashboard_content
from frontend.api_client import api_client

# Streamlit Configuration
st.set_page_config(
    page_title="Separate Admin Dashboard - MoodMentor",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load CSS
css_path = os.path.join(os.path.dirname(__file__), "assets", "styles.css")
if os.path.exists(css_path):
    with open(css_path, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Auto-authenticate session for backend API access
if not st.session_state.get("token"):
    try:
        ok, msg, data = api_client.login("sravya530", "123456")
        if ok and data:
            st.session_state["token"] = data.get("access_token")
            st.session_state["user"] = data.get("user")
    except Exception:
        pass

# Sidebar
with st.sidebar:
    st.markdown(
        """
        <div style="text-align: center; padding: 1.25rem 0 1rem 0; border-bottom: 1px solid rgba(139, 92, 246, 0.25); margin-bottom: 1.25rem;">
            <div style="font-size: 2.2rem; margin-bottom: 0.25rem;">🛡️</div>
            <h2 style="margin: 0; font-size: 1.45rem; font-weight: 800; background: linear-gradient(135deg, #60a5fa 0%, #c084fc 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                Admin Portal
            </h2>
            <div style="font-size: 0.78rem; color: #a5b4fc; font-weight: 600; letter-spacing: 0.05em; text-transform: uppercase; margin-top: 0.2rem;">
                MoodMentor Enterprise
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div style="background: rgba(99, 102, 241, 0.2); border: 1.5px solid rgba(168, 85, 247, 0.45); border-radius: 0.85rem; padding: 0.9rem; margin-bottom: 1.25rem;">
            <div style="font-size: 0.75rem; font-weight: 800; color: #c7d2fe; text-transform: uppercase; margin-bottom: 0.35rem;">
                🛡️ SUPERVISOR MODE
            </div>
            <div style="font-size: 0.78rem; color: #e2e8f0; line-height: 1.4;">
                Milestone 3 Relational Database Oversight & DistilBERT Telemetry.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("### 🔍 Quick Jump")
    st.markdown("- 📊 **Platform Adoption & KPI Cards**")
    st.markdown("- 📈 **Recommendation Acceptance Rate**")
    st.markdown("- ⚡ **API Response Time & Latency**")
    st.markdown("- 📋 **Audit Trails Ledger**")
    st.markdown("- 💬 **User Feedback Archive**")

    st.markdown("---")
    st.markdown(
        """
        <div style="font-size: 0.72rem; color: #94a3b8; text-align: center;">
            Connected to <b>moodmentor_db (MySQL)</b><br>
            REST API Port: <b>5000</b>
        </div>
        """,
        unsafe_allow_html=True
    )

# Render Full Standalone Admin Dashboard Content
render_admin_dashboard_content()
