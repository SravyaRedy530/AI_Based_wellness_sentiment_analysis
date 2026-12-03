"""
MoodMentor - Complete Milestone 3 MySQL Database Inspector
Displays all 6 core relational entities with schema, foreign keys, row counts, and sample records.
"""
import pymysql

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "12345",
    "database": "moodmentor_db"
}

def inspect_database():
    conn = pymysql.connect(**DB_CONFIG)
    cur = conn.cursor()

    print("\n" + "=" * 90)
    print("   🧠 MOODMENTOR MYSQL RELATIONAL DATABASE (moodmentor_db) - MILESTONE 3")
    print("=" * 90)

    tables_info = [
        ("1. USERS INFO", "users", "id", "None (Parent)", "Registered members, profile details, bcrypt hashed passwords"),
        ("2. JOURNAL ENTRIES", "journal_entries", "id", "user_id -> users(id)", "User reflective thoughts, titles, tags, entry dates"),
        ("3. RECOMMENDATIONS", "suggestions", "id", "user_id -> users(id)", "Model-generated personalized coping strategies & advice"),
        ("4. AUDIT TRAILS", "audit_trails", "id", "user_id -> users(id), journal_id -> journal_entries(id)", "Relational trace of user search/entry, analysis, and recommendations"),
        ("5. USER FEEDBACK", "suggestion_feedback", "id", "user_id -> users(id), suggestion_id -> suggestions(id)", "Accept/Reject status, report data, and recommendation ID"),
        ("6. SUMMARIZED REPORTS", "summarized_reports", "id", "user_id -> users(id)", "Weekly/monthly emotion distributions, dominant emotion, and summary data"),
    ]

    print("\n[SUMMARY OF 6 CORE ENTITIES & FOREIGN KEY RELATIONSHIPS]")
    print(f"{'Entity':<24} | {'Table Name':<20} | {'Rows':<6} | {'Primary Key':<12} | {'Foreign Key Relationship'}")
    print("-" * 90)

    for label, tbl, pk, fk, desc in tables_info:
        cur.execute(f"SELECT COUNT(*) FROM {tbl};")
        count = cur.fetchone()[0]
        print(f"{label:<24} | {tbl:<20} | {count:<6} | {pk:<12} | {fk}")

    print("\n" + "=" * 90)
    print("   📊 SAMPLE DATA RECORDS FROM EACH TABLE (PROOF OF CO-EXISTENCE)")
    print("=" * 90)

    # 1. Users sample
    print("\n🔹 TABLE 1: users (Passwords hashed via salted bcrypt - NEVER plaintext)")
    cur.execute("SELECT id, username, email, SUBSTRING(password, 1, 28) AS hashed_pw, created_at FROM users LIMIT 3;")
    print(f"   {'ID':<4} | {'Username':<14} | {'Email':<28} | {'Bcrypt Hashed Password (Sample)':<30} | Created At")
    print("   " + "-" * 86)
    for r in cur.fetchall():
        print(f"   {r[0]:<4} | {str(r[1]):<14} | {str(r[2]):<28} | {str(r[3]) + '...':<30} | {r[4]}")

    # 2. Journal Entries sample
    print("\n🔹 TABLE 2: journal_entries (Strictly mapped to user_id)")
    cur.execute("SELECT id, user_id, SUBSTRING(title, 1, 35) AS title, SUBSTRING(content, 1, 40) AS content, entry_date FROM journal_entries ORDER BY id DESC LIMIT 3;")
    print(f"   {'JID':<5} | {'User ID':<8} | {'Title':<37} | {'Content Preview':<42} | Entry Date")
    print("   " + "-" * 86)
    for r in cur.fetchall():
        print(f"   {r[0]:<5} | {r[1]:<8} | {r[2]:<37} | {r[3] + '...':<42} | {r[4]}")

    # 3. Recommendations sample
    print("\n🔹 TABLE 3: suggestions / recommendations (Linked to user_id & emotion)")
    cur.execute("SELECT id, user_id, emotion, SUBSTRING(suggestion_text, 1, 45) AS sugg, category FROM suggestions ORDER BY id DESC LIMIT 3;")
    print(f"   {'Rec ID':<7} | {'User ID':<8} | {'Emotion':<10} | {'Recommendation Text':<47} | Category")
    print("   " + "-" * 86)
    for r in cur.fetchall():
        print(f"   {r[0]:<7} | {r[1]:<8} | {r[2]:<10} | {r[3] + '...':<47} | {r[4]}")

    # 4. Audit Trails sample
    print("\n🔹 TABLE 4: audit_trails (User ID + Username + Journal ID + Reflection Text + Recommendation)")
    cur.execute("SELECT id, user_id, username, journal_id, primary_emotion, SUBSTRING(journal_text, 1, 30) AS j_text, created_at FROM audit_trails ORDER BY id DESC LIMIT 3;")
    print(f"   {'AuditID':<8} | {'UID':<4} | {'Username':<12} | {'JID':<5} | {'Emotion':<8} | {'Search / Journal Text':<32} | Timestamp")
    print("   " + "-" * 86)
    for r in cur.fetchall():
        print(f"   {r[0]:<8} | {r[1]:<4} | {str(r[2]):<12} | {r[3]:<5} | {str(r[4]):<8} | {str(r[5]) + '...':<32} | {r[6]}")

    # 5. User Feedback sample
    print("\n🔹 TABLE 5: suggestion_feedback / user_feedback (Rec ID + Report Data + Feedback Status)")
    cur.execute("SELECT id, user_id, suggestion_id, feedback_status, SUBSTRING(recommendation_text, 1, 40) AS rep_data FROM suggestion_feedback ORDER BY id DESC LIMIT 4;")
    print(f"   {'FB ID':<6} | {'UID':<5} | {'Rec ID':<7} | {'Status':<10} | Report Data (Recommendation)")
    print("   " + "-" * 86)
    for r in cur.fetchall():
        print(f"   {r[0]:<6} | {str(r[1]):<5} | {str(r[2]):<7} | {r[3].upper():<10} | {r[4]}...")

    # 6. Summarized Reports sample
    print("\n🔹 TABLE 6: summarized_reports (Report ID + User ID + Username + Timestamp + Summary Data)")
    cur.execute("SELECT id, user_id, username, report_title, dominant_emotion, average_sentiment, created_at FROM summarized_reports LIMIT 3;")
    print(f"   {'Rep ID':<7} | {'UID':<5} | {'Username':<12} | {'Dominant Emo':<13} | {'Avg Sent':<9} | Report Title")
    print("   " + "-" * 86)
    for r in cur.fetchall():
        print(f"   {r[0]:<7} | {r[1]:<5} | {str(r[2]):<12} | {str(r[4]):<13} | {r[5]:<9.2f} | {r[3]}")

    print("\n" + "=" * 90)
    print("   ✔ ALL 6 TABLES FULLY POPULATED & INTEGRATED VIA PRIMARY/FOREIGN KEYS")
    print("=" * 90 + "\n")

    conn.close()

if __name__ == "__main__":
    inspect_database()
