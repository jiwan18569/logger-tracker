# --- Page Config ---
st.set_page_config(
    page_title="Data Logger & Instrumentation Tracker",
    layout="wide"
)

# --- Hide Top Toolbar, Fork/GitHub Icons, Link Icons & Bottom Streamlit Badges ---
hide_streamlit_style = """
<style>
/* Top header bar (Fork, GitHub icon, 3-dots menu) hatane ke liye */
header[data-testid="stHeader"] {
    display: none !important;
}
[data-testid="stToolbar"] {
    display: none !important;
}
/* Title ke bagal wala link icon hatane ke liye */
[data-testid="stHeaderActionElements"] {
    display: none !important;
}
/* Neeche right corner ke 'Created by' aur 'Hosted with Streamlit' badges hatane ke liye */
footer {
    display: none !important;
}
[data-testid="stStatusWidget"] {
    display: none !important;
}
.viewerBadge_container__r5tak,
.viewerBadge_link__qRIco,
div[class*="viewerBadge"],
div[class*="StatusWidget"],
a[href*="streamlit.io/cloud"] {
    display: none !important;
}
/* Upar ka extra white space kam karne ke liye */
.block-container {
    padding-top: 1.5rem !important;
}
</style>
"""
st.markdown(hide_streamlit_style, unsafe_allow_html=True)
st.title("Data Logger & Instrumentation Tracker")
