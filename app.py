import streamlit as st
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime

st.set_page_config(page_title="منصة أهل القرآن", page_icon="📖", layout="wide")
st.markdown("<style>.stApp{direction:rtl;text-align:right} div[data-testid='stSidebar']{direction:rtl;text-align:right}</style>", unsafe_allow_html=True)

SURAHS_DATA = {"الفاتحة":7,"البقرة":286,"آل عمران":200,"النساء":176,"المائدة":120,"الأنعام":165,"الأعراف":206,"الأنفال":75,"التوبة":129,"يونس":109,"هود":123,"يوسف":111,"الرعد":43,"إبراهيم":52,"الحجر":99,"النحل":128,"الإسراء":111,"الكهف":110,"مريم":98,"طه":135,"الأنبياء":112,"الحج":78,"المؤمنون":118,"النور":64,"الفرقان":77,"الشعراء":227,"النمل":93,"القصص":88,"العنكبوت":69,"الروم":60,"لقمان":34,"السجدة":30,"الأحزاب":73,"سبأ":54,"فاطر":45,"يس":83,"الصافات":182,"ص":88,"الزمر":75,"غافر":85,"فصلت":54,"الشورى":53,"الزخرف":89,"الدخان":59,"الجاثية":37,"الأحقاف":35,"محمد":38,"الفتح":29,"الحجرات":18,"ق":45,"الذاريات":60,"الطور":49,"النجم":62,"القمر":55,"الرحمن":78,"الواقعة":96,"الحديد":29,"المجادلة":22,"الحشر":24,"الممتحنة":13,"الصف":14,"الجمعة":11,"المنافقون":11,"التغابن":18,"الطلاق":12,"التحريم":12,"الملك":30,"القلم":52,"الحاقة":52,"المعارج":44,"نوح":28,"الجن":28,"المزمل":20,"المدثر":56,"القيامة":40,"الإنسان":31,"المرسلات":50,"النبأ":40,"النازعات":46,"عبس":42,"التكوير":29,"الانفطار":19,"المطففين":36,"الانشقاق":25,"البروج":22,"الطارق":17,"الأعلى":19,"الغاشية":26,"الفجر":30,"البلد":20,"الشمس":15,"الليل":21,"الضحى":11,"الشرح":8,"التين":8,"العلق":19,"القدر":5,"البينة":8,"الزلزلة":8,"العاديات":11,"القارعة":11,"التكاثر":8,"العصر":3,"الهمزة":9,"الفيل":5,"قريش":4,"الماعون":7,"الكوثر":3,"الكافرون":6,"النصر":3,"المسد":5,"الإخلاص":4,"الفلق":5,"الناس":6}

@st.cache_resource
def get_sheet():
    creds = Credentials.from_service_account_info(
        st.secrets["gcp_service_account"],
        scopes=["https://www.googleapis.com/auth/spreadsheets"]
    )
    client = gspread.authorize(creds)
    return client.open_by_key(st.secrets["sheet_id"])

def load(name):
    ws = get_sheet().worksheet(name)
    data = ws.get_all_records()
    return pd.DataFrame(data), ws

def next_id(df):
    return 1 if df.empty else int(pd.to_numeric(df["id"]).max()) + 1

st.sidebar.title("📖 منصة تحفيظ القرآن")
menu = st.sidebar.radio("القائمة الرئيسية:", ["📊 لوحة المتابعة والإحصائيات","🎙️ تسجيل تسميع يومي","👨‍🎓 إدارة الطلاب والحلقات","📜 السجل الشامل"])

students_df, students_ws = load("students")
recitations_df, recitations_ws = load("recitations")

if menu == "📊 لوحة المتابعة والإحصائيات":
    st.title("📊 لوحة متابعة الحلقات والطلاب")
    c1,c2,c3 = st.columns(3)
    c1.metric("إجمالي الطلاب", len(students_df))
    c2.metric("إجمالي جلسات التسميع", len(recitations_df))
    avg = round(pd.to_numeric(students_df["memorized_juz"]).mean(),1) if not students_df.empty else 0
    c3.metric("متوسط الحفظ", f"{avg} جزء")
    if not students_df.empty:
        for _,r in students_df.iterrows():
            st.write(f"**{r['name']}** ({r['halaqa']}) — {r['memorized_juz']} / 30 جزء")
            st.progress(int(r["memorized_juz"])/30)

elif menu == "🎙️ تسجيل تسميع يومي":
    st.title("🎙️ تسجيل ورد التسميع اليومي")
    if students_df.empty:
        st.warning("يرجى إضافة طلاب أولاً.")
    else:
        opts = {f"{r['name']} ({r['halaqa']})": r['id'] for _,r in students_df.iterrows()}
        label = st.selectbox("اختر الطالب:", list(opts.keys()))
        surah = st.selectbox("اختر السورة:", list(SURAHS_DATA.keys()))
        max_a = SURAHS_DATA[surah]
        c1,c2 = st.columns(2)
        from_a = c1.number_input("من الآية:",1,max_a,1)
        to_a = c2.number_input("إلى الآية:",from_a,max_a,min(from_a+9,max_a))
        grade = st.select_slider("التقييم:",["يحتاج إعادة","جيد","جيد جداً","ممتاز"],value="ممتاز")
        notes = st.text_input("ملاحظات التجويد:")
        if st.button("✅ حفظ التسميع", type="primary"):
            recitations_ws.append_row([next_id(recitations_df), int(opts[label]), surah, int(from_a), int(to_a), grade, notes, datetime.now().strftime("%Y-%m-%d")])
            st.success("تم الحفظ في Google Sheets ✅")
            st.rerun()

elif menu == "👨‍🎓 إدارة الطلاب والحلقات":
    st.title("👨‍🎓 إدارة بيانات الطلاب")
    tab1,tab2 = st.tabs(["➕ إضافة طالب جديد","🔄 تحديث رصيد الحفظ"])
    with tab1:
        with st.form("add"):
            name = st.text_input("اسم الطالب الثلاثي:")
            age = st.number_input("العمر:",4,90,12)
            halaqa = st.selectbox("الحلقة:",["حلقة الفجر","حلقة العصر","حلقة المغرب","حلقة الإقراء والإجازة"])
            juz = st.slider("الأجزاء المحفوظة:",0,30,0)
            if st.form_submit_button("تسجيل الطالب") and name.strip():
                students_ws.append_row([next_id(students_df), name.strip(), int(age), halaqa, int(juz)])
                st.success(f"تم إضافة {name} ✅"); st.rerun()
    with tab2:
        if not students_df.empty:
            opts = {f"{r['name']} (الحالي: {r['memorized_juz']})": (i+2, int(r['memorized_juz'])) for i,(_,r) in enumerate(students_df.iterrows())}
            chosen = st.selectbox("اختر الطالب:", list(opts.keys()))
            row_num, cur = opts[chosen]
            new_juz = st.slider("العدد الجديد:",0,30,cur)
            if st.button("تحديث الرصيد"):
                students_ws.update_cell(row_num, 5, new_juz)
                st.success("تم التحديث ✅"); st.rerun()

elif menu == "📜 السجل الشامل":
    st.title("📜 سجل التسميع التفصيلي")
    if not recitations_df.empty and not students_df.empty:
        df = recitations_df.merge(students_df, left_on="student_id", right_on="id", suffixes=("","_s"))
        st.dataframe(df[["date","name","halaqa","surah","from_ayah","to_ayah","grade","notes"]], use_container_width=True)