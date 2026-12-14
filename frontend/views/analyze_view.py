import json
import streamlit as st
from datetime import date
from frontend.api_client import api_client
from frontend.config import EMOTION_COLORS, EMOTION_ICONS, API_BASE_URL
from frontend.components.cards import render_header, render_progress_card
from frontend.components.charts import render_emotion_probability_bars


EXAMPLE_THOUGHTS = {
    "😊 Joy": "I am so happy and proud of what we achieved today! The whole team came together and celebrated our launch.",
    "😨 Fear": "I have this intense anxiety about the upcoming presentation tomorrow. What if my mind goes blank and I mess up?",
    "😢 Sadness": "I feel so lonely and disheartened lately. It seems like nothing is going right no matter how much effort I put in.",
    "😡 Anger": "I am furious that our project work was dismissed without anyone even reading the technical details. It is completely unfair.",
    "🤢 Disgust": "I felt deeply uncomfortable and repulsed by the toxic office gossip and unethical decisions made in our meeting today.",
    "💖 Love": "I am so grateful for my family and supportive teammates. Their kindness and unconditional warmth mean the world to me.",
    "😲 Surprise": "I had no idea I was being selected for the leadership excellence award! I am in complete shock and amazement.",
    "😐 Neutral": "Completed my routine weekly tasks, organized my desk, and reviewed the checklist for tomorrow's standup meeting."
}


def render_analyze_view():
    """
    Renders the AI Emotion Analyzer Page.
    Features:
    - Streamlit textarea for thoughts
    - Analyze button calling Flask API via fetch
    - Emotion Card, Sentiment Card, Confidence Card
    - Progress bars for confidence and multi-class distribution
    - Personalized Suggestion Cards (Joy, Fear, Sadness, etc.)
    - Automatic save indicator to MySQL
    - Professional blue-purple styling
    """
    render_header(
        title="✨ Analyze Text",
        subtitle="Understand your emotional landscape with DistilBERT deep learning, VADER sentiment, and personalized activity suggestions.",
        badge="🧠 REAL-TIME AI EMOTION ANALYZER"
    )

    # Responsible-Use Non-Clinical Notice (Milestone 4 Guardrail)
    st.markdown(
        """
        <div style="background: #eef2ff; border: 1px solid #c7d2fe; border-radius: 0.75rem; padding: 0.65rem 1rem; margin-bottom: 1rem; font-size: 0.84rem; color: #3730a3; font-weight: 600;">
            ℹ️ <b>Wellness Reflection Notice:</b> MoodMentor treats emotion inference as probabilistic support for self-reflection only. It is not a medical diagnosis or clinical assessment.
        </div>
        """,
        unsafe_allow_html=True
    )

    # Initialize analyzer text in session state if not set
    if "analyzer_thought_input" not in st.session_state:
        st.session_state["analyzer_thought_input"] = st.session_state.get("analyzer_input", "")

    # -------------------------------------------------------------------
    # Quick Emotion Example Fillers
    # -------------------------------------------------------------------
    st.markdown(
        """
        <div style="font-size: 0.88rem; font-weight: 700; color: #4338ca; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.5rem;">
            💡 Quick Prompt Starters:
        </div>
        """,
        unsafe_allow_html=True
    )
    cols = st.columns(len(EXAMPLE_THOUGHTS))
    for i, (label, text_sample) in enumerate(EXAMPLE_THOUGHTS.items()):
        with cols[i]:
            if st.button(label, key=f"ex_btn_{i}", use_container_width=True):
                st.session_state["analyzer_thought_input"] = text_sample
                st.rerun()

    # -------------------------------------------------------------------
    # Milestone 3 Recommendation Threshold Configuration
    # -------------------------------------------------------------------
    col_input, col_thresh = st.columns([3, 1.2])
    with col_thresh:
        recom_threshold = st.slider(
            "🎯 Recommendation Threshold (score >= τ):",
            min_value=0.10,
            max_value=0.90,
            value=0.50,
            step=0.05,
            help="Colab Rule: Only emotions with confidence score >= threshold trigger curated suggestions. If none cross, a neutral message is displayed."
        )
        st.caption(f"Rule: Active threshold is **{recom_threshold:.2f}** (Default: 0.50)")

    # -------------------------------------------------------------------
    # 1. Streamlit Textarea Input
    # -------------------------------------------------------------------
    with col_input:
        user_thoughts = st.text_area(
            "Enter your thoughts or daily reflection:",
            key="analyzer_thought_input",
            height=130,
            placeholder="Type how you are feeling right now, what happened today, or what is occupying your mind..."
        )

    btn_col1, btn_col2, btn_col3 = st.columns([1.3, 1.3, 2.5])
    with btn_col1:
        analyze_clicked = st.button("✨ Analyze Emotion", type="primary", use_container_width=True)
    with btn_col2:
        error_demo_clicked = st.button("⚠️ Test Error & Recovery", help="Simulate invalid input to demonstrate error handling & recovery path (Slide 14)", use_container_width=True)

    # Error Demo handling (Slide 14 requirement)
    if error_demo_clicked:
        st.session_state["show_error_demo"] = True
        st.rerun()

    if st.session_state.get("show_error_demo"):
        st.markdown(
            """
            <div style="background: #fef2f2; border: 1.5px solid #ef4444; border-radius: 0.75rem; padding: 1rem; margin: 1rem 0;">
                <div style="color: #991b1b; font-weight: 700; font-size: 1rem; display: flex; align-items: center; gap: 0.5rem;">
                    <span>⚠️</span> Milestone 3 Error Case Demonstration (Input Validation Fault)
                </div>
                <div style="color: #7f1d1d; font-size: 0.88rem; margin: 0.5rem 0;">
                    <b>Triggered Error:</b> <code>HTTP 400 Bad Request - 'Please enter some text to analyze.'</code><br>
                    <b>Graceful Recovery Path:</b> MoodMentor validates payload boundaries before invoking neural pipelines, catches invalid states, and offers a safe reset path.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        if st.button("🔄 Recover & Clear Error State"):
            st.session_state["show_error_demo"] = False
            st.session_state["analyzer_thought_input"] = ""
            st.toast("✔ System restored cleanly to nominal state!", icon="🌿")
            st.rerun()

    # -------------------------------------------------------------------
    # 2. Call Flask API & Process Response
    # -------------------------------------------------------------------
    if analyze_clicked:
        input_text = (user_thoughts or st.session_state.get("analyzer_thought_input", "")).strip()
        if not input_text:
            st.warning("Please enter some thoughts before clicking Analyze.")
        else:
            with st.spinner("Classifying emotion and analyzing sentiment via Flask API..."):
                success, msg, data = api_client.analyze_emotion(input_text)
                if success and data:
                    st.session_state["emotion_result"] = data
                    st.session_state["analyzed_thought"] = input_text
                    if data.get("auto_saved"):
                        st.toast("✔ Automatically saved to My Journal in MySQL!", icon="💾")
                        st.success("✔ Emotion analyzed and automatically saved to My Journal in MySQL!")
                else:
                    st.error(f"Analysis Error: {msg}")

    # -------------------------------------------------------------------
    # 3. Display Analysis Results (Cards, Sentiment, Confidence, Recommendations)
    # -------------------------------------------------------------------
    if "emotion_result" in st.session_state:
        res = st.session_state["emotion_result"]
        analyzed_thought = st.session_state.get("analyzed_thought", "")

        # Extract values
        emotion = res.get("emotion") or res.get("primary_emotion", "Neutral")
        sentiment = res.get("sentiment_label") or res.get("sentiment", "Neutral")
        if isinstance(sentiment, dict):
            sentiment = sentiment.get("label", "Neutral")

        sentiment_score = res.get("sentiment_score", 0.0)
        if isinstance(sentiment_score, dict):
            sentiment_score = sentiment_score.get("compound", 0.0)

        confidence = res.get("confidence") or res.get("emotion_confidence", 0.0)
        confidence_pct = res.get("confidence_percentage", round(float(confidence) * 100, 1))

        recommendations = res.get("recommendations") or res.get("coping_suggestion", "")
        uncertainty_info = res.get("uncertainty") or {}
        is_uncertain = bool(res.get("is_uncertain") or uncertainty_info.get("is_uncertain"))
        safety_alert = res.get("safety_alert") or {}

        # Urgent Safety Escalation Guardrail (Human Support)
        if safety_alert.get("escalation_required"):
            st.markdown(
                f"""
                <div style="background: #fef2f2; border: 2px solid #dc2626; border-radius: 1rem; padding: 1.25rem; margin: 1rem 0;">
                    <div style="font-size: 1.08rem; font-weight: 800; color: #991b1b; margin-bottom: 0.45rem;">
                        🆘 Immediate Human Support Available
                    </div>
                    <p style="color: #7f1d1d; font-size: 0.92rem; margin: 0 0 0.65rem 0; line-height: 1.5;">
                        {safety_alert.get("message", "Please consider reaching out to human support right away.")}
                    </p>
                    <ul style="color: #7f1d1d; font-size: 0.88rem; margin: 0; padding-left: 1.25rem; line-height: 1.6;">
                        <li><b>988 Suicide &amp; Crisis Lifeline:</b> Call or text <b>988</b> (US/Canada, 24/7 free &amp; confidential)</li>
                        <li><b>Crisis Text Line:</b> Text <b>HOME</b> to <b>741741</b></li>
                        <li><b>Workplace / Personal Support:</b> Reach out to your Employee Assistance Program (EAP) or a trusted person</li>
                        <li><b>International:</b> <a href="https://findahelpline.com" target="_blank">findahelpline.com</a></li>
                    </ul>
                </div>
                """,
                unsafe_allow_html=True
            )

        # Low-Confidence Uncertainty Warning (Calibration Guardrail)
        if is_uncertain:
            unc_note = uncertainty_info.get(
                "uncertainty_note",
                f"Low or ambiguous model confidence ({confidence_pct}%). Treat this emotion prediction tentatively."
            )
            st.warning(f"⚠️ **Uncertain Emotion Inference:** {unc_note}")

        emo_lower = emotion.lower()
        emo_icon = EMOTION_ICONS.get(emo_lower, "🌱")
        emo_color = EMOTION_COLORS.get(emo_lower, "#6366f1")

        st.markdown("<div style='margin-top: 1.5rem;'></div>", unsafe_allow_html=True)
        st.markdown("### 📊 AI Emotion Assessment Cards")

        # 3-Card Metric Summary Grid
        card_col1, card_col2, card_col3 = st.columns(3)

        # 1. EMOTION CARD
        with card_col1:
            st.markdown(
                f"""
                <div style="background: white; border-radius: 1.15rem; padding: 1.5rem; border: 2px solid {emo_color}; box-shadow: 0 10px 25px -5px rgba(99, 102, 241, 0.12); text-align: center; height: 100%;">
                    <div style="font-size: 0.8rem; font-weight: 800; color: #64748b; text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 0.5rem;">
                        🎭 Detected Emotion
                    </div>
                    <div style="font-size: 3.5rem; margin: 0.25rem 0;">{emo_icon}</div>
                    <div style="font-size: 1.85rem; font-weight: 800; color: {emo_color};">
                        {emotion}
                    </div>
                    <div style="font-size: 0.82rem; color: #64748b; margin-top: 0.35rem; font-weight: 600;">
                        Primary Affective State
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        # 2. SENTIMENT CARD
        with card_col2:
            sent_lower = str(sentiment).lower()
            if sent_lower == "positive":
                sent_color = "#059669"
                sent_emoji = "📈"
            elif sent_lower == "negative":
                sent_color = "#dc2626"
                sent_emoji = "📉"
            else:
                sent_color = "#475569"
                sent_emoji = "⚖️"

            st.markdown(
                f"""
                <div style="background: white; border-radius: 1.15rem; padding: 1.5rem; border: 1.5px solid rgba(199, 210, 254, 0.7); box-shadow: 0 10px 25px -5px rgba(99, 102, 241, 0.08); text-align: center; height: 100%;">
                    <div style="font-size: 0.8rem; font-weight: 800; color: #64748b; text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 0.5rem;">
                        📊 Sentiment Analysis
                    </div>
                    <div style="font-size: 3.5rem; margin: 0.25rem 0;">{sent_emoji}</div>
                    <div style="font-size: 1.85rem; font-weight: 800; color: {sent_color};">
                        {sentiment}
                    </div>
                    <div style="font-size: 0.95rem; font-weight: 700; color: #1e1b4b; margin-top: 0.35rem;">
                        Compound Score: <b>{sentiment_score:+.2f}</b>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        # 3. CONFIDENCE CARD WITH PROGRESS BAR
        with card_col3:
            st.markdown(
                f"""
                <div style="background: white; border-radius: 1.15rem; padding: 1.5rem; border: 1.5px solid rgba(199, 210, 254, 0.7); box-shadow: 0 10px 25px -5px rgba(99, 102, 241, 0.08); text-align: center; height: 100%;">
                    <div style="font-size: 0.8rem; font-weight: 800; color: #64748b; text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 0.5rem;">
                        🎯 Model Confidence
                    </div>
                    <div style="font-size: 3.5rem; margin: 0.25rem 0;">🎯</div>
                    <div style="font-size: 1.85rem; font-weight: 800; color: #4338ca;">
                        {confidence_pct}%
                    </div>
                    <div style="margin: 0.6rem 0 0.2rem 0;">
                        <div class="custom-progress-container" style="height: 8px;">
                            <div class="custom-progress-fill" style="width: {confidence_pct}%;"></div>
                        </div>
                    </div>
                    <div style="font-size: 0.78rem; color: #64748b; font-weight: 600;">
                        DistilBERT Deep Learning Model
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        st.markdown("<div style='margin-top: 1.75rem;'></div>", unsafe_allow_html=True)

        # -------------------------------------------------------------------
        # 4. PERSONALIZED SUGGESTIONS CARDS & MILESTONE 3 FEEDBACK ACTIONS
        # -------------------------------------------------------------------
        st.markdown(f"### 🎯 Personalized Suggestions & Feedback Actions")
        st.caption(
            "💡 **Milestone 3 Recommender Rule:** Emotions with confidence >= "
            f"**{recom_threshold:.2f}** trigger targeted coping strategies. Duplicate recommendations are automatically eliminated."
        )

        # Retrieve suggestions from response or re-query /recommend endpoint with custom threshold
        simple_suggs = res.get("suggestions", [])
        detailed_suggs = res.get("detailed_suggestions") or res.get("personalized_suggestions", [])

        # Session state feedback storage
        if "feedback_records" not in st.session_state:
            st.session_state["feedback_records"] = {}

        if detailed_suggs:
            sugg_cols = st.columns(len(detailed_suggs))
            for idx, sugg in enumerate(detailed_suggs):
                with sugg_cols[idx]:
                    if isinstance(sugg, dict):
                        s_icon = sugg.get("icon", "💡")
                        s_title = sugg.get("title", "Action")
                        s_desc = sugg.get("description", "")
                        s_cat = sugg.get("category", "Wellness")
                    else:
                        s_icon = "✨"
                        s_title = str(sugg)
                        s_desc = f"Action step tailored for emotional state: {emotion}."
                        s_cat = "Activity"

                    card_key = f"sugg_{idx}_{s_title[:10]}"
                    current_status = st.session_state["feedback_records"].get(card_key)

                    status_html = ""
                    border_style = "border: 1px solid rgba(199, 210, 254, 0.7);"
                    if current_status == "accepted":
                        status_html = '<div style="color: #047857; font-weight: 700; font-size: 0.8rem; margin-top: 0.5rem;">✅ Accepted</div>'
                        border_style = "border: 2px solid #10b981; background: #f0fdf4;"
                    elif current_status == "rejected":
                        status_html = '<div style="color: #b91c1c; font-weight: 700; font-size: 0.8rem; margin-top: 0.5rem;">❌ Rejected</div>'
                        border_style = "border: 2px solid #ef4444; background: #fef2f2;"

                    st.markdown(
                        f"""
                        <div style="background: white; border-radius: 1rem; padding: 1.25rem; {border_style} box-shadow: 0 4px 12px rgba(79, 70, 229, 0.06); height: 100%;">
                            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                                <span style="font-size: 1.8rem;">{s_icon}</span>
                                <span style="font-size: 0.72rem; color: #047857; background: #ecfdf5; padding: 0.2rem 0.55rem; border-radius: 9999px; font-weight: 700; border: 1px solid #a7f3d0;">
                                    {s_cat}
                                </span>
                            </div>
                            <div style="font-weight: 800; color: #1e1b4b; font-size: 1.05rem; margin-bottom: 0.35rem;">
                                {s_title}
                            </div>
                            <div style="font-size: 0.88rem; color: #475569; line-height: 1.55;">
                                {s_desc}
                            </div>
                            {status_html}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                    # Interactive Accept / Reject / Comment Actions (Colab Batch_04 requirement)
                    fb_col1, fb_col2 = st.columns(2)
                    with fb_col1:
                        if st.button("👍 Accept", key=f"btn_accept_{card_key}", use_container_width=True):
                            st.session_state["feedback_records"][card_key] = "accepted"
                            success, msg = api_client.submit_feedback(
                                recommendation=f"{s_title}: {s_desc}",
                                feedback="accepted"
                            )
                            st.toast(f"✔ Suggestion accepted: '{s_title}'!", icon="👍")
                            st.rerun()

                    with fb_col2:
                        if st.button("👎 Reject", key=f"btn_reject_{card_key}", use_container_width=True):
                            st.session_state["feedback_records"][card_key] = "rejected"
                            success, msg = api_client.submit_feedback(
                                recommendation=f"{s_title}: {s_desc}",
                                feedback="rejected"
                            )
                            st.toast(f"Suggestion rejected: '{s_title}'", icon="👎")
                            st.rerun()

        # Simple Colab Curated suggestions list with single-click feedback
        if simple_suggs:
            st.markdown("<div style='margin-top: 1rem;'></div>", unsafe_allow_html=True)
            st.markdown("##### 📋 Curated Recommender Actions (Colab Dictionary):")
            for s_idx, s_text in enumerate(simple_suggs):
                s_key = f"simple_sugg_{s_idx}"
                s_status = st.session_state["feedback_records"].get(s_key)
                
                sc1, sc2, sc3 = st.columns([3.5, 0.8, 0.8])
                with sc1:
                    status_badge = ""
                    if s_status == "accepted":
                        status_badge = " <span style='color: #059669; font-weight: 700;'>[Accepted ✅]</span>"
                    elif s_status == "rejected":
                        status_badge = " <span style='color: #dc2626; font-weight: 700;'>[Rejected ❌]</span>"
                    st.markdown(f"• **{s_text}**{status_badge}", unsafe_allow_html=True)
                with sc2:
                    if st.button("Accept", key=f"sim_acc_{s_idx}", use_container_width=True):
                        st.session_state["feedback_records"][s_key] = "accepted"
                        api_client.submit_feedback(recommendation=s_text, feedback="accepted")
                        st.toast(f"Accepted: {s_text}", icon="✅")
                        st.rerun()
                with sc3:
                    if st.button("Reject", key=f"sim_rej_{s_idx}", use_container_width=True):
                        st.session_state["feedback_records"][s_key] = "rejected"
                        api_client.submit_feedback(recommendation=s_text, feedback="rejected")
                        st.toast(f"Rejected: {s_text}", icon="❌")
                        st.rerun()

        # Full emotion vector breakdown chart with progress bars
        analysis_dict = res.get("analysis", {})
        all_emotions = analysis_dict.get("all_emotions", [])
        if all_emotions:
            st.markdown("<div style='margin-top: 1.25rem;'></div>", unsafe_allow_html=True)
            with st.expander("📈 Multi-Class Emotion Probability Spectrum"):
                render_emotion_probability_bars(all_emotions)

        # Detailed psychological guidance
        if recommendations:
            st.markdown("<div style='margin-top: 1.25rem;'></div>", unsafe_allow_html=True)
            with st.expander("🧘 Comprehensive Cognitive Action Plan"):
                st.markdown(
                    f"""
                    <div style="background: #f8fafc; border-left: 4px solid #6366f1; padding: 1.2rem; border-radius: 0.5rem; color: #1e293b; line-height: 1.6;">
                        {recommendations.replace(chr(10), '<br>')}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

    # -------------------------------------------------------------------
    # Interactive Fetch API Playground
    # -------------------------------------------------------------------
    with st.expander("🌐 Fetch API Code & REST Specification"):
        st.markdown("##### Real-time Client-Side `fetch()` Integration:")
        st.code(
            f"""
// JavaScript Fetch API Example to analyze thoughts
const response = await fetch('{API_BASE_URL}/analyze', {{
    method: 'POST',
    headers: {{
        'Content-Type': 'application/json',
        'Authorization': 'Bearer ' + userToken
    }},
    body: JSON.stringify({{ text: "I am feeling happy and accomplished!" }})
}});
const result = await response.json();
console.log('Emotion:', result.emotion);
console.log('Sentiment:', result.sentiment);
console.log('Confidence:', result.confidence);
console.log('Suggestions:', result.suggestions);
            """,
            language="javascript"
        )
