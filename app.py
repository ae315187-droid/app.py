# ============================================================
# 📖 منصة أهل القرآن - منصة مجانية بالكامل
# الصلاحيات الكاملة للمدير فقط، والطالب والمساعد صلاحيات محدودة
# ============================================================

import hashlib
import re
from datetime import date

import gspread
import pandas as pd
import streamlit as st
from google.oauth2.service_account import Credentials

# ============================================================
# 1) إعدادات الصفحة والشكل المبهج للأطفال
# ============================================================

st.set_page_config(page_title="منصة أهل القرآن", page_icon="📖", layout="wide")

st.markdown(
    """
    <style>
    .stApp{direction:rtl;text-align:right;background:linear-gradient(180deg,#e3f2fd,#fff8e7 55%,#e8f5e9)}
    section[data-testid='stSidebar']{direction:rtl;text-align:right;background:#1b5e20}
    section[data-testid='stSidebar'] *{color:white !important}
    div[data-testid='stMetric']{background:white;border:2px solid #c8a415;border-radius:16px;padding:14px}
    .hero{background:linear-gradient(90deg,#1b5e20,#2e7d32);color:white;padding:24px;border-radius:20px;text-align:center;margin-bottom:16px;position:relative;z-index:1}
    .hero h1{color:#ffd54f;margin:0}
    .quote{background:white;border-right:6px solid #c8a415;border-radius:14px;padding:16px;font-size:20px;text-align:center;margin-bottom:16px;position:relative;z-index:1}
    .badge{display:inline-block;background:#fff3cd;border:2px solid #c8a415;border-radius:999px;padding:6px 14px;margin:4px;font-weight:bold}
    .sky{position:fixed;inset:0;pointer-events:none;z-index:0;overflow:hidden}
    .bird{position:absolute;font-size:34px;animation:fly 22s linear infinite}
    .bird2{top:12%;animation-duration:30s;animation-delay:-10s;font-size:26px}
    .bird3{top:20%;animation-duration:26s;animation-delay:-18s;font-size:22px}
    .butterfly{position:absolute;font-size:28px;animation:flutter 9s ease-in-out infinite alternate}
    .sun{position:absolute;top:14px;left:18px;font-size:54px;animation:spin 24s linear infinite}
    .cloud{position:absolute;font-size:52px;opacity:.85;animation:drift 40s linear infinite}
    .garden{position:fixed;bottom:0;left:0;right:0;font-size:40px;text-align:center;pointer-events:none;z-index:0;letter-spacing:10px}
    .garden span{display:inline-block;animation:sway 3s ease-in-out infinite alternate}
    @keyframes fly{from{right:-60px}to{right:105%}}
    @keyframes drift{from{left:-90px}to{left:105%}}
    @keyframes flutter{from{transform:translate(0,0) rotate(-8deg)}to{transform:translate(60px,-46px) rotate(10deg)}}
    @keyframes sway{from{transform:rotate(-4deg)}to{transform:rotate(4deg)}}
    @keyframes spin{from{transform:rotate(0)}to{transform:rotate(360deg)}}
    .stButton>button,.stFormSubmitButton>button{font-size:20px !important;padding:12px 26px !important;border-radius:999px !important;font-weight:bold !important}
    input{font-size:19px !important}
    #MainMenu,footer{visibility:hidden}
    </style>

    <div class="sky">
        <div class="sun">☀️</div>
        <div class="cloud" style="top:8%">☁️</div>
        <div class="cloud" style="top:16%;animation-delay:-22s">☁️</div>
        <div class="bird" style="top:6%">🕊️</div>
        <div class="bird bird2">🐦</div>
        <div class="bird bird3">🕊️</div>
        <div class="butterfly" style="bottom:16%;right:8%">🦋</div>
        <div class="butterfly" style="bottom:24%;left:10%;animation-delay:-4s">🦋</div>
    </div>
    <div class="garden">
        <span>🌳</span><span>🌸</span><span>🌴</span><span>🌼</span><span>🌷</span>
        <span>🌳</span><span>🌻</span><span>🌴</span><span>🌺</span><span>🌲</span>
    </div>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# 2) البيانات الثابتة: المجموعات والسور والقراء والتحفيز
# ============================================================

GROUPS = ["مجموعة السبت والثلاثاء", "مجموعة الأحد والخميس"]
GROUP_DAYS = {GROUPS[0]: [5, 1], GROUPS[1]: [6, 3]}
DAY_NAMES = {5: "السبت", 6: "الأحد", 0: "الاثنين", 1: "الثلاثاء",
             2: "الأربعاء", 3: "الخميس", 4: "الجمعة"}

SURAHS = [
    "الفاتحة", "البقرة", "آل عمران", "النساء", "المائدة", "الأنعام", "الأعراف",
    "الأنفال", "التوبة", "يونس", "هود", "يوسف", "الرعد", "إبراهيم", "الحجر",
    "النحل", "الإسراء", "الكهف", "مريم", "طه", "الأنبياء", "الحج", "المؤمنون",
    "النور", "الفرقان", "الشعراء", "النمل", "القصص", "العنكبوت", "الروم",
    "لقمان", "السجدة", "الأحزاب", "سبأ", "فاطر", "يس", "الصافات", "ص",
    "الزمر", "غافر", "فصلت", "الشورى", "الزخرف", "الدخان", "الجاثية",
    "الأحقاف", "محمد", "الفتح", "الحجرات", "ق", "الذاريات", "الطور", "النجم",
    "القمر", "الرحمن", "الواقعة", "الحديد", "المجادلة", "الحشر", "الممتحنة",
    "الصف", "الجمعة", "المنافقون", "التغابن", "الطلاق", "التحريم", "الملك",
    "القلم", "الحاقة", "المعارج", "نوح", "الجن", "المزمل", "المدثر", "القيامة",
    "الإنسان", "المرسلات", "النبأ", "النازعات", "عبس", "التكوير", "الانفطار",
    "المطففين", "الانشقاق", "البروج", "الطارق", "الأعلى", "الغاشية", "الفجر",
    "البلد", "الشمس", "الليل", "الضحى", "الشرح", "التين", "العلق", "القدر",
    "البينة", "الزلزلة", "العاديات", "القارعة", "التكاثر", "العصر", "الهمزة",
    "الفيل", "قريش", "الماعون", "الكوثر", "الكافرون", "النصر", "المسد",
    "الإخلاص", "الفلق", "الناس",
]

RECITERS = {
    "🎙️ محمود خليل الحصري": "https://server13.mp3quran.net/husr/",
    "🎙️ محمد صديق المنشاوي": "https://server10.mp3quran.net/minsh/",
    "🎙️ أحمد النفيس": "https://server16.mp3quran.net/nufais/Rewayat-Hafs-A-n-Assem/",
    "🎙️ مشاري راشد العفاسي": "https://server8.mp3quran.net/afs/",
}

MOTIVATION = [
    "﴿وَقُل رَّبِّ زِدْنِي عِلْمًا﴾، كل آية تحفظها تقربك خطوة من ربنا 🌟",
    "قال ﷺ: خيركم من تعلم القرآن وعلمه 🏆",
    "﴿إِنَّ هَٰذَا الْقُرْآنَ يَهْدِي لِلَّتِي هِيَ أَقْوَمُ﴾ 💪",
    "قليل دائم خير من كثير منقطع 🌱",
    "﴿وَرَتِّلِ الْقُرْآنَ تَرْتِيلًا﴾ 🎙️",
    "كل مرة تراجع فيها، الحفظ بيقوى ويثبت 🔥",
    "﴿أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ﴾ 🤍",
    "انت بتحفظ نور يمشي معاك طول العمر ✨",
    "غلطت في التسميع؟ اللي بيغلط ويرجع هو اللي بيثبت 💎",
    "﴿يَرْفَعِ اللَّهُ الَّذِينَ آمَنُوا مِنكُمْ وَالَّذِينَ أُوتُوا الْعِلْمَ دَرَجَاتٍ﴾ 🚀",
]

WEEK_AYAH = [
    ("﴿وَقُل رَّبِّ ارْحَمْهُمَا كَمَا رَبَّيَانِي صَغِيرًا﴾", "بر الوالدين: ادعيلهم وساعدهم في حاجة النهارده"),
    ("﴿إِنَّ اللَّهَ مَعَ الصَّابِرِينَ﴾", "الصبر: اصبر على وردك حتى لو صعب"),
    ("﴿وَقُولُوا لِلنَّاسِ حُسْنًا﴾", "الكلمة الطيبة: قول كلمة حلوة لحد النهارده"),
    ("﴿إِنَّمَا الْمُؤْمِنُونَ إِخْوَةٌ﴾", "الأخوة: ساعد زميلك في المراجعة"),
    ("﴿وَأَقِمِ الصَّلَاةَ إِنَّ الصَّلَاةَ تَنْهَىٰ عَنِ الْفَحْشَاءِ وَالْمُنكَرِ﴾", "المحافظة على الصلاة في وقتها"),
    ("﴿يَا أَيُّهَا الَّذِينَ آمَنُوا اتَّقُوا اللَّهَ وَكُونُوا مَعَ الصَّادِقِينَ﴾", "الصدق في كلامك طول الأسبوع"),
    ("﴿فَاذْكُرُونِي أَذْكُرْكُمْ وَاشْكُرُوا لِي﴾", "الشكر: عد 3 نعم واشكر ربنا عليها"),
    ("﴿وَتَعَاوَنُوا عَلَى الْبِرِّ وَالتَّقْوَىٰ﴾", "التعاون: اعمل خير مع حد من أهلك أو صحابك"),
]

# ============================================================
# 3) دوال مساعدة: التشفير والرتب والأوسمة
# ============================================================

def hash_pw(password):
    return hashlib.sha256(("ahlquran_" + password).encode()).hexdigest()

def next_id(df):
    if df.empty:
        return 1
    numbers = pd.to_numeric(df["id"], errors="coerce").dropna()
    return 1 if len(numbers) == 0 else int(max(numbers)) + 1

def refresh():
    """مسح النسخة المؤقتة وإعادة التحميل عشان الجديد يظهر فورا."""
    st.cache_data.clear()
    st.rerun()

def student_rank(juz, role):
    if role == "assistant":
        return "🌟 مساعد معلم", "انت بتساعد زمايلك في مجموعتك، ودي أول خطوة تبقى معلم حلقة"
    if juz >= 30:
        return "👑 خاتم القرآن", "كلم المعلم عشان تبدأ مسار الإجازة وتعليم غيرك"
    if juz >= 15:
        return "🎖️ رفيق حفظ", "ساعد زميل أصغر منك يراجع، وده بيثبت حفظك انت كمان"
    if juz >= 5:
        return "🌿 طالب مجتهد", "كمل لحد 15 جزء وتبقى رفيق حفظ"
    return "🌱 طالب", "احفظ 5 أجزاء وتبقى طالب مجتهد"

def badges(juz, sessions, average, present, points):
    result = []
    for limit, label in [(1, "🌱 أول جزء"), (3, "🌿 ثلاثة أجزاء"), (5, "⭐ خمسة أجزاء"),
                         (10, "🏅 عشرة أجزاء"), (15, "🎖️ نصف القرآن"),
                         (20, "🥇 عشرون جزءا"), (25, "🏆 قرب الختمة"), (30, "👑 خاتم القرآن")]:
        if juz >= limit:
            result.append(label)
    for limit, label in [(5, "🎙️ بداية التسميع"), (10, "🎤 عشر جلسات"),
                         (30, "🔥 ثلاثون جلسة"), (50, "🚀 خمسون جلسة")]:
        if sessions >= limit:
            result.append(label)
    if present >= 5:
        result.append("📅 منتظم")
    if present >= 15:
        result.append("⏰ ملتزم بالحضور")
    if average >= 90:
        result.append("💎 متفوق")
    elif average >= 75:
        result.append("🌟 مجتهد")
    if points >= 50:
        result.append("🧠 نجم المسابقات")
    if points >= 150:
        result.append("👑 بطل الأسئلة")
    return result or ["🌱 لسه في أول الطريق، أول وسام قريب"]

# ============================================================
# 4) الربط مع Google Sheets: طلبات قليلة ونسخة مؤقتة للسرعة
# ============================================================

@st.cache_resource
def get_book():
    credentials = Credentials.from_service_account_info(
        dict(st.secrets["gcp_service_account"]),
        scopes=["https://www.googleapis.com/auth/spreadsheets"],
    )
    return gspread.authorize(credentials).open_by_key(st.secrets["sheet_id"])

@st.cache_resource
def get_worksheets():
    """نجيب صفحات الملف كلها مرة واحدة بس عشان منضربش حد الطلبات."""
    return {ws.title: ws for ws in get_book().worksheets()}

@st.cache_data(ttl=60, show_spinner=False)
def load_df(name, headers):
    """قراءة الجدول مع حفظ نسخة مؤقتة لمدة دقيقة عشان السرعة."""
    worksheet = get_worksheets()[name]
    df = pd.DataFrame(worksheet.get_all_records())
    for header in headers:
        if header not in df.columns:
            df[header] = ""
    return df[list(headers)]

def load_table(name, headers):
    """يفتح الصفحة من النسخة المحفوظة، ولو مش موجودة يعملها."""
    sheets = get_worksheets()
    if name not in sheets:
        worksheet = get_book().add_worksheet(
            title=name, rows=1000, cols=len(headers)
        )
        worksheet.append_row(headers)
        sheets[name] = worksheet
    return load_df(name, tuple(headers)), sheets[name]

if "sheet_id" not in st.secrets or "gcp_service_account" not in st.secrets:
    st.error("إعدادات الربط ناقصة في Secrets، راجع sheet_id و gcp_service_account")
    st.stop()

students, students_ws = load_table(
    "students",
    ["id", "name", "age", "halaqa", "memorized_juz", "password", "status", "role"],
)
recitations, rec_ws = load_table(
    "recitations",
    ["id", "student_id", "surah", "from_ayah", "to_ayah", "grade", "notes", "date"],
)
attendance, att_ws = load_table("attendance", ["id", "date", "student_id", "status"])
board, board_ws = load_table("board", ["id", "date", "title", "body", "link", "group"])
evals, eval_ws = load_table(
    "evaluations",
    ["id", "date", "student_id", "memorization", "review", "behavior", "notes"],
)
messages, msg_ws = load_table(
    "messages", ["id", "date", "sender", "student_id", "group", "body"]
)
homework, hw_ws = load_table(
    "homework", ["id", "date", "student_id", "memorization", "review", "notes"]
)
settings, set_ws = load_table("settings", ["id", "meet_link"])
quiz, quiz_ws = load_table(
    "quiz",
    ["id", "date", "question", "option1", "option2", "option3", "answer", "points", "group"],
)
answers, ans_ws = load_table(
    "quiz_answers", ["id", "date", "student_id", "question_id", "correct", "points"]
)
reflections, ref_ws = load_table(
    "reflections", ["id", "date", "student_id", "ayah", "body"]
)
voice_notes, voice_ws = load_table(
    "voice_notes",
    ["id", "date", "title", "kind", "link", "student_id", "group"],
)

# ============================================================
# 5) تنظيف البيانات وتحويل الأرقام
# ============================================================

students = students.copy()
for column in ["id", "age", "memorized_juz"]:
    students[column] = pd.to_numeric(students[column], errors="coerce").fillna(0).astype(int)
students["password"] = students["password"].astype(str)
students["status"] = students["status"].replace("", "approved")
students["role"] = students["role"].replace("", "student")

recitations = recitations.copy()
attendance = attendance.copy()
evals = evals.copy()
messages = messages.copy()
homework = homework.copy()
answers = answers.copy()
reflections = reflections.copy()
quiz = quiz.copy()
voice_notes = voice_notes.copy()

for df in [recitations, attendance, evals, messages, homework,
           answers, reflections, voice_notes]:
    df["student_id"] = pd.to_numeric(df["student_id"], errors="coerce").fillna(0).astype(int)
for column in ["memorization", "review", "behavior"]:
    evals[column] = pd.to_numeric(evals[column], errors="coerce").fillna(0)
answers["question_id"] = pd.to_numeric(answers["question_id"], errors="coerce").fillna(0).astype(int)
answers["points"] = pd.to_numeric(answers["points"], errors="coerce").fillna(0)
quiz["id"] = pd.to_numeric(quiz["id"], errors="coerce").fillna(0).astype(int)
quiz["points"] = pd.to_numeric(quiz["points"], errors="coerce").fillna(10)

approved = students[students["status"] == "approved"]
meet_link = str(settings.iloc[-1]["meet_link"]) if not settings.empty else ""
today = date.today()
today_group = next((g for g, days in GROUP_DAYS.items() if today.weekday() in days), None)
quote = MOTIVATION[today.timetuple().tm_yday % len(MOTIVATION)]
week_ayah, week_task = WEEK_AYAH[today.isocalendar()[1] % len(WEEK_AYAH)]

# ============================================================
# 6) واجهة المنصة العلوية والقائمة الجانبية والتاريخ بالميلادي
# ============================================================

st.markdown(
    "<div class='hero'><h1>📖 منصة أهل القرآن</h1>"
    "<p>منصة مجانية بالكامل، حفظ ومراجعة وتسميع ومسابقات وأوسمة</p></div>",
    unsafe_allow_html=True,
)
st.markdown(
    f"<div class='quote'>💡 كلمة النهارده<br><b>{quote}</b></div>",
    unsafe_allow_html=True,
)

st.sidebar.title("📖 أهل القرآن 🌳")
mode = st.sidebar.radio("أنت مين؟", ["👨‍🎓 أنا طالب", "👨‍🏫 أنا المعلم"])
st.sidebar.info(
    f"📅 {DAY_NAMES[today.weekday()]} {today.day}/{today.month}/{today.year}"
    + (f"\n{today_group}" if today_group else "\nمفيش حلقة النهارده")
)

# ============================================================
# 7) أقسام مشتركة: السبورة والتلاوات والتسجيلات والتكريم
# ============================================================

def show_board(group=None):
    st.subheader("📌 سبورة المعلم")
    data = board if group is None else board[board["group"].isin(["الكل", group])]
    if data.empty:
        st.info("لسه مفيش حاجة على السبورة 📌")
    for _, row in data.iloc[::-1].head(20).iterrows():
        st.markdown(f"### {row['title']}")
        st.caption(f"{row['date']} | {row['group']}")
        st.write(row["body"])
        if str(row["link"]).startswith("http"):
            st.link_button("▶️ افتح الشرح أو التسجيل", str(row["link"]))
        st.divider()

def show_recitations():
    st.subheader("🎧 تلاوات عطرة: اسمع وراجع حفظك")
    reciter = st.selectbox("اختار القارئ", list(RECITERS))
    surah = st.selectbox("اختار السورة", SURAHS, key="listen_surah")
    st.audio(f"{RECITERS[reciter]}{SURAHS.index(surah) + 1:03d}.mp3")

def direct_audio_link(url):
    """تحويل لينك Google Drive للينك تشغيل مباشر."""
    match = re.search(r"/d/([\w-]+)", str(url))
    if match:
        return f"https://drive.google.com/uc?export=download&id={match.group(1)}"
    return str(url)

def show_voice_notes(student_id, group):
    st.subheader("🎙️ تسجيلات المعلم ليك")
    mine = voice_notes[
        (voice_notes["student_id"] == student_id)
        | (voice_notes["group"].isin(["الكل", group]))
    ]
    if mine.empty:
        st.info("لسه مفيش تسجيلات من المعلم 🎙️")
    for _, note in mine.iloc[::-1].head(20).iterrows():
        st.markdown(f"**{note['kind']}: {note['title']}** ({note['date']})")
        st.audio(direct_audio_link(note["link"]))

def leaderboard():
    medals = ["🥇", "🥈", "🥉"]
    st.subheader("🏆 لوحة تكريم الحفظ")
    if approved.empty:
        st.info("لسه مفيش طلاب")
        return
    top = approved.sort_values("memorized_juz", ascending=False).head(10)
    for i, (_, row) in enumerate(top.iterrows()):
        place = medals[i] if i < 3 else f"{i + 1}."
        st.write(f"{place} **{row['name']}** ({row['halaqa']}): {row['memorized_juz']} جزء")
    if not answers.empty:
        st.subheader("🧠 أبطال المسابقات")
        names = {int(r["id"]): r["name"] for _, r in approved.iterrows()}
        points = answers.groupby("student_id")["points"].sum().sort_values(ascending=False).head(10)
        for i, (student_id, total) in enumerate(points.items()):
            if int(student_id) in names:
                place = medals[i] if i < 3 else f"{i + 1}."
                st.write(f"{place} **{names[int(student_id)]}**: {int(total)} نقطة")

# ============================================================
# 8) صفحة الطالب: تسجيل ودخول سهل وصفحة شخصية
# ============================================================

if mode == "👨‍🎓 أنا طالب":
    login_tab, register_tab = st.tabs(["🔐 دخول الطالب", "➕ تسجيل طالب جديد"])

    with register_tab:
        with st.form("register"):
            name = st.text_input("اسمك الثلاثي")
            age = st.number_input("عمرك", 4, 90, 12)
            group = st.selectbox("مجموعتك", GROUPS)
            juz = st.slider("حافظ كام جزء؟", 0, 30, 0)
            password = st.text_input("اعمل كلمة سر ليك", type="password")
            if st.form_submit_button("إرسال طلب الانضمام", type="primary"):
                existing = students["name"].astype(str).str.strip().tolist()
                if not name.strip() or len(password) < 4:
                    st.error("اكتب الاسم وكلمة سر 4 حروف أو أرقام على الأقل")
                elif name.strip() in existing:
                    st.warning("الاسم ده مسجل قبل كده، ادخل من تبويب الدخول")
                else:
                    new_id = next_id(students)
                    students_ws.append_row(
                        [new_id, name.strip(), int(age), group, int(juz),
                         hash_pw(password), "pending", "student"]
                    )
                    msg_ws.append_row(
                        [next_id(messages), str(today), "system", new_id, "",
                         f"🔔 طلب انضمام جديد: {name.strip()} ({group})"]
                    )
                    st.cache_data.clear()
                    st.success("وصل طلبك للمعلم ✅ استنى موافقته وبعدين ادخل باسمك وكلمة سرك")

    with login_tab:
        if "student_id" not in st.session_state:
            names = sorted(approved["name"].astype(str).tolist())
            name = st.selectbox("👦 اختار اسمك", [""] + names)
            password = st.text_input("🔑 كلمة السر", type="password")
            if st.button("🚀 دخول", type="primary"):
                match = students[
                    (students["name"].astype(str).str.strip() == name.strip())
                    & (students["password"].isin([password, hash_pw(password)]))
                ]
                if not name:
                    st.warning("اختار اسمك الأول 👆")
                elif match.empty:
                    st.error("كلمة السر غلط")
                elif match.iloc[0]["status"] == "pending":
                    st.warning("طلبك لسه عند المعلم، استنى الموافقة ⏳")
                elif match.iloc[0]["status"] == "rejected":
                    st.error("المعلم موافقش على الطلب، كلمه مباشرة")
                else:
                    st.session_state["student_id"] = int(match.iloc[0]["id"])
                    st.rerun()
        else:
            student_id = st.session_state["student_id"]
            me = approved[approved["id"] == student_id]
            if me.empty:
                del st.session_state["student_id"]
                st.rerun()
            row = me.iloc[0]

            my_rec = recitations[recitations["student_id"] == student_id]
            my_eval = evals[evals["student_id"] == student_id]
            my_att = attendance[attendance["student_id"] == student_id]
            my_hw = homework[homework["student_id"] == student_id]
            my_ans = answers[answers["student_id"] == student_id]
            present = len(my_att[my_att["status"] == "حاضر"])
            points = int(my_ans["points"].sum()) if not my_ans.empty else 0
            average = (
                my_eval[["memorization", "review", "behavior"]].mean().mean()
                if not my_eval.empty else 0
            )
            my_rank, next_step = student_rank(int(row["memorized_juz"]), row["role"])

            st.title(f"أهلا ببطل القرآن {row['name']} 👋🌸")
            if st.button("خروج"):
                del st.session_state["student_id"]
                st.rerun()
            if meet_link.startswith("http"):
                st.link_button("🎥 ادخل الحلقة الأونلاين مع المعلم", meet_link, type="primary")

            c1, c2, c3, c4, c5 = st.columns(5)
            c1.metric("رتبتي", my_rank)
            c2.metric("حفظي", f"{row['memorized_juz']} / 30")
            c3.metric("التسميع", len(my_rec))
            c4.metric("الحضور", present)
            c5.metric("نقط المسابقات", points)
            st.progress(int(row["memorized_juz"]) / 30)
            st.info(f"🎯 خطوتك الجاية: {next_step}")

            st.subheader("🏅 أوسمتي")
            my_badges = badges(int(row["memorized_juz"]), len(my_rec), average, present, points)
            st.markdown(
                "".join(f"<span class='badge'>{b}</span>" for b in my_badges),
                unsafe_allow_html=True,
            )

            st.subheader("📚 وردي النهارده: حفظ ومراجعة")
            if not my_hw.empty:
                last = my_hw.iloc[-1]
                st.success(f"**الحفظ الجديد:** {last['memorization']}")
                st.info(f"**المراجعة:** {last['review']}")
                if last["notes"]:
                    st.write(f"ملاحظة المعلم: {last['notes']}")
            else:
                juz = int(row["memorized_juz"])
                review = "راجع جزء عم" if juz == 0 else f"راجع الجزء رقم {max(1, juz)} وآخر سورة سمعتها"
                st.success("**الحفظ الجديد:** كمل من آخر مكان وقفت عنده، 5 آيات بس بإتقان")
                st.info(f"**المراجعة:** {review}")

            show_recitations()
            show_voice_notes(student_id, row["halaqa"])

            st.subheader("🌿 آية الأسبوع وتدبرها")
            st.markdown(
                f"<div class='quote'>{week_ayah}<br><b>{week_task}</b></div>",
                unsafe_allow_html=True,
            )
            with st.form("reflect"):
                body = st.text_area("عملت إيه بالآية دي الأسبوع ده؟")
                if st.form_submit_button("إرسال للمعلم") and body.strip():
                    ref_ws.append_row(
                        [next_id(reflections), str(today), student_id, week_ayah, body.strip()]
                    )
                    st.success("وصلت للمعلم ✅")
                    refresh()

            st.subheader("🧠 أسئلة ومسابقات")
            done = set(my_ans["question_id"].tolist())
            open_questions = quiz[
                (quiz["group"].isin(["الكل", row["halaqa"]])) & (~quiz["id"].isin(done))
            ]
            if open_questions.empty:
                st.info("جاوبت على كل الأسئلة، استنى أسئلة جديدة 🏆")
            for _, question in open_questions.iterrows():
                st.markdown(f"**{question['question']}** ({int(question['points'])} نقطة)")
                choice = st.radio(
                    "اختار إجابة",
                    [question["option1"], question["option2"], question["option3"]],
                    key=f"q{question['id']}",
                )
                if st.button("تأكيد الإجابة", key=f"ans{question['id']}"):
                    correct = str(choice).strip() == str(question["answer"]).strip()
                    gained = int(question["points"]) if correct else 0
                    ans_ws.append_row(
                        [next_id(answers), str(today), student_id, int(question["id"]),
                         "صح" if correct else "غلط", gained]
                    )
                    if correct:
                        st.success(f"إجابة صح ✅ كسبت {gained} نقطة")
                    else:
                        st.error(f"مش صح، الإجابة الصح: {question['answer']}")
                    refresh()

            if not my_eval.empty:
                st.subheader("🏅 درجاتي في الحفظ والمراجعة")
                c1, c2, c3 = st.columns(3)
                c1.metric("درجة الحفظ", f"{my_eval['memorization'].mean():.0f} / 100")
                c2.metric("درجة المراجعة", f"{my_eval['review'].mean():.0f} / 100")
                c3.metric("درجة السلوك", f"{my_eval['behavior'].mean():.0f} / 100")
                st.line_chart(
                    my_eval.set_index("date")[["memorization", "review", "behavior"]]
                )

            show_board(row["halaqa"])

            st.subheader("💬 رسايل المعلم")
            my_messages = messages[
                (messages["student_id"] == student_id)
                | (messages["group"].isin(["الكل", row["halaqa"]]))
            ]
            for _, message in my_messages.iloc[::-1].head(20).iterrows():
                if message["sender"] != "system":
                    sender = "المعلم" if message["sender"] == "teacher" else "أنا"
                    st.write(f"**{sender}** ({message['date']}): {message['body']}")
            with st.form("send_msg"):
                body = st.text_input("ابعت رسالة للمعلم")
                if st.form_submit_button("إرسال") and body.strip():
                    msg_ws.append_row(
                        [next_id(messages), str(today), "student", student_id, "", body.strip()]
                    )
                    st.success("اتبعتت ✅")
                    refresh()

            st.subheader("🎙️ آخر تسميعاتي")
            st.dataframe(my_rec.tail(10), use_container_width=True)
            leaderboard()

            if row["role"] == "assistant":
                st.divider()
                st.subheader("🌟 لوحة المساعد: مجموعتك بس")
                peers = approved[
                    (approved["halaqa"] == row["halaqa"]) & (approved["id"] != student_id)
                ]
                peer_options = {p["name"]: int(p["id"]) for _, p in peers.iterrows()}
                if peer_options:
                    label = st.selectbox("الطالب اللي سمعتله", list(peer_options))
                    surah = st.selectbox("السورة", SURAHS, key="as_surah")
                    c1, c2 = st.columns(2)
                    from_ayah = c1.number_input("من الآية", 1, 286, 1, key="as_from")
                    to_ayah = c2.number_input("إلى الآية", 1, 286, 10, key="as_to")
                    grade = st.select_slider(
                        "التقييم",
                        ["يحتاج إعادة", "جيد", "جيد جدا", "ممتاز"],
                        value="جيد جدا",
                        key="as_grade",
                    )
                    if st.button("حفظ التسميع للمعلم يراجعه"):
                        rec_ws.append_row(
                            [next_id(recitations), peer_options[label], surah,
                             int(from_ayah), int(to_ayah), grade,
                             f"سمعه المساعد {row['name']}", str(today)]
                        )
                        st.success("اتحفظ ✅")
                        refresh()

# ============================================================
# 9) صفحة المدير: كل الصلاحيات والإعدادات هنا بس
# ============================================================

else:
    st.subheader("👨‍🏫 دخول المعلم")
    password = st.text_input("🔑 كلمة سر المعلم", type="password")
    real_password = str(st.secrets.get("teacher_password", ""))

    if not real_password:
        st.warning("زود teacher_password في Secrets الأول، في أول سطر خالص")
    elif password != real_password:
        st.info("اكتب كلمة سر المعلم فوق 👆")
    else:
        pending = students[students["status"] == "pending"]
        if len(pending):
            st.sidebar.warning(f"🔔 عندك {len(pending)} طلب انضمام مستني")

        menu = st.sidebar.radio(
            "القائمة",
            ["🔔 طلبات الانضمام", "📊 لوحة المتابعة", "🎥 الحلقة الأونلاين",
             "✅ حضور النهارده", "🎙️ تسجيل تسميع", "📚 واجب حفظ ومراجعة",
             "📝 تقييم طالب", "🏅 درجات الطلاب", "🎙️ تسجيلات صوتية",
             "🧠 أسئلة ومسابقات", "📌 السبورة", "💬 الرسايل",
             "🌿 تدبر الطلاب", "👨‍🎓 إدارة الطلاب", "📜 السجل الشامل"],
        )
        options = {
            f"{r['name']} ({r['halaqa']})": int(r["id"]) for _, r in approved.iterrows()
        }

        if menu == "🔔 طلبات الانضمام":
            st.title("🔔 طلبات الانضمام")
            if pending.empty:
                st.success("مفيش طلبات جديدة ✅")
            for i, (_, row) in enumerate(students.iterrows()):
                if row["status"] != "pending":
                    continue
                st.write(
                    f"**{row['name']}** | العمر {row['age']} | {row['halaqa']} "
                    f"| حافظ {row['memorized_juz']} جزء"
                )
                c1, c2 = st.columns(2)
                if c1.button("✅ قبول", key=f"ok{row['id']}"):
                    students_ws.update_cell(i + 2, 7, "approved")
                    refresh()
                if c2.button("❌ رفض", key=f"no{row['id']}"):
                    students_ws.update_cell(i + 2, 7, "rejected")
                    refresh()

        elif menu == "📊 لوحة المتابعة":
            st.title("📊 لوحة متابعة الحلقات")
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("إجمالي الطلاب", len(approved))
            c2.metric(GROUPS[0], len(approved[approved["halaqa"] == GROUPS[0]]))
            c3.metric(GROUPS[1], len(approved[approved["halaqa"] == GROUPS[1]]))
            c4.metric("جلسات التسميع", len(recitations))
            leaderboard()
            for group in GROUPS:
                st.subheader(group)
                st.dataframe(
                    approved[approved["halaqa"] == group][
                        ["id", "name", "age", "memorized_juz", "role"]
                    ],
                    use_container_width=True,
                )

        elif menu == "🎥 الحلقة الأونلاين":
            st.title("🎥 الحلقة الأونلاين")
            st.write("حط لينك Google Meet هنا، هيظهر للطلاب المقبولين بس بعد دخولهم.")
            link = st.text_input("لينك Google Meet", value=meet_link)
            if st.button("حفظ اللينك ونشره للطلاب", type="primary") and link.strip():
                set_ws.append_row([next_id(settings), link.strip()])
                st.success("اتنشر ✅")
                refresh()
            if meet_link.startswith("http"):
                st.link_button("🎥 ادخل الحلقة دلوقتي", meet_link, type="primary")

        elif menu == "✅ حضور النهارده":
            st.title("✅ حضور النهارده")
            if not today_group:
                st.info("النهارده مفيش حلقة")
            else:
                st.subheader(today_group)
                for _, row in approved[approved["halaqa"] == today_group].iterrows():
                    status = st.radio(
                        row["name"], ["حاضر", "غائب", "معتذر"],
                        horizontal=True, key=f"att{row['id']}",
                    )
                    if st.button(f"حفظ حضور {row['name']}", key=f"save{row['id']}"):
                        att_ws.append_row(
                            [next_id(attendance), str(today), int(row["id"]), status]
                        )
                        st.cache_data.clear()
                        st.success("اتحفظ ✅")

        elif menu == "🎙️ تسجيل تسميع":
            st.title("🎙️ تسجيل تسميع")
            if not options:
                st.warning("ضيف طلاب الأول")
            else:
                label = st.selectbox("الطالب", list(options))
                surah = st.selectbox("السورة", SURAHS)
                c1, c2 = st.columns(2)
                from_ayah = c1.number_input("من الآية", 1, 286, 1)
                to_ayah = c2.number_input("إلى الآية", 1, 286, 10)
                grade = st.select_slider(
                    "التقييم", ["يحتاج إعادة", "جيد", "جيد جدا", "ممتاز"], value="ممتاز"
                )
                notes = st.text_input("ملاحظات التجويد والأخطاء")
                if st.button("حفظ التسميع", type="primary"):
                    rec_ws.append_row(
                        [next_id(recitations), options[label], surah,
                         int(from_ayah), int(to_ayah), grade, notes, str(today)]
                    )
                    st.success("اتحفظ ✅")
                    refresh()

        elif menu == "📚 واجب حفظ ومراجعة":
            st.title("📚 تنزيل واجب للطالب")
            if not options:
                st.warning("ضيف طلاب الأول")
            else:
                label = st.selectbox("الطالب", list(options))
                memorization = st.text_input("الحفظ الجديد، مثال: سورة الملك من 1 إلى 15")
                review = st.text_input("المراجعة، مثال: جزء عم كله")
                notes = st.text_input("ملاحظة")
                if st.button("تنزيل الواجب", type="primary"):
                    hw_ws.append_row(
                        [next_id(homework), str(today), options[label],
                         memorization, review, notes]
                    )
                    st.success("نزل في صفحة الطالب ✅")
                    refresh()

        elif menu == "📝 تقييم طالب":
            st.title("📝 تقييم الحفظ والمراجعة والسلوك")
            if not options:
                st.warning("ضيف طلاب الأول")
            else:
                label = st.selectbox("الطالب", list(options))
                memorization = st.slider("درجة الحفظ", 0, 100, 90)
                review = st.slider("درجة المراجعة", 0, 100, 90)
                behavior = st.slider("درجة السلوك", 0, 100, 95)
                notes = st.text_input("ملاحظة للطالب")
                if st.button("حفظ التقييم", type="primary"):
                    eval_ws.append_row(
                        [next_id(evals), str(today), options[label],
                         memorization, review, behavior, notes]
                    )
                    st.success("اتحفظ ✅")
                    refresh()

        elif menu == "🏅 درجات الطلاب":
            st.title("🏅 درجات الحفظ والمراجعة")
            if evals.empty:
                st.info("لسه مفيش درجات، سجل تقييم لطالب الأول")
            else:
                names = {int(r["id"]): r["name"] for _, r in approved.iterrows()}
                groups = {int(r["id"]): r["halaqa"] for _, r in approved.iterrows()}
                summary = (
                    evals.groupby("student_id")[["memorization", "review", "behavior"]]
                    .mean()
                    .round(0)
                    .reset_index()
                )
                summary["الطالب"] = summary["student_id"].map(names)
                summary["المجموعة"] = summary["student_id"].map(groups)
                summary = summary.dropna(subset=["الطالب"]).rename(
                    columns={
                        "memorization": "درجة الحفظ",
                        "review": "درجة المراجعة",
                        "behavior": "درجة السلوك",
                    }
                )
                st.dataframe(
                    summary[["الطالب", "المجموعة", "درجة الحفظ",
                             "درجة المراجعة", "درجة السلوك"]],
                    use_container_width=True,
                )
                st.subheader("آخر التقييمات")
                latest = evals.copy()
                latest["الطالب"] = latest["student_id"].map(names)
                st.dataframe(
                    latest[["date", "الطالب", "memorization",
                            "review", "behavior", "notes"]].tail(20),
                    use_container_width=True,
                )

        elif menu == "🎙️ تسجيلات صوتية":
            st.title("🎙️ إرسال تسجيل صوتي للطلاب")
            st.write(
                "سجل بصوتك على الموبايل، ارفعه على Google Drive، "
                "واعمل مشاركة: أي شخص لديه الرابط، والصق اللينك هنا."
            )
            with st.form("voice_form"):
                title = st.text_input("عنوان التسجيل، مثال: سورة الملك من 1 إلى 15")
                kind = st.selectbox(
                    "نوع التسجيل",
                    ["📖 قراءة الجديد", "✏️ تصحيح أخطاء", "🔁 مراجعة", "🌿 موعظة قصيرة"],
                )
                target = st.selectbox("ابعت لمين؟", ["الكل"] + GROUPS + list(options))
                link = st.text_input("لينك التسجيل من Google Drive")
                if st.form_submit_button("إرسال التسجيل", type="primary"):
                    if not title.strip() or "http" not in link:
                        st.error("اكتب العنوان والصق لينك التسجيل")
                    else:
                        target_id = options[target] if target in options else 0
                        target_group = "" if target in options else target
                        voice_ws.append_row(
                            [next_id(voice_notes), str(today), title.strip(), kind,
                             link.strip(), target_id, target_group]
                        )
                        st.success("وصل للطالب في صفحته ✅")
                        refresh()
            st.subheader("التسجيلات المرسلة")
            st.dataframe(voice_notes, use_container_width=True)

        elif menu == "🧠 أسئلة ومسابقات":
            st.title("🧠 تنزيل سؤال مسابقة")
            with st.form("quiz_form"):
                question = st.text_input("السؤال، مثال: ما أطول سورة في القرآن؟")
                option1 = st.text_input("الاختيار الأول")
                option2 = st.text_input("الاختيار التاني")
                option3 = st.text_input("الاختيار التالت")
                answer = st.text_input("الإجابة الصح، اكتبها زي الاختيار بالظبط")
                points = st.number_input("النقط", 5, 100, 10)
                group = st.selectbox("يظهر لمين؟", ["الكل"] + GROUPS)
                if st.form_submit_button("نشر السؤال", type="primary") and question.strip():
                    quiz_ws.append_row(
                        [next_id(quiz), str(today), question.strip(), option1, option2,
                         option3, answer.strip(), int(points), group]
                    )
                    st.success("اتنشر ✅")
                    refresh()
            st.subheader("الأسئلة المنشورة")
            st.dataframe(quiz, use_container_width=True)
            st.subheader("إجابات الطلاب")
            st.dataframe(answers, use_container_width=True)

        elif menu == "📌 السبورة":
            st.title("📌 سبورة المعلم")
            with st.form("board_form"):
                title = st.text_input("عنوان الدرس أو الإعلان")
                body = st.text_area("الشرح أو الكلام اللي عايز توصله")
                link = st.text_input("لينك تسجيل صوتي أو فيديو الشرح (اختياري)")
                group = st.selectbox("يظهر لمين؟", ["الكل"] + GROUPS)
                if st.form_submit_button("نشر على السبورة", type="primary") and title.strip():
                    board_ws.append_row(
                        [next_id(board), str(today), title.strip(), body, link.strip(), group]
                    )
                    st.success("اتنشر ✅")
                    refresh()
            show_board()

        elif menu == "💬 الرسايل":
            st.title("💬 الرسايل")
            names = {int(r["id"]): r["name"] for _, r in students.iterrows()}
            for _, message in messages.iloc[::-1].head(30).iterrows():
                if message["sender"] == "teacher":
                    sender = "المعلم"
                elif message["sender"] == "system":
                    sender = "النظام"
                else:
                    sender = names.get(int(message["student_id"]), "طالب")
                st.write(f"**{sender}** ({message['date']}): {message['body']}")
            st.divider()
            target = st.selectbox("ابعت لمين؟", ["الكل"] + GROUPS + list(options))
            body = st.text_input("رسالتك")
            if st.button("إرسال", type="primary") and body.strip():
                if target in options:
                    msg_ws.append_row(
                        [next_id(messages), str(today), "teacher", options[target], "", body.strip()]
                    )
                else:
                    msg_ws.append_row(
                        [next_id(messages), str(today), "teacher", 0, target, body.strip()]
                    )
                st.success("اتبعتت ✅")
                refresh()

        elif menu == "🌿 تدبر الطلاب":
            st.title("🌿 تدبر آية الأسبوع")
            st.info(f"{week_ayah} | {week_task}")
            names = {int(r["id"]): r["name"] for _, r in students.iterrows()}
            for _, item in reflections.iloc[::-1].head(30).iterrows():
                name = names.get(int(item["student_id"]), "طالب")
                st.write(f"**{name}** ({item['date']}): {item['body']}")

        elif menu == "👨‍🎓 إدارة الطلاب":
            st.title("👨‍🎓 إدارة الطلاب")
            add_tab, edit_tab, update_tab, role_tab = st.tabs(
                ["➕ إضافة طالب", "✏️ تعديل ونقل وحذف",
                 "🔄 تحديث الحفظ", "🌟 ترقية مساعد"]
            )

            with add_tab:
                with st.form("add_student"):
                    name = st.text_input("الاسم الثلاثي")
                    age = st.number_input("العمر", 4, 90, 12)
                    group = st.selectbox("المجموعة", GROUPS)
                    juz = st.slider("الأجزاء المحفوظة", 0, 30, 0)
                    student_password = st.text_input("كلمة سر الطالب")
                    if (
                        st.form_submit_button("تسجيل الطالب")
                        and name.strip()
                        and len(student_password) >= 4
                    ):
                        students_ws.append_row(
                            [next_id(students), name.strip(), int(age), group, int(juz),
                             hash_pw(student_password), "approved", "student"]
                        )
                        st.success("اتسجل ✅")
                        refresh()

            with edit_tab:
                if students.empty:
                    st.info("لسه مفيش طلاب")
                else:
                    choices = {
                        f"{r['name']} ({r['halaqa']})": (i + 2, r)
                        for i, (_, r) in enumerate(students.iterrows())
                    }
                    chosen = st.selectbox("اختار الطالب", list(choices), key="edit_pick")
                    sheet_row, old = choices[chosen]

                    with st.form("edit_student"):
                        new_name = st.text_input("الاسم", value=str(old["name"]))
                        new_age = st.number_input("العمر", 4, 90, int(old["age"]))
                        new_group = st.selectbox(
                            "المجموعة (للنقل اختار المجموعة التانية)",
                            GROUPS,
                            index=GROUPS.index(old["halaqa"])
                            if old["halaqa"] in GROUPS else 0,
                        )
                        new_juz = st.slider(
                            "الأجزاء المحفوظة", 0, 30, int(old["memorized_juz"])
                        )
                        statuses = ["approved", "pending", "rejected"]
                        new_status = st.selectbox(
                            "الحالة",
                            statuses,
                            index=statuses.index(old["status"])
                            if old["status"] in statuses else 0,
                        )
                        new_role = st.selectbox(
                            "الدور",
                            ["student", "assistant"],
                            index=1 if old["role"] == "assistant" else 0,
                        )
                        new_password = st.text_input(
                            "كلمة سر جديدة (سيبها فاضية لو مش هتغيرها)",
                            type="password",
                        )
                        if st.form_submit_button("💾 حفظ التعديل", type="primary"):
                            password_value = (
                                hash_pw(new_password) if len(new_password) >= 4
                                else old["password"]
                            )
                            students_ws.update(
                                f"A{sheet_row}:H{sheet_row}",
                                [[int(old["id"]), new_name.strip(), int(new_age),
                                  new_group, int(new_juz), password_value,
                                  new_status, new_role]],
                            )
                            st.success("اتعدل ✅")
                            refresh()

                    st.divider()
                    st.warning(
                        f"حذف {old['name']} نهائي ومش هيعرف يدخل المنصة تاني"
                    )
                    confirm = st.checkbox(
                        "أنا متأكد إني عايز أحذفه", key="delete_confirm"
                    )
                    if st.button("🗑️ حذف الطالب نهائيا", disabled=not confirm):
                        students_ws.delete_rows(sheet_row)
                        st.success("اتحذف ✅")
                        refresh()

            with update_tab:
                if not approved.empty:
                    choices = {
                        f"{r['name']} (الحالي {r['memorized_juz']})": (i + 2, int(r["memorized_juz"]))
                        for i, (_, r) in enumerate(students.iterrows())
                        if r["status"] == "approved"
                    }
                    chosen = st.selectbox("الطالب", list(choices), key="update_pick")
                    sheet_row, current = choices[chosen]
                    new_juz = st.slider("العدد الجديد", 0, 30, current)
                    if st.button("تحديث"):
                        students_ws.update_cell(sheet_row, 5, new_juz)
                        st.success("اتحدث ✅")
                        refresh()

            with role_tab:
                st.write(
                    "المساعد يقدر يسمع لزمايله في مجموعته بس، "
                    "ومبيشوفش إعدادات ولا سجلات ولا كلمات سر."
                )
                if not approved.empty:
                    choices = {
                        f"{r['name']} ({'مساعد' if r['role'] == 'assistant' else 'طالب'})": (i + 2, r["role"])
                        for i, (_, r) in enumerate(students.iterrows())
                        if r["status"] == "approved"
                    }
                    chosen = st.selectbox("الطالب", list(choices), key="role_pick")
                    sheet_row, current_role = choices[chosen]
                    button_text = (
                        "إرجاعه طالب عادي" if current_role == "assistant"
                        else "جعله مساعد معلم"
                    )
                    if st.button(button_text):
                        new_role = "student" if current_role == "assistant" else "assistant"
                        students_ws.update_cell(sheet_row, 8, new_role)
                        st.success("اتحدث ✅")
                        refresh()

        elif menu == "📜 السجل الشامل":
            st.title("📜 السجل الشامل")
            if not recitations.empty and not students.empty:
                merged = recitations.merge(
                    students, left_on="student_id", right_on="id", suffixes=("", "_s")
                )
                st.dataframe(
                    merged[["date", "name", "halaqa", "surah", "from_ayah",
                            "to_ayah", "grade", "notes"]],
                    use_container_width=True,
                )
            st.subheader("التقييمات")
            st.dataframe(evals, use_container_width=True)
            st.subheader("الحضور")
            st.dataframe(attendance, use_container_width=True)
            st.subheader("الواجبات")
            st.dataframe(homework, use_container_width=True)
            st.subheader("التدبر")
            st.dataframe(reflections, use_container_width=True)
            st.subheader("التسجيلات الصوتية")
            st.dataframe(voice_notes, use_container_width=True)
