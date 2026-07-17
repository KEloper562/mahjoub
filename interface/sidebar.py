import streamlit as st

def render_sidebar():
    st.sidebar.header("🎛️ الإعدادات")

    colors = {"أسود استخباراتي": (0,0,0), "رمادي غامق": (0.2,0.2,0.2)}
    color = st.sidebar.selectbox("لون التغطية", list(colors.keys()))

    st.sidebar.subheader("🔐 ملفات مشفرة")
    password = st.sidebar.text_input("كلمة المرور", type="password")

    st.sidebar.subheader("⚙️ الحد الأقصى للحجم")
    max_size_mb = st.sidebar.number_input("أقصى حجم للملف (MB)", 1, 200, 50)

    st.sidebar.subheader("🤖 الخيارات التلقائية")
    auto_email = st.sidebar.checkbox("إيميلات", True)
    auto_phone = st.sidebar.checkbox("هواتف", True)
    auto_numbers = st.sidebar.checkbox("أرقام (هويات، مبالغ، تواريخ)", True)
    smart = st.sidebar.checkbox("مسح ذكي (الاسم، العنوان..)", False)
    smart_wipe = st.sidebar.selectbox("وضع المسح الذكي", ["القيمة فقط", "المفتاح + القيمة"]) if smart else "القيمة فقط"

    st.sidebar.subheader("📝 خانات مخصصة")
    if 'fields' not in st.session_state:
        st.session_state.fields = []

    with st.sidebar.form("add_field", clear_on_submit=True):
        kw = st.text_input("المفتاح")
        col1, col2 = st.columns(2)
        with col1:
            dist = st.number_input("المسافة", 30, 600, 150, 10)
        with col2:
            dir_ = st.selectbox("جهة", ["يمين", "يسار"])
        mode = st.selectbox("النوع", ["مسافة", "نهاية السطر"])
        wipe = st.selectbox("نوع الشطب", ["القيمة فقط", "المفتاح + القيمة"])
        if st.form_submit_button("➕ إضافة") and kw.strip():
            st.session_state.fields.append({
                "keyword": kw.strip(),
                "offset": dist,
                "direction": "right" if dir_ == "يمين" else "left",
                "mode": "end" if mode == "نهاية السطر" else "offset",
                "wipe": "full" if wipe == "المفتاح + القيمة" else "value_only"
            })

    if st.session_state.fields:
        st.sidebar.markdown("---")
        for i, f in enumerate(st.session_state.fields):
            c1, c2 = st.sidebar.columns([4,1])
            mode_txt = "نهاية" if f["mode"]=="end" else f"{f['offset']}px"
            wipe_txt = "كامل" if f["wipe"]=="full" else "قيمة"
            c1.write(f"• {f['keyword']} ({mode_txt}, {wipe_txt} → {f['direction']})")
            if c2.button("✖️", key=f"del_{i}"):
                st.session_state.fields.pop(i)
                st.rerun()

    st.sidebar.subheader("✂️ حظر جملة كاملة")
    exact = st.sidebar.text_area("اكتب النص بالضبط", height=70, placeholder="مثال: يوسف بن محمد")

    return {
        "color": colors[color],
        "password": password if password else None,
        "max_size_mb": max_size_mb,
        "auto": {
            "email": auto_email,
            "phone": auto_phone,
            "numbers": auto_numbers,
            "smart": smart,
            "smart_wipe": "full" if smart_wipe == "المفتاح + القيمة" else "value_only"
        },
        "fields": st.session_state.fields,
        "exact": exact.strip() if exact.strip() else None
    }
