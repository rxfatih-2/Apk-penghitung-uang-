import os
import altair as alt
import pandas as pd
import streamlit as st
from datetime import date

FILE_DATA = "data_transaksi.csv"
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


def muat_data() -> pd.DataFrame:
    if os.path.exists(FILE_DATA):
        df = pd.read_csv(FILE_DATA)
        if list(df.columns) == KOLOM:
            df["Nominal"] = pd.to_numeric(df["Nominal"], errors="coerce").fillna(0)
            return df
    return pd.DataFrame(columns=KOLOM)


def simpan_data(df: pd.DataFrame) -> None:
    df.to_csv(FILE_DATA, index=False)


if "df_transaksi" not in st.session_state:
    st.session_state.df_transaksi = muat_data()

st.markdown('<div class="app-eyebrow">Personal Cashflow</div>', unsafe_allow_html=True)
st.markdown('<h1 class="app-title">Buku Kas & Penghasilan</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="app-subtitle">Catat arus masuk-keluar tanpa ribet, pantau selisihnya, dan ekspor kapan saja.</p>',
    unsafe_allow_html=True,
)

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
            baris_baru = pd.DataFrame(
                [
                    {
                        "Tanggal": str(tanggal),
                        "Jenis": jenis,
                        "Kategori": kategori.strip(),
                        "Nominal": float(nominal),
                    }
                ]
            )
            st.session_state.df_transaksi = pd.concat(
                [st.session_state.df_transaksi, baris_baru],
                ignore_index=True,
            )
            simpan_data(st.session_state.df_transaksi)
            st.rerun()

df = st.session_state.df_transaksi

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
            st.session_state.df_transaksi = pd.DataFrame(columns=KOLOM)
            simpan_data(st.session_state.df_transaksi)
            st.rerun()
else:
    st.info("Belum ada catatan. Masukkan transaksi pertamamu di form atas.")
