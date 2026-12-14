import io
import csv
import pandas as pd
from datetime import date, datetime
import streamlit as st
from frontend.api_client import api_client
from frontend.components.cards import (
    render_header,
    get_emotion_badge_html,
    get_sentiment_badge_html,
    render_ai_suggestion
)
from frontend.config import EMOTION_ICONS, EMOTION_COLORS


def render_journal_view():
    """
    Renders My Journal view.
    Features:
    - Every analysis automatically saves to MySQL
    - Display cards (Emotion, Journal text, Sentiment, Date, Delete button)
    - Search by emotion
    - Search by keyword
    - Sort by latest
    - Responsive layout with professional blue-purple theme
    """
    render_header(
        title="📖 My Journal",
        subtitle="Every reflection and analysis automatically saves to your secure MySQL database.",
        badge="📖 SECURE PERSISTENCE ARCHIVE"
    )

    # -------------------------------------------------------------------
    # 1. Quick Thought Box: Auto-analyzes and auto-saves into MySQL
    # -------------------------------------------------------------------
    exp_open = st.session_state.get("quick_journal_expanded", True)
    with st.expander("✍️ Express a New Reflection (Auto-Analyzed & Saved to MySQL)", expanded=exp_open):
        new_thought = st.text_area(
            "What's on your mind today?",
            placeholder="Type your feelings, reflections, or experiences... Clicking Analyze will classify your emotion and save everything into MySQL automatically.",
            height=120,
            key="quick_journal_input"
        )
        col_s1, col_s2 = st.columns([1.3, 3])
        with col_s1:
            save_clicked = st.button("✨ Analyze & Auto-Save", type="primary", use_container_width=True)

        if save_clicked:
            if not new_thought or not new_thought.strip():
                st.warning("Please enter your thoughts before analyzing.")
            else:
                with st.spinner("Analyzing emotion with DistilBERT & auto-saving to MySQL..."):
                    ok, msg, data = api_client.analyze_emotion(new_thought.strip())
                    if ok and data:
                        st.session_state["journal_latest_result"] = data
                        st.session_state["emotion_result"] = data
                        st.session_state["analyzed_thought"] = new_thought.strip()
                        st.session_state["quick_journal_expanded"] = True
                        # Clear keyword search to ensure new entry is visible in list below
                        if "journal_keyword_search" in st.session_state:
                            st.session_state["journal_keyword_search"] = ""
                        st.toast("✔ Analysis complete and automatically saved to MySQL!", icon="💾")
                        st.success("✔ Analysis complete! Your reflection is saved into MySQL. Live AI results presented below:")
                    else:
                        st.error(f"Error: {msg}")

        # -------------------------------------------------------------------
        # LIVE ANALYSIS RESULTS PRESENTATION (Full 3-Card Grid + Coping Recommendations)
        # -------------------------------------------------------------------
        latest_res = st.session_state.get("journal_latest_result")
        if latest_res:
            res_emo = latest_res.get("primary_emotion") or latest_res.get("emotion") or "Neutral"
            res_conf = latest_res.get("confidence_percentage") or round(float(latest_res.get("confidence", 0.0)) * 100, 1)
            res_sent = latest_res.get("sentiment_label") or latest_res.get("sentiment") or "Neutral"
            if isinstance(res_sent, dict):
                res_sent = res_sent.get("label", "Neutral")
            res_score = latest_res.get("sentiment_score", 0.0)
            if isinstance(res_score, dict):
                res_score = res_score.get("compound", 0.0)
            res_suggs = latest_res.get("suggestions") or []
            detailed_suggs = latest_res.get("detailed_suggestions") or latest_res.get("personalized_suggestions") or []

            emo_low = str(res_emo).lower()
            emo_ico = EMOTION_ICONS.get(emo_low, "🌱")
            emo_col = EMOTION_COLORS.get(emo_low, "#6366f1")

            sent_low = str(res_sent).lower()
            if sent_low == "positive":
                sent_col = "#059669"
                sent_ico = "📈"
            elif sent_low == "negative":
                sent_col = "#dc2626"
                sent_ico = "📉"
            else:
                sent_col = "#475569"
                sent_ico = "⚖️"

            st.markdown("<div style='margin-top: 1.25rem;'></div>", unsafe_allow_html=True)
            st.markdown("#### 📊 Live AI Emotion Assessment Results")

            # 3-Card Metric Summary Grid
            rc1, rc2, rc3 = st.columns(3)

            # 1. EMOTION CARD
            with rc1:
                st.markdown(
                    f"""
                    <div style="background: white; border-radius: 1.15rem; padding: 1.25rem; border: 2px solid {emo_col}; box-shadow: 0 10px 25px -5px rgba(99, 102, 241, 0.12); text-align: center; height: 100%;">
                        <div style="font-size: 0.78rem; font-weight: 800; color: #64748b; text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 0.35rem;">
                            🎭 Detected Emotion
                        </div>
                        <div style="font-size: 3rem; margin: 0.2rem 0;">{emo_ico}</div>
                        <div style="font-size: 1.65rem; font-weight: 800; color: {emo_col};">
                            {res_emo}
                        </div>
                        <div style="font-size: 0.8rem; color: #64748b; margin-top: 0.25rem; font-weight: 600;">
                            Primary Affective State
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            # 2. SENTIMENT CARD
            with rc2:
                st.markdown(
                    f"""
                    <div style="background: white; border-radius: 1.15rem; padding: 1.25rem; border: 1.5px solid rgba(199, 210, 254, 0.7); box-shadow: 0 10px 25px -5px rgba(99, 102, 241, 0.08); text-align: center; height: 100%;">
                        <div style="font-size: 0.78rem; font-weight: 800; color: #64748b; text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 0.35rem;">
                            📊 Sentiment Analysis
                        </div>
                        <div style="font-size: 3rem; margin: 0.2rem 0;">{sent_ico}</div>
                        <div style="font-size: 1.65rem; font-weight: 800; color: {sent_col};">
                            {res_sent}
                        </div>
                        <div style="font-size: 0.88rem; font-weight: 700; color: #1e1b4b; margin-top: 0.25rem;">
                            Compound Score: <b>{res_score:+.2f}</b>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            # 3. CONFIDENCE CARD
            with rc3:
                st.markdown(
                    f"""
                    <div style="background: white; border-radius: 1.15rem; padding: 1.25rem; border: 1.5px solid rgba(199, 210, 254, 0.7); box-shadow: 0 10px 25px -5px rgba(99, 102, 241, 0.08); text-align: center; height: 100%;">
                        <div style="font-size: 0.78rem; font-weight: 800; color: #64748b; text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 0.35rem;">
                            🎯 Model Confidence
                        </div>
                        <div style="font-size: 3rem; margin: 0.2rem 0;">🎯</div>
                        <div style="font-size: 1.65rem; font-weight: 800; color: #4338ca;">
                            {res_conf}%
                        </div>
                        <div style="margin: 0.5rem 0 0.2rem 0;">
                            <div style="background: #e2e8f0; border-radius: 9999px; height: 8px; overflow: hidden;">
                                <div style="background: linear-gradient(90deg, #6366f1, #a855f7); width: {res_conf}%; height: 100%;"></div>
                            </div>
                        </div>
                        <div style="font-size: 0.75rem; color: #64748b; font-weight: 600;">
                            DistilBERT Deep Learning
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            # Recommendations section
            st.markdown("<div style='margin-top: 1rem;'></div>", unsafe_allow_html=True)
            st.markdown("##### 💡 Milestone 3 Personalized Recommendations:")

            # Feedback records storage
            if "feedback_records" not in st.session_state:
                st.session_state["feedback_records"] = {}

            if detailed_suggs:
                ds_cols = st.columns(len(detailed_suggs))
                for s_i, s_obj in enumerate(detailed_suggs):
                    with ds_cols[s_i]:
                        if isinstance(s_obj, dict):
                            s_t = s_obj.get("title", "Action")
                            s_d = s_obj.get("description", "")
                            s_ic = s_obj.get("icon", "✨")
                        else:
                            s_t = str(s_obj)
                            s_d = f"Targeted coping strategy for {res_emo}."
                            s_ic = "✨"

                        c_key = f"j_sugg_{s_i}_{s_t[:8]}"
                        c_stat = st.session_state["feedback_records"].get(c_key)
                        b_style = "border: 1px solid rgba(199, 210, 254, 0.7);"
                        stat_label = ""
                        if c_stat == "accepted":
                            b_style = "border: 2px solid #10b981; background: #f0fdf4;"
                            stat_label = '<div style="color: #047857; font-weight: 700; font-size: 0.78rem;">✅ Accepted</div>'
                        elif c_stat == "rejected":
                            b_style = "border: 2px solid #ef4444; background: #fef2f2;"
                            stat_label = '<div style="color: #b91c1c; font-weight: 700; font-size: 0.78rem;">❌ Rejected</div>'

                        st.markdown(
                            f"""
                            <div style="background: white; border-radius: 0.85rem; padding: 1rem; {b_style} height: 100%;">
                                <div style="font-size: 1.5rem; margin-bottom: 0.25rem;">{s_ic}</div>
                                <div style="font-weight: 800; color: #1e1b4b; font-size: 0.95rem; margin-bottom: 0.25rem;">{s_t}</div>
                                <div style="font-size: 0.82rem; color: #475569; line-height: 1.45; margin-bottom: 0.35rem;">{s_d}</div>
                                {stat_label}
                            </div>
                            """,
                            unsafe_allow_html=True
                        )
                        fb_c1, fb_c2 = st.columns(2)
                        with fb_c1:
                            if st.button("👍 Accept", key=f"j_acc_{c_key}", use_container_width=True):
                                st.session_state["feedback_records"][c_key] = "accepted"
                                api_client.submit_feedback(recommendation=f"{s_t}: {s_d}", feedback="accepted")
                                st.toast(f"✔ Accepted: '{s_t}'", icon="👍")
                                st.rerun()
                        with fb_c2:
                            if st.button("👎 Reject", key=f"j_rej_{c_key}", use_container_width=True):
                                st.session_state["feedback_records"][c_key] = "rejected"
                                api_client.submit_feedback(recommendation=f"{s_t}: {s_d}", feedback="rejected")
                                st.toast(f"Rejected: '{s_t}'", icon="👎")
                                st.rerun()
            elif res_suggs:
                for s_text in res_suggs:
                    st.markdown(f"• **{s_text}**")

            st.markdown(
                """
                <div style="background: #ecfdf5; border: 1.5px solid #a7f3d0; border-radius: 0.75rem; padding: 0.75rem 1rem; margin-top: 1rem; color: #065f46; font-weight: 700; font-size: 0.88rem; display: flex; align-items: center; gap: 0.5rem;">
                    <span>💾</span> Confirmed: Reflection analyzed and auto-saved to your MySQL database! Scroll below to see it in your archive.
                </div>
                """,
                unsafe_allow_html=True
            )

            if st.button("➕ Express Another Reflection", key="btn_clear_journal_result"):
                st.session_state["journal_latest_result"] = None
                st.rerun()

    st.markdown("<div style='margin-top: 1rem;'></div>", unsafe_allow_html=True)

    # -------------------------------------------------------------------
    # 2. Filter & Search Bar
    # -------------------------------------------------------------------
    st.markdown(
        """
        <div style="font-size: 1.15rem; font-weight: 800; color: #1e1b4b; margin-bottom: 0.5rem; display: flex; align-items: center; gap: 0.5rem;">
            <span>🔍</span> Search & Filter Journal Entries
        </div>
        """,
        unsafe_allow_html=True
    )

    f_col1, f_col2, f_col3 = st.columns([2, 1.2, 1.2])

    with f_col1:
        search_query = st.text_input(
            "Search by keyword",
            placeholder="🔍 Search reflection text, title, or topic...",
            key="journal_keyword_search"
        )

    with f_col2:
        emotion_choices = ["All", "Joy", "Fear", "Sadness", "Anger", "Love", "Surprise", "Neutral"]
        selected_emotion = st.selectbox(
            "Search by emotion",
            options=emotion_choices,
            index=0,
            key="journal_emotion_filter"
        )

    with f_col3:
        sort_choices = {
            "Sort by latest (Newest)": "date_desc",
            "Sort by oldest": "date_asc"
        }
        selected_sort = st.selectbox(
            "Sort order",
            options=list(sort_choices.keys()),
            index=0,
            key="journal_sort_order"
        )

    f2_col1, f2_col2, f2_col3 = st.columns([1.2, 1.2, 1.4])
    with f2_col1:
        selected_sentiment = st.selectbox(
            "Filter by sentiment",
            options=["All", "Positive", "Neutral", "Negative"],
            index=0,
            key="journal_sentiment_filter"
        )
    with f2_col2:
        conf_choices = {
            "All Confidence Levels": "",
            "High Confidence (>= 75%)": "high",
            "Uncertain / Low (< 55%)": "uncertain"
        }
        selected_conf_label = st.selectbox(
            "Filter by confidence",
            options=list(conf_choices.keys()),
            index=0,
            key="journal_confidence_filter"
        )
    with f2_col3:
        use_date_range = st.checkbox("Filter by date range", value=False, key="journal_use_date_range")
        start_d_str, end_d_str = None, None
        if use_date_range:
            d_range = st.date_input(
                "Date Range (Start - End)",
                value=(date(2026, 10, 1), date.today()),
                key="journal_date_range_picker"
            )
            if isinstance(d_range, (tuple, list)) and len(d_range) == 2:
                start_d_str = d_range[0].isoformat()
                end_d_str = d_range[1].isoformat()

    # Fetch entries from backend MySQL database
    success, entries = api_client.get_entries(
        search=search_query,
        emotion=selected_emotion if selected_emotion != "All" else "",
        sentiment=selected_sentiment if selected_sentiment != "All" else "",
        start_date=start_d_str,
        end_date=end_d_str,
        confidence=conf_choices[selected_conf_label],
        sort_by=sort_choices[selected_sort]
    )

    # Display filter match status
    is_filtered = (
        bool(search_query.strip())
        or (selected_emotion and selected_emotion != "All")
        or (selected_sentiment and selected_sentiment != "All")
        or bool(conf_choices[selected_conf_label])
        or bool(use_date_range)
    )
    if is_filtered:
        if entries:
            st.markdown(
                f"""
                <div style="background: #ecfdf5; border: 1.5px solid #a7f3d0; border-radius: 0.65rem; padding: 0.6rem 0.9rem; color: #065f46; font-size: 0.88rem; font-weight: 700; margin: 0.35rem 0 1rem 0; display: flex; justify-content: space-between; align-items: center;">
                    <div>✅ <b>{len(entries)}</b> matching record(s) found for filter: <code>keyword='{search_query}' | emotion='{selected_emotion}' | sentiment='{selected_sentiment}'</code></div>
                </div>
                """,
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                f"""
                <div style="background: #fef2f2; border: 1.5px solid #fecaca; border-radius: 0.65rem; padding: 0.6rem 0.9rem; color: #991b1b; font-size: 0.88rem; font-weight: 700; margin: 0.35rem 0 0.5rem 0;">
                    ❌ <b>0 records found</b> matching: <code>keyword='{search_query}' | emotion='{selected_emotion}' | sentiment='{selected_sentiment}'</code>.
                </div>
                """,
                unsafe_allow_html=True
            )
            if st.button("🔄 Reset Filters & Show All Records", key="btn_reset_filters_top"):
                st.session_state["journal_keyword_search"] = ""
                st.session_state["journal_emotion_filter"] = "All"
                st.session_state["journal_sentiment_filter"] = "All"
                st.session_state["journal_confidence_filter"] = "All Confidence Levels"
                st.session_state["journal_use_date_range"] = False
                st.rerun()
    else:
        st.markdown(
            f"""
            <div style="color: #64748b; font-size: 0.88rem; font-weight: 600; margin: 0.25rem 0 1rem 0;">
                Displaying all <b style="color: #4338ca;">{len(entries)}</b> recorded reflections from MySQL database
            </div>
            """,
            unsafe_allow_html=True
        )

    # -------------------------------------------------------------------
    # CSV EXPORT SECTION
    # Columns: Date, Emotion, Sentiment, Journal, Confidence
    # -------------------------------------------------------------------
    if entries:
        with st.expander("📥 Export Filtered Journal to CSV & PDF (Date, Emotion, Sentiment, Journal, Confidence)", expanded=False):
            st.markdown(
                """
                <div style="font-size: 0.88rem; color: #475569; margin-bottom: 0.75rem;">
                    Download your personal reflection archive. The generated CSV contains exactly:
                    <br><code style="color: #4338ca; font-weight: 700;">Date, Emotion, Sentiment, Journal, Confidence</code>
                </div>
                """,
                unsafe_allow_html=True
            )

            # Generate CSV with exact columns
            csv_output = io.StringIO()
            writer = csv.writer(csv_output, quoting=csv.QUOTE_MINIMAL)
            writer.writerow(["Date", "Emotion", "Sentiment", "Journal", "Confidence"])

            preview_rows = []
            for e in entries:
                elog = e.get("analysis") or {}
                d_val = e.get("entry_date", "")
                emo_val = elog.get("primary_emotion") or e.get("emotion") or "Neutral"
                sent_val = elog.get("sentiment_label") or e.get("sentiment") or "Neutral"
                if isinstance(sent_val, dict):
                    sent_val = sent_val.get("label", "Neutral")
                j_val = (e.get("content") or "").replace("\r\n", " ").replace("\n", " ").strip()
                conf = elog.get("confidence_percentage") or elog.get("emotion_confidence") or 0.0
                if isinstance(conf, float) and conf <= 1.0:
                    conf_str = f"{round(conf * 100, 1)}%"
                else:
                    conf_str = f"{conf}%" if "%" not in str(conf) else str(conf)

                writer.writerow([d_val, emo_val, sent_val, j_val, conf_str])
                preview_rows.append({
                    "Date": d_val,
                    "Emotion": emo_val,
                    "Sentiment": sent_val,
                    "Journal": (j_val[:65] + "...") if len(j_val) > 65 else j_val,
                    "Confidence": conf_str
                })

            csv_data_str = csv_output.getvalue()

            # Live Table Preview
            if preview_rows:
                st.dataframe(pd.DataFrame(preview_rows), use_container_width=True, hide_index=True)

            d_col1, d_col2, d_col3 = st.columns([1.5, 1.5, 2])
            ts_file = datetime.now().strftime("%Y%m%d_%H%M%S")
            with d_col1:
                st.download_button(
                    label="📥 Download Journal CSV",
                    data=csv_data_str,
                    file_name=f"moodmentor_journal_{ts_file}.csv",
                    mime="text/csv",
                    type="primary",
                    use_container_width=True
                )
            with d_col2:
                from moodmentor.exporter import generate_pdf_report
                pdf_records = [
                    {
                        "date": e.get("entry_date", ""),
                        "emotion": (e.get("analysis") or {}).get("primary_emotion") or e.get("emotion") or "Neutral",
                        "sentiment": ((e.get("analysis") or {}).get("sentiment") or {}).get("label", "Neutral"),
                        "text": e.get("content", ""),
                        "confidence": (e.get("analysis") or {}).get("emotion_confidence", 0.0),
                        "confidence_percentage": (e.get("analysis") or {}).get("confidence_percentage"),
                        "is_uncertain": float((e.get("analysis") or {}).get("emotion_confidence") or 0.0) < 0.55,
                        "recommendations": (e.get("analysis") or {}).get("coping_suggestion", ""),
                    }
                    for e in entries
                ]
                pdf_bytes = generate_pdf_report(
                    records=pdf_records,
                    title="MoodMentor Filtered Journal Report",
                    user_label="Personal Journal Export",
                )
                st.download_button(
                    label="📄 Download Wellness PDF",
                    data=pdf_bytes,
                    file_name=f"moodmentor_report_{ts_file}.pdf",
                    mime="application/pdf",
                    type="secondary",
                    use_container_width=True
                )

    st.markdown("<div style='margin-bottom: 1.25rem;'></div>", unsafe_allow_html=True)

    # -------------------------------------------------------------------
    # 3. Display Journal Cards
    # Each card contains:
    # - Emotion
    # - Journal text
    # - Sentiment
    # - Date
    # - Delete button
    # -------------------------------------------------------------------
    if not entries:
        if is_filtered:
            st.info(f"💡 No reflections matching keyword '{search_query}' and emotion '{selected_emotion}'. Use the button above to reset your filters.")
        else:
            st.info("No journal reflections found in MySQL yet. Express a thought above to auto-save your first entry to MySQL!")
    else:
        for entry in entries:
            entry_id = entry.get("id")
            title = entry.get("title", "Reflection")
            content = entry.get("content", "")
            entry_date = entry.get("entry_date", "")
            created_at = entry.get("created_at", "")
            elog = entry.get("analysis") or {}

            primary_emo = elog.get("primary_emotion") or entry.get("emotion") or "Neutral"
            confidence_pct = elog.get("confidence_percentage", round(float(elog.get("emotion_confidence", 0.0)) * 100, 1))

            sent_obj = elog.get("sentiment") or {}
            if isinstance(sent_obj, dict):
                sentiment_label = sent_obj.get("label") or entry.get("sentiment", "Neutral")
                sentiment_compound = sent_obj.get("compound", 0.0)
            else:
                sentiment_label = elog.get("sentiment_label") or entry.get("sentiment", "Neutral")
                sentiment_compound = elog.get("sentiment_score", 0.0)

            suggestions = elog.get("suggestions", [])

            emo_lower = str(primary_emo).lower()
            emo_icon = EMOTION_ICONS.get(emo_lower, "🌱")
            emo_color = EMOTION_COLORS.get(emo_lower, "#6366f1")

            display_date = entry_date
            if created_at and len(created_at) >= 16:
                display_date = f"{entry_date} • {created_at[11:16]}"

            # Sentiment styling
            if str(sentiment_label).lower() == "positive":
                sent_color = "#059669"
                sent_bg = "#ecfdf5"
                sent_border = "#a7f3d0"
                sent_icon = "📈"
            elif str(sentiment_label).lower() == "negative":
                sent_color = "#dc2626"
                sent_bg = "#fef2f2"
                sent_border = "#fecaca"
                sent_icon = "📉"
            else:
                sent_color = "#475569"
                sent_bg = "#f8fafc"
                sent_border = "#e2e8f0"
                sent_icon = "⚖️"

            # Suggestion badge pills
            sugg_pills_html = ""
            if suggestions:
                pills = [f'<span class="suggestion-pill">✨ {s}</span>' for s in suggestions]
                sugg_pills_html = f"<div style='margin-top: 0.6rem;'>{''.join(pills)}</div>"

            # Render Card Container
            with st.container():
                st.markdown(
                    f"""
                    <div class="journal-card">
                        <div class="journal-header">
                            <!-- EMOTION & SENTIMENT BADGES -->
                            <div style="display: flex; align-items: center; gap: 0.5rem; flex-wrap: wrap;">
                                <div style="background: {emo_color}18; border: 1.5px solid {emo_color}; color: {emo_color}; font-weight: 800; font-size: 0.92rem; padding: 0.35rem 0.85rem; border-radius: 9999px; display: inline-flex; align-items: center; gap: 0.4rem;">
                                    <span>{emo_icon}</span>
                                    <span>{primary_emo}</span>
                                    <span style="font-size: 0.75rem; opacity: 0.85;">({confidence_pct}%)</span>
                                </div>
                                <div style="background: {sent_bg}; border: 1px solid {sent_border}; color: {sent_color}; font-weight: 700; font-size: 0.82rem; padding: 0.3rem 0.75rem; border-radius: 9999px; display: inline-flex; align-items: center; gap: 0.3rem;">
                                    <span>{sent_icon}</span>
                                    <span>{sentiment_label}</span>
                                    <span>({sentiment_compound:+.2f})</span>
                                </div>
                            </div>
                            <!-- DATE -->
                            <div class="journal-date">
                                📅 <b>{display_date}</b>
                            </div>
                        </div>

                        <!-- JOURNAL TEXT -->
                        <div class="journal-body">
{content}
                        </div>

                        {sugg_pills_html}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                # Card Actions Row (Delete button & Details expander)
                btn_c1, btn_c2 = st.columns([1, 4.5])
                with btn_c1:
                    if st.button("🗑️ Delete", key=f"del_card_{entry_id}", type="secondary", use_container_width=True):
                        with st.spinner("Deleting from MySQL..."):
                            d_ok, d_msg = api_client.delete_entry(entry_id)
                            if d_ok:
                                st.success("Deleted from MySQL.")
                                st.rerun()
                            else:
                                st.error(d_msg)

                with btn_c2:
                    coping_plan = elog.get("coping_suggestion") or elog.get("recommendations")
                    if coping_plan:
                        with st.expander("💡 View Personalized Wellness Plan"):
                            render_ai_suggestion(coping_plan)

                st.markdown("<div style='margin-bottom: 0.85rem;'></div>", unsafe_allow_html=True)
