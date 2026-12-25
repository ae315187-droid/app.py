import streamlit as st
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
from datetime import date

st.set_page_config(page_title="منصة أهل القرآن", page_icon="📖", layout="wide")
st.markdown("""
<style>
.stApp{direction:rtl;text-align:right;background:linear-gradient(180deg,#fff8e7,#e8f5e9)}
div[data-testid='stSidebar']{direction:rtl;text-align:right;background:#1b5e20}
div[data-testid='stSidebar'] *{color:white !important}
div[data-testid='stMetric']{background:white;border:2px solid #c8a415;border-radius:16px;padding:14px;box-shadow:0 3px 10px rgba(0,0,0,.12)}
.hero{background:linear-gradient(90deg,#1b5e20,#2e7d32);color:white;padding:24px;border-radius:20px;text-align:center;margin-bottom:16px}
.hero h1{color:#ffd54f;margin:0}
.quote{background:white;border-right:6px solid #c8a415;border-radius:14px;padding:16px;font-size:20px;text-align:center;margin-bottom:16px}
.badge{display:inline-block;background:#fff3cd;border:2px solid #c8a415;border-radius:999px;padding:6px 14px;margin:4px;font-weight:bold}
</style>""", unsafe_allow_html=True)

GROUPS = ["مجموعة السبت والثلاثاء", "مجموعة الأحد والخميس"]
GROUP_DAYS = {GROUPS[0]: [5, 1], GROUPS[1]: [6, 3]}
DAY_NAMES = {5:"السبت",6:"الأحد",0:"الاثنين",1:"الثلاثاء",2:"الأربعاء",3:"الخميس",4:"الجمعة"}
SURAHS = ["الفاتحة","البقرة","آل عمران","النساء","المائدة","الأنعام","الأعراف","الأنفال","التوبة","يونس","هود","يوسف","الرعد","إبراهيم","الحجر","النحل","الإسراء","الكهف","مريم","طه","الأنبياء","الحج","المؤمنون","النور","الفرقان","الشعراء","النمل","القصص","العنكبوت","الروم","لقمان","السجدة","الأحزاب","سبأ","فاطر","يس","الصافات","ص","الزمر","غافر","فصلت","الشورى","الزخرف","الدخان","الجاثية","الأحقاف","محمد","الفتح","الحجرات","ق","الذاريات","الطور","النجم","القمر","الرحمن","الواقعة","الحديد","المجادلة","الحشر","الممتحنة","الصف","الجمعة","المنافقون","التغابن","الطلاق","التحريم","الملك","القلم","الحاقة","المعارج","نوح","الجن","المزمل","المدثر","القيامة","الإنسان","المرسلات","النبأ","النازعات","عبس","التكوير","الانفطار","المطففين","الانشقاق","البروج","الطارق","الأعلى","الغاشية","الفجر","البلد","الشمس","الليل","الضحى","الشرح","التين","العلق","القدر","البينة","الزلزلة","العاديات","القارعة","التكاثر","العصر","الهمزة","الفيل","قريش","الماعون","الكوثر","الكافرون","النصر","المسد","الإخلاص","الفلق","الناس"]
MOTIVATION = [
"﴿وَقُل رَّبِّ زِدْنِي عِلْمًا﴾، كل آية تحفظها تقربك خطوة من ربنا 🌟",
"قال ﷺ: خيركم من تعلم القرآن وعلمه، وانت من أهل الخير إن شاء الله 🏆",
"﴿إِنَّ هَٰذَا الْقُرْآنَ يَهْدِي لِلَّتِي هِيَ أَقْوَمُ﴾، كمل وانت على الطريق الصح 💪",
"قليل دائم خير من كثير منقطع، خمس آيات كل يوم تعمل فرق كبير 🌱",
"﴿وَرَتِّلِ الْقُرْآنَ تَرْتِيلًا﴾، صوتك بالقرآن أجمل صوت 🎙️",
"كل مرة تراجع فيها، الحفظ بيقوى ويثبت أكتر 🔥",
"﴿أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ﴾، خلي القرآن صاحبك كل يوم 🤍",
"انت مش بتحفظ كلام وبس، انت بتحفظ نور يمشي معاك طول العمر ✨",
"غلطت في التسميع؟ عادي، اللي بيغلط ويرجع هو اللي بيثبت 💎",
"﴿يَرْفَعِ اللَّهُ الَّذِينَ آمَنُوا مِنكُمْ وَالَّذِينَ أُوتُوا الْعِلْمَ دَرَجَاتٍ﴾ 🚀",
]

@st.cache_resource
def get_book():
    creds = Credentials.from_service_account_info(dict(st.secrets["gcp_service_account"]), scopes=["https://www.googleapis.com/auth/spreadsheets"])
    return gspread.authorize(creds).open_by_key(st.secrets["sheet_id"])

def load(name, headers):
    book = get_book()
    try:
        ws = book.worksheet(name)
    except gspread.WorksheetNotFound:
        ws = book.add_worksheet(title=name, rows=1000, cols=len(headers))
        ws.append_row(headers)
    df = pd.DataFrame(ws.get_all_records())
    for h in headers:
        if h not in df.columns:
            df[h] = ""
    return df[headers], ws

def next_id(df):
    nums = pd.to_numeric(df["id"], errors="coerce").dropna() if not df.empty else []
    return 1 if len(nums) == 0 else int(max(nums)) + 1

def badges(juz, sessions, avg, present, points):
    b = []
    if juz >= 1: b.append("🌱 أول جزء")
    if juz >= 3: b.append("🌿 ثلاثة أجزاء")
    if juz >= 5: b.append("⭐ خمسة أجزاء")
    if juz >= 10: b.append("🏅 عشرة أجزاء")
    if juz >= 15: b.append("🎖️ نصف القرآن")
    if juz >= 20: b.append("🥇 عشرون جزءا")
    if juz >= 25: b.append("🏆 قرب الختمة")
    if juz >= 30: b.append("👑 خاتم القرآن")
    if sessions >= 5: b.append("🎙️ بداية التسميع")
    if sessions >= 10: b.append("🎤 عشر جلسات")
    if sessions >= 30: b.append("🔥 ثلاثون جلسة")
    if sessions >= 50: b.append("🚀 خمسون جلسة")
    if present >= 5: b.append("📅 منتظم")
    if present >= 15: b.append("⏰ ملتزم بالحضور")
    if avg >= 90: b.append("💎 متفوق")
    elif avg >= 75: b.append("🌟 مجتهد")
    if points >= 50: b.append("🧠 نجم المسابقات")
    if points >= 150: b.append("👑 بطل الأسئلة")
    return b or ["🌱 لسه في أول الطريق، أول وسام قريب"]

students, students_ws = load("students", ["id","name","age","halaqa","memorized_juz","password"])
recitations, rec_ws = load("recitations", ["id","student_id","surah","from_ayah","to_ayah","grade","notes","date"])
attendance, att_ws = load("attendance", ["id","date","student_id","status"])
board, board_ws = load("board", ["id","date","title","body","link","group"])
evals, eval_ws = load("evaluations", ["id","date","student_id","memorization","review","behavior","notes"])
messages, msg_ws = load("messages", ["id","date","sender","student_id","group","body"])
homework, hw_ws = load("homework", ["id","date","student_id","memorization","review","notes"])
settings, set_ws = load("settings", ["id","meet_link"])
quiz, quiz_ws = load("quiz", ["id","date","question","option1","option2","option3","answer","points","group"])
answers, ans_ws = load("quiz_answers", ["id","date","student_id","question_id","correct","points"])

for c in ["id","age","memorized_juz"]:
    students[c] = pd.to_numeric(students[c], errors="coerce").fillna(0).astype(int)
students["password"] = students["password"].astype(str)
for df in [recitations, attendance, evals, messages, homework, answers]:
    df["student_id"] = pd.to_numeric(df["student_id"], errors="coerce").fillna(0).astype(int)
for c in ["memorization","review","behavior"]:
    evals[c] = pd.to_numeric(evals[c], errors="coerce").fillna(0)
answers["question_id"] = pd.to_numeric(answers["question_id"], errors="coerce").fillna(0).astype(int)
answers["points"] = pd.to_numeric(answers["points"], errors="coerce").fillna(0)
quiz["id"] = pd.to_numeric(quiz["id"], errors="coerce").fillna(0).astype(int)
quiz["points"] = pd.to_numeric(quiz["points"], errors="coerce").fillna(10)

meet_link = str(settings.iloc[-1]["meet_link"]) if not settings.empty else ""
today = date.today()
today_group = next((g for g, d in GROUP_DAYS.items() if today.weekday() in d), None)
quote = MOTIVATION[today.timetuple().tm_yday % len(MOTIVATION)]

st.markdown("<div class='hero'><h1>📖 منصة أهل القرآن</h1><p>حفظ ومراجعة وتسميع ومسابقات وأوسمة</p></div>", unsafe_allow_html=True)
st.markdown(f"<div class='quote'>💡 كلمة النهارده<br><b>{quote}</b></div>", unsafe_allow_html=True)

st.sidebar.title("📖 أهل القرآن")
mode = st.sidebar.radio("أنت مين؟", ["👨‍🎓 أنا طالب", "👨‍🏫 أنا المعلم"])
st.sidebar.info(f"النهارده {DAY_NAMES[today.weekday()]}" + (f": {today_group}" if today_group else ": مفيش حلقة النهارده"))
if meet_link.startswith("http"):
    st.sidebar.link_button("🎥 دخول الحلقة الأونلاين", meet_link)

def show_board(group=None):
    st.subheader("📌 سبورة المعلم")
    data = board if group is None else board[board["group"].isin(["الكل", group])]
    if data.empty:
        st.info("لسه مفيش حاجة على السبورة، استنى درس المعلم الجاي 📌")
    for _, r in data.iloc[::-1].head(20).iterrows():
        st.markdown(f"### {r['title']}")
        st.caption(f"{r['date']} | {r['group']}")
        st.write(r["body"])
        if str(r["link"]).startswith("http"):
            st.link_button("▶️ افتح الشرح أو التسجيل", str(r["link"]))
        st.divider()

def leaderboard():
    st.subheader("🏆 لوحة تكريم الحفظ")
    if students.empty:
        st.info("لسه مفيش طلاب"); return
    top = students.sort_values("memorized_juz", ascending=False).head(10)
    medals = ["🥇","🥈","🥉"]
    for i, (_, r) in enumerate(top.iterrows()):
        st.write(f"{medals[i] if i < 3 else str(i+1)+'.'} **{r['name']}** ({r['halaqa']}): {r['memorized_juz']} جزء")
    if not answers.empty:
        st.subheader("🧠 أبطال المسابقات")
        pts = answers.groupby("student_id")["points"].sum().sort_values(ascending=False).head(10)
        names = {int(r["id"]): r["name"] for _, r in students.iterrows()}
        for i, (sid, p) in enumerate(pts.items()):
            st.write(f"{medals[i] if i < 3 else str(i+1)+'.'} **{names.get(int(sid),'طالب')}**: {int(p)} نقطة")

if mode == "👨‍🎓 أنا طالب":
    tab1, tab2 = st.tabs(["🔐 دخول الطالب", "➕ تسجيل طالب جديد"])
    with tab2:
        with st.form("register"):
            name = st.text_input("اسمك الثلاثي")
            age = st.number_input("عمرك", 4, 90, 12)
            group = st.selectbox("مجموعتك", GROUPS)
            juz = st.slider("حافظ كام جزء؟", 0, 30, 0)
            pw = st.text_input("اعمل كلمة سر ليك", type="password")
            if st.form_submit_button("تسجيل", type="primary"):
                if not name.strip() or not pw:
                    st.error("اكتب الاسم وكلمة السر")
                elif name.strip() in students["name"].astype(str).str.strip().tolist():
                    st.warning("الاسم ده مسجل قبل كده، ادخل من تبويب الدخول")
                else:
                    students_ws.append_row([next_id(students), name.strip(), int(age), group, int(juz), pw])
                    st.success("تم التسجيل ✅ ادخل دلوقتي باسمك وكلمة سرك"); st.balloons()
    with tab1:
        if "student_id" not in st.session_state:
            name = st.text_input("اسمك الثلاثي زي ما سجلته")
            pw = st.text_input("كلمة السر", type="password")
            if st.button("دخول", type="primary"):
                match = students[(students["name"].astype(str).str.strip() == name.strip()) & (students["password"] == pw)]
                if match.empty:
                    st.error("الاسم أو كلمة السر غلط")
                else:
                    st.session_state["student_id"] = int(match.iloc[0]["id"]); st.rerun()
        else:
            sid = st.session_state["student_id"]
            me = students[students["id"] == sid]
            if me.empty:
                del st.session_state["student_id"]; st.rerun()
            r = me.iloc[0]
            my_rec = recitations[recitations["student_id"] == sid]
            my_eval = evals[evals["student_id"] == sid]
            my_att = attendance[attendance["student_id"] == sid]
            my_hw = homework[homework["student_id"] == sid]
            my_ans = answers[answers["student_id"] == sid]
            present = len(my_att[my_att["status"] == "حاضر"])
            points = int(my_ans["points"].sum()) if not my_ans.empty else 0
            avg = my_eval[["memorization","review","behavior"]].mean().mean() if not my_eval.empty else 0
            st.title(f"أهلا ببطل القرآن {r['name']} 👋")
            if st.button("خروج"):
                del st.session_state["student_id"]; st.rerun()
            if meet_link.startswith("http"):
                st.link_button("🎥 ادخل الحلقة الأونلاين مع المعلم", meet_link, type="primary")
            c1, c2, c3, c4, c5 = st.columns(5)
            c1.metric("مجموعتك", r["halaqa"])
            c2.metric("حفظك", f"{r['memorized_juz']} / 30")
            c3.metric("التسميع", len(my_rec))
            c4.metric("الحضور", present)
            c5.metric("نقط المسابقات", points)
            st.progress(int(r["memorized_juz"]) / 30)
            st.subheader("🏅 أوسمتي")
            st.markdown("".join(f"<span class='badge'>{b}</span>" for b in badges(int(r["memorized_juz"]), len(my_rec), avg, present, points)), unsafe_allow_html=True)
            st.subheader("📚 واجبي: الحفظ والمراجعة")
            if my_hw.empty:
                st.info("لسه المعلم منزلش واجب، راجع آخر حفظك لحد ما ينزل الجديد 📚")
            else:
                last = my_hw.iloc[-1]
                st.success(f"**الحفظ الجديد:** {last['memorization']}")
                st.info(f"**المراجعة:** {last['review']}")
                if last["notes"]:
                    st.write(f"ملاحظة المعلم: {last['notes']}")
            st.subheader("🧠 أسئلة ومسابقات")
            done = set(my_ans["question_id"].tolist())
            open_q = quiz[(quiz["group"].isin(["الكل", r["halaqa"]])) & (~quiz["id"].isin(done))]
            if open_q.empty:
                st.info("جاوبت على كل الأسئلة، استنى أسئلة جديدة من المعلم 🏆")
            for _, q in open_q.iterrows():
                st.markdown(f"**{q['question']}** ({int(q['points'])} نقطة)")
                choice = st.radio("اختار إجابة", [q["option1"], q["option2"], q["option3"]], key=f"q{q['id']}")
                if st.button("تأكيد الإجابة", key=f"ans{q['id']}"):
                    correct = str(choice).strip() == str(q["answer"]).strip()
                    gained = int(q["points"]) if correct else 0
                    ans_ws.append_row([next_id(answers), str(today), sid, int(q["id"]), "صح" if correct else "غلط", gained])
                    st.success(f"إجابة صح ✅ كسبت {gained} نقطة") if correct else st.error(f"مش صح، الإجابة الصح: {q['answer']}")
                    st.rerun()
            if not my_eval.empty:
                st.subheader("📈 تقييمي")
                c1, c2, c3 = st.columns(3)
                c1.metric("الحفظ", f"{my_eval['memorization'].mean():.0f} / 100")
                c2.metric("المراجعة", f"{my_eval['review'].mean():.0f} / 100")
                c3.metric("السلوك التربوي", f"{my_eval['behavior'].mean():.0f} / 100")
                st.line_chart(my_eval.set_index("date")[["memorization","review","behavior"]])
            show_board(r["halaqa"])
            st.subheader("💬 رسايل المعلم")
            my_msgs = messages[(messages["student_id"] == sid) | (messages["group"].isin(["الكل", r["halaqa"]]))]
            for _, m in my_msgs.iloc[::-1].head(20).iterrows():
                st.write(f"**{'المعلم' if m['sender'] == 'teacher' else 'أنا'}** ({m['date']}): {m['body']}")
            with st.form("send_msg"):
                body = st.text_input("ابعت رسالة للمعلم")
                if st.form_submit_button("إرسال") and body.strip():
                    msg_ws.append_row([next_id(messages), str(today), "student", sid, "", body.strip()])
                    st.success("اتبعتت ✅"); st.rerun()
            st.subheader("🎙️ آخر تسميعاتي")
            st.dataframe(my_rec.tail(10), use_container_width=True)
            leaderboard()

else:
    pw = st.sidebar.text_input("كلمة سر المعلم", type="password")
    real = str(st.secrets.get("teacher_password", ""))
    if not real:
        st.warning("زود teacher_password في Secrets الأول")
    elif pw != real:
        st.info("اكتب كلمة سر المعلم من القائمة اللي على الشمال")
    else:
        menu = st.sidebar.radio("القائمة", ["📊 لوحة المتابعة","🎥 الحلقة الأونلاين","✅ حضور النهارده","🎙️ تسجيل تسميع","📚 واجب حفظ ومراجعة","📝 تقييم طالب","🧠 أسئلة ومسابقات","📌 السبورة","💬 الرسايل","👨‍🎓 إدارة الطلاب","📜 السجل الشامل"])
        opts = {f"{r['name']} ({r['halaqa']})": int(r["id"]) for _, r in students.iterrows()} if not students.empty else {}

        if menu == "📊 لوحة المتابعة":
            st.title("📊 لوحة متابعة الحلقات")
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("إجمالي الطلاب", len(students))
            c2.metric(GROUPS[0], len(students[students["halaqa"] == GROUPS[0]]))
            c3.metric(GROUPS[1], len(students[students["halaqa"] == GROUPS[1]]))
            c4.metric("جلسات التسميع", len(recitations))
            leaderboard()
            for g in GROUPS:
                st.subheader(g)
                st.dataframe(students[students["halaqa"] == g][["id","name","age","memorized_juz"]], use_container_width=True)

        elif menu == "🎥 الحلقة الأونلاين":
            st.title("🎥 الحلقة الأونلاين")
            st.write("اعمل اجتماع في Google Meet وخد اللينك وحطه هنا، هيظهر زرار الدخول عند كل الطلاب.")
            link = st.text_input("لينك Google Meet", value=meet_link)
            if st.button("حفظ اللينك ونشره للطلاب", type="primary") and link.strip():
                set_ws.append_row([next_id(settings), link.strip()])
                st.success("اتنشر ✅"); st.rerun()
            if meet_link.startswith("http"):
                st.link_button("🎥 ادخل الحلقة دلوقتي", meet_link, type="primary")

        elif menu == "✅ حضور النهارده":
            st.title("✅ حضور النهارده")
            if not today_group:
                st.info("النهارده مفيش حلقة")
            else:
                part = students[students["halaqa"] == today_group]
                st.subheader(today_group)
                for _, r in part.iterrows():
                    status = st.radio(r["name"], ["حاضر","غائب","معتذر"], horizontal=True, key=f"a{r['id']}")
                    if st.button(f"حفظ حضور {r['name']}", key=f"s{r['id']}"):
                        att_ws.append_row([next_id(attendance), str(today), int(r["id"]), status])
                        st.success("اتحفظ ✅")

        elif menu == "🎙️ تسجيل تسميع":
            st.title("🎙️ تسجيل تسميع")
            if not opts:
                st.warning("ضيف طلاب الأول")
            else:
                label = st.selectbox("الطالب", list(opts))
                surah = st.selectbox("السورة", SURAHS)
                c1, c2 = st.columns(2)
                from_a = c1.number_input("من الآية", 1, 286, 1)
                to_a = c2.number_input("إلى الآية", 1, 286, 10)
                grade = st.select_slider("التقييم", ["يحتاج إعادة","جيد","جيد جدا","ممتاز"], value="ممتاز")
                notes = st.text_input("ملاحظات التجويد")
                if st.button("حفظ التسميع", type="primary"):
                    rec_ws.append_row([next_id(recitations), opts[label], surah, int(from_a), int(to_a), grade, notes, str(today)])
                    st.success("اتحفظ ✅"); st.rerun()

        elif menu == "📚 واجب حفظ ومراجعة":
            st.title("📚 تنزيل واجب للطالب")
            if not opts:
                st.warning("ضيف طلاب الأول")
            else:
                label = st.selectbox("الطالب", list(opts))
                mem = st.text_input("الحفظ الجديد، مثال: سورة الملك من 1 إلى 15")
                rev = st.text_input("المراجعة، مثال: جزء عم كله")
                notes = st.text_input("ملاحظة")
                if st.button("تنزيل الواجب", type="primary"):
                    hw_ws.append_row([next_id(homework), str(today), opts[label], mem, rev, notes])
                    st.success("نزل في صفحة الطالب ✅"); st.rerun()

        elif menu == "📝 تقييم طالب":
            st.title("📝 تقييم الحفظ والمراجعة والسلوك")
            if not opts:
                st.warning("ضيف طلاب الأول")
            else:
                label = st.selectbox("الطالب", list(opts))
                mem = st.slider("تقييم الحفظ", 0, 100, 90)
                rev = st.slider("تقييم المراجعة", 0, 100, 90)
                beh = st.slider("التقييم التربوي والسلوك", 0, 100, 95)
                notes = st.text_input("ملاحظة للطالب")
                if st.button("حفظ التقييم", type="primary"):
                    eval_ws.append_row([next_id(evals), str(today), opts[label], mem, rev, beh, notes])
                    st.success("اتحفظ ✅"); st.rerun()

        elif menu == "🧠 أسئلة ومسابقات":
            st.title("🧠 تنزيل سؤال مسابقة")
            with st.form("quiz_form"):
                question = st.text_input("السؤال، مثال: ما أطول سورة في القرآن؟")
                o1 = st.text_input("الاختيار الأول")
                o2 = st.text_input("الاختيار التاني")
                o3 = st.text_input("الاختيار التالت")
                answer = st.text_input("الإجابة الصح، اكتبها زي الاختيار بالظبط")
                points = st.number_input("النقط", 5, 100, 10)
                group = st.selectbox("يظهر لمين؟", ["الكل"] + GROUPS)
                if st.form_submit_button("نشر السؤال", type="primary") and question.strip():
                    quiz_ws.append_row([next_id(quiz), str(today), question.strip(), o1, o2, o3, answer.strip(), int(points), group])
                    st.success("اتنشر في صفحات الطلاب ✅"); st.rerun()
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
                    board_ws.append_row([next_id(board), str(today), title.strip(), body, link.strip(), group])
                    st.success("اتنشر ✅"); st.rerun()
            show_board()

        elif menu == "💬 الرسايل":
            st.title("💬 الرسايل")
            names = {int(r["id"]): r["name"] for _, r in students.iterrows()}
            for _, m in messages.iloc[::-1].head(30).iterrows():
                who = "المعلم" if m["sender"] == "teacher" else names.get(int(m["student_id"]), "طالب")
                st.write(f"**{who}** ({m['date']}): {m['body']}")
            st.divider()
            target = st.selectbox("ابعت لمين؟", ["الكل"] + GROUPS + list(opts))
            body = st.text_input("رسالتك")
            if st.button("إرسال", type="primary") and body.strip():
                if target in opts:
                    msg_ws.append_row([next_id(messages), str(today), "teacher", opts[target], "", body.strip()])
                else:
                    msg_ws.append_row([next_id(messages), str(today), "teacher", 0, target, body.strip()])
                st.success("اتبعتت ✅"); st.rerun()

        elif menu == "👨‍🎓 إدارة الطلاب":
            st.title("👨‍🎓 إدارة الطلاب")
            tab1, tab2 = st.tabs(["➕ إضافة طالب", "🔄 تحديث الحفظ"])
            with tab1:
                with st.form("add"):
                    name = st.text_input("الاسم الثلاثي")
                    age = st.number_input("العمر", 4, 90, 12)
                    group = st.selectbox("المجموعة", GROUPS)
                    juz = st.slider("الأجزاء المحفوظة", 0, 30, 0)
                    pw2 = st.text_input("كلمة سر الطالب")
                    if st.form_submit_button("تسجيل الطالب") and name.strip():
                        students_ws.append_row([next_id(students), name.strip(), int(age), group, int(juz), pw2])
                        st.success("اتسجل ✅"); st.rerun()
            with tab2:
                if not students.empty:
                    o = {f"{r['name']} (الحالي {r['memorized_juz']})": (i + 2, int(r["memorized_juz"])) for i, (_, r) in enumerate(students.iterrows())}
                    chosen = st.selectbox("الطالب", list(o))
                    row, cur = o[chosen]
                    new = st.slider("العدد الجديد", 0, 30, cur)
                    if st.button("تحديث"):
                        students_ws.update_cell(row, 5, new)
                        st.success("اتحدث ✅"); st.rerun()

        elif menu == "📜 السجل الشامل":
            st.title("📜 السجل الشامل")
            if not recitations.empty and not students.empty:
                df = recitations.merge(students, left_on="student_id", right_on="id", suffixes=("", "_s"))
                st.dataframe(df[["date","name","halaqa","surah","from_ayah","to_ayah","grade","notes"]], use_container_width=True)
            st.subheader("التقييمات"); st.dataframe(evals, use_container_width=True)
            st.subheader("الحضور"); st.dataframe(attendance, use_container_width=True)
            st.subheader("الواجبات"); st.dataframe(homework, use_container_width=True)
