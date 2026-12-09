import altair as alt
import pandas as pd
import requests
import streamlit as st
from datetime import date

KOLOM = ["Tanggal", "Jenis", "Kategori", "Nominal"]

st.set_page_config(
    page_title="Ledger — Penghitung Penghasilan",
    page_icon="◆",
    layout="centered",
)

st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', sans-serif;
        }

        .stApp {
            background:
                radial-gradient(circle at 12% 0%, rgba(16, 185, 129, 0.11), transparent 42%),
                radial-gradient(circle at 92% 10%, rgba(245, 158, 11, 0.08), transparent 38%),
                #0b0e14;
            color: #f1f5f9;
        }

        [data-testid="stHeader"] {
            background: #0b0e14 !important;
            border-bottom: 1px solid rgba(148, 163, 184, 0.12);
        }

        [data-testid="stHeader"] * {
            color: #cbd5e1 !important;
        }

        .block-container {
            padding-top: 3.6rem !important;
            padding-bottom: 3rem;
            max-width: 720px;
        }

        .app-eyebrow {
            display: inline-block;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.14em;
            text-transform: uppercase;
            color: #10b981;
            background: rgba(16, 185, 129, 0.12);
            border: 1px solid rgba(16, 185, 129, 0.28);
            padding: 4px 10px;
            border-radius: 999px;
            margin-bottom: 0.65rem;
        }

        .app-title {
            font-size: 2rem;
            font-weight: 700;
            letter-spacing: -0.03em;
            line-height: 1.15;
            color: #f8fafc;
            margin: 0;
        }

        .app-subtitle {
            color: #94a3b8;
            font-size: 0.92rem;
            margin-top: 0.4rem;
            margin-bottom: 1.5rem;
        }

        .kpi-grid {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 12px;
            margin: 1rem 0 1.4rem 0;
        }

        @media (max-width: 600px) {
            .kpi-grid {
                grid-template-columns: 1fr;
            }
        }

        .kpi-card {
            background: rgba(20, 26, 36, 0.88);
            border: 1px solid rgba(148, 163, 184, 0.14);
            border-radius: 16px;
            padding: 15px 16px;
        }

        .kpi-label {
            font-size: 0.75rem;
            color: #94a3b8;
            font-weight: 500;
            margin-bottom: 6px;
        }

        .kpi-value {
            font-size: 1.2rem;
            font-weight: 700;
            font-variant-numeric: tabular-nums;
            letter-spacing: -0.02em;
        }

        .val-in { color: #34d399; }
        .val-out { color: #fb7185; }
        .val-net { color: #fbbf24; }

        .section-head {
            font-size: 0.8rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.1em;
            color: #94a3b8;
            margin: 1.6rem 0 0.75rem 0;
        }

        [data-testid="stForm"] {
            background: rgba(19, 25, 35, 0.92);
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 18px;
            padding: 18px 18px 12px 18px;
        }

        .stButton > button,
        [data-testid="stFormSubmitButton"] > button,
        [data-testid="stDownloadButton"] > button {
            background: #10b981 !important;
            color: #062118 !important;
            font-weight: 700 !important;
            border: none !important;
            border-radius: 12px !important;
            padding: 0.6rem 1.1rem !important;
        }

        .stButton > button *,
        [data-testid="stFormSubmitButton"] > button *,
        [data-testid="stDownloadButton"] > button * {
            color: #062118 !important;
        }

        [data-testid="stDataFrame"] {
            border-radius: 14px;
            overflow: hidden;
            border: 1px solid rgba(148, 163, 184, 0.16);
            background: rgba(19, 25, 35, 0.92);
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def get_api_key() -> str:
    return st.secrets.get("FIREBASE_API_KEY", "")


def get_project_id() -> str:
    return st.secrets.get("FIREBASE_PROJECT_ID", "")


def auth_email_password(mode: str, email: str, password: str) -> dict:
    api_key = get_api_key()
    if not api_key:
        return {"error": "FIREBASE_API_KEY belum diisi di Streamlit Secrets."}

    endpoint = "signInWithPassword" if mode == "login" else "signUp"
    url = f"https://identitytoolkit.googleapis.com/v1/accounts:{endpoint}?key={api_key}"
    payload = {
        "email": email.strip(),
        "password": password,
        "returnSecureToken": True,
    }
    resp = requests.post(url, json=payload, timeout=15)
    data = resp.json()
    if resp.status_code != 200:
        msg = data.get("error", {}).get("message", "Autentikasi gagal.")
        return {"error": msg}
    return data


def muat_transaksi_user(uid: str, id_token: str) -> pd.DataFrame:
    project_id = get_project_id()
    if not project_id:
        return pd.DataFrame(columns=KOLOM)

    url = (
        f"https://firestore.googleapis.com/v1/projects/{project_id}"
        f"/databases/(default)/documents/users/{uid}/transaksi"
    )
    headers = {"Authorization": f"Bearer {id_token}"}
    resp = requests.get(url, headers=headers, timeout=15)
    if resp.status_code != 200:
        return pd.DataFrame(columns=KOLOM)

    docs = resp.json().get("documents", [])
    rows = []
    for doc in docs:
        fields = doc.get("fields", {})
        nominal_raw = fields.get("Nominal", {}).get("doubleValue")
        if nominal_raw is None:
            nominal_raw = fields.get("Nominal", {}).get("integerValue", 0)
        rows.append(
            {
                "Tanggal": fields.get("Tanggal", {}).get("stringValue", ""),
                "Jenis": fields.get("Jenis", {}).get("stringValue", ""),
                "Kategori": fields.get("Kategori", {}).get("stringValue", ""),
                "Nominal": float(nominal_raw or 0),
            }
        )
    if not rows:
        return pd.DataFrame(columns=KOLOM)
    return pd.DataFrame(rows, columns=KOLOM)


def simpan_transaksi_user(uid: str, id_token: str, row: dict) -> bool:
    project_id = get_project_id()
    if not project_id:
        return False

    url = (
        f"https://firestore.googleapis.com/v1/projects/{project_id}"
        f"/databases/(default)/documents/users/{uid}/transaksi"
    )
    headers = {"Authorization": f"Bearer {id_token}"}
    body = {
        "fields": {
            "Tanggal": {"stringValue": str(row["Tanggal"])},
            "Jenis": {"stringValue": str(row["Jenis"])},
            "Kategori": {"stringValue": str(row["Kategori"])},
            "Nominal": {"doubleValue": float(row["Nominal"])},
        }
    }
    resp = requests.post(url, headers=headers, json=body, timeout=15)
    return resp.status_code in (200, 201)


def hapus_semua_transaksi_user(uid: str, id_token: str) -> None:
    project_id = get_project_id()
    if not project_id:
        return

    base_url = (
        f"https://firestore.googleapis.com/v1/projects/{project_id}"
        f"/databases/(default)/documents/users/{uid}/transaksi"
    )
    headers = {"Authorization": f"Bearer {id_token}"}
    resp = requests.get(base_url, headers=headers, timeout=15)
    if resp.status_code == 200:
        for doc in resp.json().get("documents", []):
            doc_name = doc.get("name", "")
            if doc_name:
                requests.delete(
                    f"https://firestore.googleapis.com/v1/{doc_name}",
                    headers=headers,
                    timeout=15,
                )


st.markdown('<div class="app-eyebrow">Personal Cashflow</div>', unsafe_allow_html=True)
st.markdown('<h1 class="app-title">Buku Kas & Penghasilan</h1>', unsafe_allow_html=True)

if "user" not in st.session_state:
    st.session_state.user = None

if not st.session_state.user:
    st.markdown(
        '<p class="app-subtitle">Masuk atau daftar akun dulu supaya catatanmu privat dan tidak tercampur dengan orang lain.</p>',
        unsafe_allow_html=True,
    )
    tab_login, tab_daftar = st.tabs(["Masuk", "Daftar Akun"])

    with tab_login:
        with st.form("form_login"):
            email_in = st.text_input("Email")
            pass_in = st.text_input("Password", type="password")
            btn_login = st.form_submit_button("Masuk", use_container_width=True)
            if btn_login:
                if not email_in or not pass_in:
                    st.warning("Isi email dan password dulu.")
                else:
                    res = auth_email_password("login", email_in, pass_in)
                    if "error" in res:
                        st.error(f"Gagal masuk: {res['error']}")
                    else:
                        st.session_state.user = {
                            "uid": res["localId"],
                            "email": res["email"],
                            "idToken": res["idToken"],
                        }
                        st.rerun()

    with tab_daftar:
        with st.form("form_daftar"):
            email_up = st.text_input("Email Baru")
            pass_up = st.text_input("Password (minimal 6 karakter)", type="password")
            btn_daftar = st.form_submit_button("Buat Akun", use_container_width=True)
            if btn_daftar:
                if len(pass_up) < 6 or not email_up:
                    st.warning("Isi email valid dan password minimal 6 karakter.")
                else:
                    res = auth_email_password("signup", email_up, pass_up)
                    if "error" in res:
                        st.error(f"Gagal daftar: {res['error']}")
                    else:
                        st.session_state.user = {
                            "uid": res["localId"],
                            "email": res["email"],
                            "idToken": res["idToken"],
                        }
                        st.rerun()
    st.stop()

user = st.session_state.user
st.markdown(
    f'<p class="app-subtitle">Akun aktif: <b>{user["email"]}</b> — data terpisah per akun.</p>',
    unsafe_allow_html=True,
)

col_info, col_out = st.columns([3, 1])
with col_info:
    st.caption("Data tersimpan aman di Firestore per akun.")
with col_out:
    if st.button("Keluar", use_container_width=True):
        st.session_state.user = None
        st.rerun()

df = muat_transaksi_user(user["uid"], user["idToken"])

with st.form("form_transaksi", clear_on_submit=True):
    col1, col2 = st.columns(2)
    with col1:
        tanggal = st.date_input("Tanggal", value=date.today())
        jenis = st.selectbox("Jenis Arus", ["Pemasukan", "Pengeluaran"])
    with col2:
        kategori = st.text_input("Kategori / Sumber", placeholder="Gaji, Freelance, Kopi...")
        nominal = st.number_input("Nominal (Rp)", min_value=0, step=5000)

    simpan = st.form_submit_button("Simpan Catatan", use_container_width=True)

    if simpan:
        if kategori.strip() == "" or nominal <= 0:
            st.warning("Isi kategori dan nominal lebih dari Rp 0 dulu.")
        else:
            ok = simpan_transaksi_user(
                user["uid"],
                user["idToken"],
                {
                    "Tanggal": str(tanggal),
                    "Jenis": jenis,
                    "Kategori": kategori.strip(),
                    "Nominal": float(nominal),
                },
            )
            if ok:
                st.rerun()
            else:
                st.error("Gagal menyimpan ke Firestore. Cek FIREBASE_PROJECT_ID di Secrets.")

if not df.empty:
    total_masuk = float(df[df["Jenis"] == "Pemasukan"]["Nominal"].sum())
    total_keluar = float(df[df["Jenis"] == "Pengeluaran"]["Nominal"].sum())
    saldo_bersih = total_masuk - total_keluar

    st.markdown(
        f"""
        <div class="kpi-grid">
            <div class="kpi-card">
                <div class="kpi-label">Pemasukan</div>
                <div class="kpi-value val-in">Rp {total_masuk:,.0f}</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Pengeluaran</div>
                <div class="kpi-value val-out">Rp {total_keluar:,.0f}</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Saldo Bersih</div>
                <div class="kpi-value val-net">Rp {saldo_bersih:,.0f}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="section-head">Perbandingan Arus Kas</div>', unsafe_allow_html=True)
    df_chart = pd.DataFrame(
        {
            "Jenis": ["Pemasukan", "Pengeluaran"],
            "Total": [total_masuk, total_keluar],
        }
    )

    chart = (
        alt.Chart(df_chart)
        .mark_bar(cornerRadiusTopLeft=8, cornerRadiusTopRight=8, size=52)
        .encode(
            x=alt.X(
                "Jenis:N",
                title=None,
                axis=alt.Axis(labelColor="#e2e8f0", labelFontSize=12, labelAngle=0),
            ),
            y=alt.Y(
                "Total:Q",
                title="Rupiah (Rp)",
                axis=alt.Axis(
                    labelColor="#94a3b8",
                    titleColor="#94a3b8",
                    gridColor="rgba(148,163,184,0.12)",
                ),
            ),
            color=alt.Color(
                "Jenis:N",
                scale=alt.Scale(
                    domain=["Pemasukan", "Pengeluaran"],
                    range=["#10b981", "#f43f5e"],
                ),
                legend=None,
            ),
            tooltip=[
                alt.Tooltip("Jenis:N"),
                alt.Tooltip("Total:Q", format=",.0f", title="Nominal (Rp)"),
            ],
        )
        .properties(height=240, background="#131923")
        .configure_view(strokeWidth=0, fill="#131923")
        .configure_axis(domainColor="rgba(148,163,184,0.2)")
    )
    st.altair_chart(chart, use_container_width=True)

    st.markdown('<div class="section-head">Riwayat Transaksi</div>', unsafe_allow_html=True)
    st.dataframe(df, use_container_width=True, hide_index=True)

    col_dl, col_del = st.columns(2)
    with col_dl:
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Export CSV",
            data=csv,
            file_name="buku_kas.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with col_del:
        if st.button("Reset Data", use_container_width=True):
            hapus_semua_transaksi_user(user["uid"], user["idToken"])
            st.rerun()
else:
    st.info("Belum ada catatan untuk akun ini. Masukkan transaksi pertamamu di form atas.")
