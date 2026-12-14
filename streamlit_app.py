from decimal import Decimal, ROUND_HALF_UP
import math
import numpy as np
import pandas as pd
import streamlit as st
import plotly.graph_objects as go

# ============================================================
# SAYFA AYARLARI
# ============================================================
st.set_page_config(
    page_title="Kapsül Dolum Ağırlığı | Erken Uyarı Sistemi",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ============================================================
# PROJE VERİSİ - 40 GERÇEK BİTMİŞ ÜRÜN BAŞLANGIÇ ÖLÇÜMÜ
# ============================================================
DATA = np.array(
    [
        25.18,
        24.54,
        25.35,
        25.95,
        25.21,
        24.41,
        25.29,
        25.19,
        25.94,
        25.98,
        25.68,
        25.41,
        24.80,
        25.36,
        25.61,
        25.52,
        24.82,
        25.15,
        25.50,
        24.16,
        25.49,
        25.26,
        24.72,
        25.41,
        25.28,
        24.37,
        26.11,
        26.07,
        25.81,
        25.62,
        24.13,
        24.65,
        24.70,
        25.56,
        25.28,
        25.27,
        23.64,
        25.17,
        24.15,
        25.19,
    ],
    dtype=float,
)

# ============================================================
# SABİT PARAMETRELER
# ============================================================
TARGET = 25.0
LSL = 22.5
USL = 27.5

SUBGROUP_SIZE = 5

# Xbar-R sabitleri n=5
A2 = 0.577
D3 = 0.0
D4 = 2.114

# CUSUM
K = 0.5
H = 5.0

# EWMA
LAMBDA = 0.20
L_EWMA = 3.0

MU0 = float(np.mean(DATA))
SIGMA0 = float(np.std(DATA, ddof=1))

GROUPS = DATA.reshape(-1, SUBGROUP_SIZE)
XBAR_REF = GROUPS.mean(axis=1)
R_REF = np.ptp(GROUPS, axis=1)

XBARBAR = float(XBAR_REF.mean())
RBAR = float(R_REF.mean())

X_UCL = XBARBAR + A2 * RBAR
X_LCL = XBARBAR - A2 * RBAR

R_UCL = D4 * RBAR
R_LCL = D3 * RBAR


# ============================================================
# TASARIM
# ============================================================
st.markdown(
    """
<style>

.stApp {
    background:
        radial-gradient(circle at 10% 5%, rgba(14,165,233,.16), transparent 28%),
        radial-gradient(circle at 95% 15%, rgba(139,92,246,.15), transparent 28%),
        linear-gradient(135deg,#f5fbff 0%,#f8f7ff 52%,#eefaf8 100%);
}

.block-container {
    max-width: 1450px;
    padding-top: 4.5rem;
    padding-bottom: 3rem;
}

.hero {
    background: linear-gradient(120deg,#071b33 0%,#0b4b6c 50%,#087f8c 100%);
    padding: 30px 34px;
    border-radius: 24px;
    box-shadow: 0 18px 45px rgba(10,45,75,.20);
    color: white;
    margin-bottom: 22px;
    position: relative;
    overflow: hidden;
}

.hero:after {
    content:"";
    position:absolute;
    width:300px;
    height:300px;
    border-radius:50%;
    background:rgba(255,255,255,.07);
    right:-80px;
    top:-150px;
}

.hero h1 {
    margin:0;
    font-size:2.4rem;
    color:white;
}

.hero p {
    margin:8px 0 0 0;
    color:#d9f5ff;
    font-size:1.02rem;
}

.badge {
    display:inline-block;
    background:rgba(255,255,255,.15);
    border:1px solid rgba(255,255,255,.24);
    padding:6px 12px;
    border-radius:999px;
    margin-bottom:12px;
    font-weight:700;
    font-size:.83rem;
}

.metric-card {
    background:rgba(255,255,255,.92);
    border:1px solid rgba(128,157,180,.22);
    padding:19px 20px;
    border-radius:18px;
    box-shadow:0 8px 25px rgba(24,58,82,.08);
    min-height:118px;
}

.metric-label {
    color:#687d8e;
    font-size:.78rem;
    font-weight:800;
    letter-spacing:.06em;
    text-transform:uppercase;
}

.metric-value {
    font-size:1.72rem;
    font-weight:900;
    color:#102a43;
    margin-top:6px;
}

.metric-sub {
    color:#78909c;
    font-size:.80rem;
    margin-top:3px;
}

.panel {
    background:rgba(255,255,255,.93);
    border:1px solid rgba(120,150,170,.20);
    border-radius:20px;
    padding:22px;
    box-shadow:0 10px 28px rgba(20,55,80,.07);
    margin-top:12px;
}

.green-box {
    background:linear-gradient(135deg,#e9fbf4,#f5fffb);
    border:1px solid #b8ecd8;
    border-left:6px solid #15a66b;
    border-radius:14px;
    padding:16px 18px;
    color:#126a47;
    font-weight:750;
}

.red-box {
    background:linear-gradient(135deg,#fff0f1,#fff9f9);
    border:1px solid #f3c4c7;
    border-left:6px solid #d7434c;
    border-radius:14px;
    padding:16px 18px;
    color:#a62d34;
    font-weight:750;
}

.blue-box {
    background:linear-gradient(135deg,#eef7ff,#f6fbff);
    border:1px solid #c7e4fa;
    border-left:6px solid #208dcc;
    border-radius:14px;
    padding:16px 18px;
    color:#145d88;
}

div[data-baseweb="tab-list"] {
    gap:8px;
}

button[data-baseweb="tab"] {
    background:white;
    border-radius:12px 12px 0 0;
    padding:9px 17px;
    font-weight:800;
}

.stButton > button {
    border-radius:12px;
    border:0;
    background:linear-gradient(100deg,#0b78b5,#0b9b8b);
    color:white;
    font-weight:800;
}

[data-testid="stDataFrame"] {
    border-radius:15px;
    overflow:hidden;
}

hr {
    border:none;
    border-top:1px solid rgba(115,145,165,.22);
}

</style>
""",
    unsafe_allow_html=True,
)


# ============================================================
# ANALİZ FONKSİYONLARI
# ============================================================
def cusum_analysis(values):
    values = np.asarray(values, dtype=float)

    z = (values - MU0) / SIGMA0

    c_plus = np.zeros(len(values))
    c_minus = np.zeros(len(values))

    cp = 0.0
    cm = 0.0

    for i, zi in enumerate(z):
        cp = max(0.0, cp + zi - K)
        cm = max(0.0, cm - zi - K)

        c_plus[i] = cp
        c_minus[i] = cm

    signal = (c_plus > H) | (c_minus > H)

    return z, c_plus, c_minus, signal


def ewma_analysis(values):
    values = np.asarray(values, dtype=float)

    ewma = np.zeros(len(values))
    ucl = np.zeros(len(values))
    lcl = np.zeros(len(values))

    previous = MU0

    for i, x in enumerate(values):
        t = i + 1

        ewma[i] = LAMBDA * x + (1.0 - LAMBDA) * previous
        previous = ewma[i]

        se = SIGMA0 * math.sqrt(
            (LAMBDA / (2.0 - LAMBDA)) * (1.0 - (1.0 - LAMBDA) ** (2 * t))
        )

        ucl[i] = MU0 + L_EWMA * se
        lcl[i] = MU0 - L_EWMA * se

    signal = (ewma > ucl) | (ewma < lcl)

    return ewma, ucl, lcl, signal


def xbar_r_analysis(values):
    values = np.asarray(values, dtype=float)

    group_count = len(values) // SUBGROUP_SIZE
    usable = values[: group_count * SUBGROUP_SIZE]
    groups = usable.reshape(-1, SUBGROUP_SIZE)

    xb = groups.mean(axis=1)
    rr = np.ptp(groups, axis=1)

    x_signal = (xb > X_UCL) | (xb < X_LCL)
    r_signal = (rr > R_UCL) | (rr < R_LCL)

    combined = x_signal | r_signal

    return xb, rr, x_signal, r_signal, combined


def first_signal_after(signal_array, start_obs):
    signal_array = np.asarray(signal_array, dtype=bool)

    observations = np.arange(1, len(signal_array) + 1)

    valid = np.where(signal_array & (observations >= start_obs))[0]

    if len(valid) == 0:
        return None, None

    first = int(valid[0] + 1)
    delay = first - start_obs + 1

    return first, delay


def scenario_analysis(delta_sigma, onset):
    shifted = DATA.copy()

    shift_amount = delta_sigma * SIGMA0
    shifted[onset - 1 :] += shift_amount

    # ---------------------
    # Xbar-R
    # ---------------------
    xb, rr, xsig, rsig, xrsig = xbar_r_analysis(shifted)

    group_end_obs = np.arange(SUBGROUP_SIZE, SUBGROUP_SIZE * len(xb) + 1, SUBGROUP_SIZE)

    eligible = np.where(xrsig & (group_end_obs >= onset))[0]

    if len(eligible):
        xr_first = int(group_end_obs[eligible[0]])
        xr_delay = xr_first - onset + 1
    else:
        xr_first = None
        xr_delay = None

    # ---------------------
    # CUSUM
    # ---------------------
    z, cp, cm, csig = cusum_analysis(shifted)
    c_first, c_delay = first_signal_after(csig, onset)

    # ---------------------
    # EWMA
    # ---------------------
    ez, eu, el, esig = ewma_analysis(shifted)
    e_first, e_delay = first_signal_after(esig, onset)

    delays = {"X̄–R": xr_delay, "CUSUM": c_delay, "EWMA": e_delay}

    detected = {k: v for k, v in delays.items() if v is not None}

    if detected:
        best_delay = min(detected.values())

        winners = [method for method, delay in detected.items() if delay == best_delay]

        winner = " / ".join(winners)
    else:
        best_delay = None
        winner = "Tespit edilmedi"

    return {
        "delta": delta_sigma,
        "shift_mg": shift_amount,
        "shifted": shifted,
        "xb": xb,
        "rr": rr,
        "xr_signal": xrsig,
        "z": z,
        "c_plus": cp,
        "c_minus": cm,
        "c_signal": csig,
        "ewma": ez,
        "ewma_ucl": eu,
        "ewma_lcl": el,
        "ewma_signal": esig,
        "xr_first": xr_first,
        "xr_delay": xr_delay,
        "c_first": c_first,
        "c_delay": c_delay,
        "e_first": e_first,
        "e_delay": e_delay,
        "winner": winner,
        "winner_delay": best_delay,
    }


# ============================================================
# PLOTLY YARDIMCILARI
# ============================================================
def chart_style(fig, height=390):
    fig.update_layout(
        height=height,
        margin=dict(l=18, r=18, t=50, b=30),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(255,255,255,.70)",
        font=dict(family="Arial", color="#183449"),
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.03, xanchor="left", x=0),
    )

    fig.update_xaxes(showgrid=True, gridcolor="rgba(120,150,165,.13)")

    fig.update_yaxes(showgrid=True, gridcolor="rgba(120,150,165,.13)")

    return fig


def metric_card(label, value, sub=""):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-sub">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def fmt(value, digits=4):
    # Yalnızca ekranda Excel ile aynı yuvarlama kuralını uygula.
    number = Decimal(str(round(float(value), 12)))
    return str(
        number.quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP)
    ).replace(".", ",")


def delta_label(d):
    return f"{d:+.2f}σ".replace(".", ",")


obs = np.arange(1, len(DATA) + 1)
ends = obs[SUBGROUP_SIZE - 1 :: SUBGROUP_SIZE]
DELTAS = (-2.0, -1.5, -1.0, -0.5, -0.25, 0.25, 0.5, 1.0, 1.5, 2.0)
SOURCE_URL = ""  # Doğrulanmış makale veya veri seti bağlantısı buraya eklenebilir.


def control_plots(values, onset=None):
    """Tüm grafiklerde x ekseni gözlem no. X̄ ve R noktaları grup sonundadır."""
    xb, rr, xs, rs, _ = xbar_r_analysis(values)
    _, cp, cm, cs = cusum_analysis(values)
    ew, eu, el, es = ewma_analysis(values)
    charts = [
        ("X̄", ends, [("X̄", xb)], xs, XBARBAR, X_LCL, X_UCL, "Ortalama (mg)"),
        ("R", ends, [("R", rr)], rs, RBAR, R_LCL, R_UCL, "Açıklık (mg)"),
        ("CUSUM", obs, [("C⁺", cp), ("C⁻", cm)], cs, 0, None, H, "Birikimli sapma"),
        ("EWMA", obs, [("EWMA", ew)], es, MU0, el, eu, "EWMA (mg)"),
    ]
    for title, x, curves, flags, center, low, high, unit in charts:
        st.markdown(f"#### {title} kontrol grafiği")
        fig = go.Figure()
        for (name, y), color in zip(curves, ["#087f8c", "#7845d5"]):
            fig.add_scatter(
                x=x.tolist(),
                y=y.tolist(),
                name=name,
                mode="lines+markers",
                marker_size=6,
                line=dict(color=color, width=2.6),
            )
        fig.add_hline(y=center, line_color="#486175", line_width=1.4)
        for bound, label in [
            (low, "AKL"),
            (high, "h = 5" if title == "CUSUM" else "ÜKL"),
        ]:
            if bound is not None:
                fig.add_scatter(
                    x=[1, len(DATA)] if np.isscalar(bound) else x.tolist(),
                    y=[bound, bound] if np.isscalar(bound) else bound.tolist(),
                    name=label,
                    mode="lines",
                    line=dict(color="#c73451", dash="dash", width=1.6),
                )
        if onset is not None:
            fig.add_vline(x=onset, line_color="#e79212", line_dash="dot", line_width=2)
        hits = np.flatnonzero(flags & (x >= (onset or 1)))
        if hits.size:
            i = hits[0]
            signal_y = max(y[i] for _, y in curves)
            fig.add_scatter(
                x=[int(x[i])],
                y=[signal_y],
                mode="markers",
                marker=dict(
                    symbol="diamond",
                    size=14,
                    color="#df173f",
                    line=dict(color="white", width=1),
                ),
                name=f"İlk sinyal · {x[i]}. gözlem",
            )
        fig.update_layout(
            xaxis_title="Gözlem no" if x is obs else "Alt grubun son gözlemi",
            yaxis_title=unit,
            separators=",.",
        )
        chart_style(fig, 360)
        fig.update_xaxes(
            range=[0, len(DATA) + 1],
            tickvals=([1] + ends.tolist() if x is obs else ends.tolist()),
        )
        fig.update_layout(legend=dict(y=-0.22, yanchor="top"), margin=dict(t=15, b=90))
        st.plotly_chart(
            fig, key=f"{title}_{onset or 0}", config={"displayModeBar": False}
        )
        if title == "CUSUM":
            st.caption(
                "C⁺ ve C⁻ için ortak karar sınırı h = 5. Sıfır, birikimin başlangıç ve sıfırlanma değeridir."
            )
        else:
            st.caption(
                f"Merkez {fmt(center)} mg  ·  "
                + ("Son gözlemde " if title == "EWMA" else "")
                + f"AKL {fmt(np.ravel(low)[-1])} mg  ·  ÜKL {fmt(np.ravel(high)[-1])} mg"
            )


def export_csv(df, label, filename):
    st.download_button(
        label,
        df.to_csv(index=False, sep=";", decimal=",", float_format="%.8f").encode(
            "utf-8-sig"
        ),
        file_name=filename + ".csv",
        mime="text/csv",
        key=filename,
    )


def detail_tables(values):
    z, cp, cm, cs = cusum_analysis(values)
    ew, eu, el, es = ewma_analysis(values)
    xb, rr, xs, rs, _ = xbar_r_analysis(values)
    individual = pd.DataFrame(
        {
            "Gözlem": obs,
            "Ağırlık (mg)": values,
            "z": z,
            "C⁺": cp,
            "C⁻": cm,
            "CUSUM sinyali": cs,
            "EWMA": ew,
            "AKL": el,
            "ÜKL": eu,
            "EWMA sinyali": es,
        }
    )
    grouped = pd.DataFrame(
        {
            "Grup": np.arange(1, len(ends) + 1),
            "Başlangıç": ends - SUBGROUP_SIZE + 1,
            "Bitiş": ends,
            "X̄ (mg)": xb,
            "R (mg)": rr,
            "X̄ sinyali": xs,
            "R sinyali": rs,
        }
    )
    return individual, grouped


# REFERANS PROSESİN DURUMU
# ============================================================
real_xb, real_rr, real_xsig, real_rsig, real_xrsig = xbar_r_analysis(DATA)

real_z, real_cp, real_cm, real_csig = cusum_analysis(DATA)

real_ewma, real_eucl, real_elcl, real_esig = ewma_analysis(DATA)

reference_ok = not real_xrsig.any() and not real_csig.any() and not real_esig.any()

spec_rate = np.mean((DATA >= LSL) & (DATA <= USL)) * 100.0


# ============================================================
# HERO
# ============================================================
st.markdown(
    """
    <div class="hero">
        <div class="badge">💊 KALİTE KONTROL • ERKEN UYARI SİSTEMİ</div>
        <h1>Kapsül Dolum Ağırlığı Kontrol Paneli</h1>
        <p>
        Shewhart X̄–R, CUSUM ve EWMA yöntemleriyle küçük ve sürekli
        proses kaymalarının karşılaştırmalı erken tespiti
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# KPI KARTLARI
# ============================================================
c1, c2, c3, c4, c5 = st.columns(5)

with c1:
    metric_card("Gözlem Sayısı", "40", "Bitmiş Ürün Başlangıç")

with c2:
    metric_card("Proses Ortalaması", f"{fmt(MU0)} mg", f"Hedef: {TARGET:.1f} mg")

with c3:
    metric_card("Standart Sapma", f"{fmt(SIGMA0)} mg", "Örnek standart sapma")

with c4:
    metric_card("Spesifikasyonda", f"%{spec_rate:.1f}", f"{LSL:.1f} – {USL:.1f} mg")

with c5:
    metric_card(
        "Referans Proses",
        "SİNYAL YOK" if reference_ok else "UYARI",
        "3 yöntem birlikte",
    )


# ============================================================
# SEKME YAPISI
# ============================================================
tab1, tab2, tab3, tab4 = st.tabs(
    [
        "🏠 Genel Bakış",
        "📈 Kontrol Grafikleri",
        "🧪 Yapay Kayma Testi",
        "🔎 Hesaplamalar ve Veri",
    ]
)


# ============================================================
# TAB 1 - GENEL BAKIŞ
# ============================================================
with tab1:

    st.markdown("### Gerçek proses görünümü")

    if reference_ok:
        st.markdown(
            """
            <div class="green-box">
            ✅ Referans veri setinde X̄–R, CUSUM ve EWMA yöntemleri
            kontrol dışı bir sinyal üretmemiştir.
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div class="red-box">
            ⚠️ Referans proses içinde en az bir kontrol grafiği
            kontrol dışı sinyal üretmiştir.
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.write("")

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=np.arange(1, 41),
            y=DATA,
            mode="lines+markers",
            name="Dolum ağırlığı",
            line=dict(color="#087f8c", width=3),
            marker=dict(size=7, color="#0ea5a5"),
        )
    )

    fig.add_hline(
        y=TARGET, line_dash="dash", line_color="#2563eb", annotation_text="Hedef 25 mg"
    )

    fig.add_hline(
        y=USL, line_dash="dot", line_color="#dc3545", annotation_text="USL 27,5"
    )

    fig.add_hline(
        y=LSL, line_dash="dot", line_color="#dc3545", annotation_text="LSL 22,5"
    )

    fig.update_layout(
        title="40 Gerçek Dolum Ağırlığı Ölçümü",
        xaxis_title="Gözlem No",
        yaxis_title="Dolum Ağırlığı (mg)",
    )

    chart_style(fig, 430)

    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            f"""
            <div class="panel">
            <b>📦 X̄–R</b><br><br>
            Alt grup sayısı: <b>8</b><br>
            Alt grup büyüklüğü: <b>5</b><br>
            X̄ merkez çizgisi: <b>{fmt(XBARBAR)}</b><br>
            R̄: <b>{fmt(RBAR)}</b>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            f"""
            <div class="panel">
            <b>📈 CUSUM</b><br><br>
            k = <b>{K}</b><br>
            h = <b>{H}</b><br>
            C⁺ maksimum: <b>{real_cp.max():.3f}</b><br>
            C⁻ maksimum: <b>{real_cm.max():.3f}</b>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col3:
        st.markdown(
            f"""
            <div class="panel">
            <b>📉 EWMA</b><br><br>
            λ = <b>{LAMBDA}</b><br>
            L = <b>{L_EWMA}</b><br>
            Başlangıç: <b>μ₀</b><br>
            Kontrol limitleri: <b>Zamana bağlı</b>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.info(
        "25 mg ürün hedefidir. Grafiklerin referans ortalaması 40 ölçümden hesaplanan 25,17325 mg değeridir. Spesifikasyona uygunluk ve istatistiksel kontrol ayrı değerlendirilir."
    )
    st.caption(
        "Bu sonuçlar aynı 40 gözlemden hesaplanan sınırlarla yapılan ön değerlendirmedir. Sekiz alt grup, uzun dönem kararlılığı tek başına kanıtlamaz."
    )

with tab2:
    st.markdown("### Referans serinin kontrol grafikleri")
    st.caption(
        "X̄ ve R için her beş ölçüm bir alt grup oluşturur. CUSUM ve EWMA her ölçümde güncellenir."
    )
    control_plots(DATA)

with tab3:

    st.markdown("### 🧪 Yapay Kayma ve Erken Tespit Deneyi")

    st.markdown(
        """
        <div class="blue-box">
        Referans proses ilk bölümde normal bırakılır. Seçilen gözlemden
        itibaren proses ortalamasına kalıcı bir yapay kayma eklenir.
        X̄–R, CUSUM ve EWMA aynı kaydırılmış seriyi izler.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")

    a, b = st.columns([1, 1])

    with a:
        onset = st.slider(
            "Kaymanın başlayacağı gözlem", min_value=6, max_value=31, value=11, step=1
        )

    with b:
        selected_delta = st.selectbox(
            "Grafikte gösterilecek kayma",
            DELTAS,
            index=DELTAS.index(0.5),
            format_func=delta_label,
        )
    remaining = len(DATA) - onset + 1
    st.caption(
        f"{onset}–{len(DATA)}. gözlemler kaydırıldı. İzleme süresi {remaining} gözlem. Referans sınırları sabit tutuldu."
    )
    st.info(
        "X̄–R her 5. gözlemde, CUSUM ve EWMA her gözlemde karar verir. Kayma bir grubun ortasında başlarsa o grupta iki dönemden de ölçüm bulunur. Sonuçlar bu seriye özgüdür."
    )
    deltas = DELTAS

    rows = []

    scenario_results = {}

    for delta in deltas:
        res = scenario_analysis(delta, onset)

        scenario_results[delta] = res

        def result_text(first, delay):
            if first is None:
                return "Tespit edilmedi"

            return f"{first}. gözlem • Süre {delay}"

        rows.append(
            {
                "Kayma": delta_label(delta),
                "Kayma (mg)": round(res["shift_mg"], 4),
                "X̄–R": result_text(res["xr_first"], res["xr_delay"]),
                "CUSUM": result_text(res["c_first"], res["c_delay"]),
                "EWMA": result_text(res["e_first"], res["e_delay"]),
                "En erken tespit": res["winner"],
            }
        )

    result_df = pd.DataFrame(rows)

    st.dataframe(result_df, width="stretch", hide_index=True)

    selected = scenario_results[selected_delta]

    st.markdown("---")
    st.markdown(f"### Seçili Senaryo: {selected_delta:+.2f}σ".replace(".", ","))

    m1, m2, m3, m4 = st.columns(4)

    with m1:
        metric_card(
            "Uygulanan Kayma", f"{selected['shift_mg']:.4f} mg", "σ × kayma büyüklüğü"
        )

    with m2:
        metric_card(
            "X̄–R Tespit",
            (
                f"{selected['xr_delay']} gözlem"
                if selected["xr_delay"] is not None
                else "Yok"
            ),
            (
                f"İlk sinyal: {selected['xr_first']}"
                if selected["xr_first"]
                else f"Kayma sonrası {remaining} gözlemde yok"
            ),
        )

    with m3:
        metric_card(
            "CUSUM Tespit",
            (
                f"{selected['c_delay']} gözlem"
                if selected["c_delay"] is not None
                else "Yok"
            ),
            (
                f"İlk sinyal: {selected['c_first']}"
                if selected["c_first"]
                else f"Kayma sonrası {remaining} gözlemde yok"
            ),
        )

    with m4:
        metric_card(
            "EWMA Tespit",
            (
                f"{selected['e_delay']} gözlem"
                if selected["e_delay"] is not None
                else "Yok"
            ),
            (
                f"İlk sinyal: {selected['e_first']}"
                if selected["e_first"]
                else f"Kayma sonrası {remaining} gözlemde yok"
            ),
        )

    st.write("")

    if selected["winner_delay"] is not None:
        st.markdown(
            f"""
            <div class="green-box">
            🏆 <b>En erken tespit:</b> {selected["winner"]}
            &nbsp; • &nbsp;
            <b>Sinyal alma süresi:</b>
            {selected["winner_delay"]} gözlem
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
            <div class="red-box">
            Kayma başlangıcından itibaren {remaining} gözlemde hiçbir yöntem sinyal vermedi.
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.write("")

    st.markdown("#### Sinyal alma süresi")
    durations = dict(
        zip(
            ["X̄–R", "CUSUM", "EWMA"],
            [selected[key + "_delay"] for key in ("xr", "c", "e")],
        )
    )
    found = {k: v for k, v in durations.items() if v is not None}
    if found:
        bar = go.Figure(
            go.Bar(
                x=list(found),
                y=list(found.values()),
                text=list(found.values()),
                textposition="outside",
                marker_color=[
                    {"X̄–R": "#2563eb", "CUSUM": "#8b5cf6", "EWMA": "#0f9d76"}[k]
                    for k in found
                ],
            )
        )
        chart_style(bar, 300)
        bar.update_yaxes(
            title="Gözlem sayısı",
            range=[0, max(found.values()) * 1.25],
            tickformat="d",
            dtick=max(1, max(found.values()) // 5),
        )
        st.plotly_chart(bar, config={"displayModeBar": False})
        if len(found) < 3:
            st.caption("Sinyal vermeyen yöntemler grafiğe dahil edilmedi.")
    st.markdown("#### Gerçek veri ve yapay kaydırılmış seri")
    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=obs,
            y=DATA,
            mode="lines",
            name="Gerçek veri",
            line=dict(color="#94a3b8", width=2, dash="dot"),
        )
    )

    fig.add_trace(
        go.Scatter(
            x=obs,
            y=selected["shifted"],
            mode="lines+markers",
            name="Yapay kaymalı veri",
            line=dict(color="#e11d48", width=3),
            marker=dict(size=6),
        )
    )

    fig.add_vline(
        x=onset,
        line_dash="dash",
        line_color="#f59e0b",
        annotation_text="Kayma başlangıcı",
    )

    fig.update_layout(xaxis_title="Gözlem No", yaxis_title="Dolum Ağırlığı (mg)")

    chart_style(fig, 430)
    fig.update_layout(
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.18,
            xanchor="center",
            x=0.5,
            font=dict(size=13),
        ),
        margin=dict(l=18, r=18, t=78, b=92),
    )

    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

    st.markdown(
        f"### Kaydırılmış serinin kontrol grafikleri · {delta_label(selected_delta)}"
    )
    st.caption(
        "Turuncu çizgi kayma başlangıcını, kırmızı elmas her grafiğin kayma sonrası ilk sinyalini gösterir. X̄–R için iki grafikten erken sinyal veren esas alınır."
    )
    control_plots(selected["shifted"], onset)
    with st.expander("Senaryo hesapları ve indirilebilir tablolar"):
        export_csv(result_df, "Tüm senaryoları indir", f"senaryolar_{onset}")
        for name, table in zip(
            ["Bireysel", "Gruplu"], detail_tables(selected["shifted"])
        ):
            st.dataframe(table, hide_index=True)
            export_csv(
                table,
                name + " hesapları indir",
                f"{name}_{onset}_{selected_delta:+.2f}",
            )

with tab4:
    st.markdown("### Hesaplamalar ve karar kuralları")
    st.write(
        "Formüllerde LCL alt kontrol limitini (AKL), UCL üst kontrol limitini (ÜKL) gösterir. 40 bireysel ölçümün ortalaması 25,17325 mg, örnek standart sapması yaklaşık 0,58608 mg. Hesaplamalarda yuvarlama yapılmaz."
    )
    with st.expander("X̄–R • Alt grupların ortalaması ve açıklığı"):
        st.latex(
            r"\bar X_j=\frac{1}{5}\sum_{i=1}^5 X_{ji},\quad R_j=\max_i X_{ji}-\min_i X_{ji}"
        )
        st.latex(
            r"\mathrm{LCL}_{\bar X},\ \mathrm{UCL}_{\bar X}=\bar{\bar X}\mp A_2\bar R"
        )
        st.latex(r"\mathrm{LCL}_R=D_3\bar R,\qquad \mathrm{UCL}_R=D_4\bar R")
        st.write(
            "n = 5 için A₂ = 0,577, D₃ = 0 ve D₄ = 2,114. İki grafikten biri sınır dışına çıktığında grup sonunda sinyal oluşur."
        )
    with st.expander("CUSUM • İki yönlü birikimli sapma"):
        st.latex(r"z_i=(X_i-\mu_0)/\sigma_0,\qquad C_0^+=C_0^-=0")
        st.latex(r"C_i^+=\max(0,C_{i-1}^++z_i-k)")
        st.latex(r"C_i^-=\max(0,C_{i-1}^--z_i-k)")
        st.write(
            "k = 0,5 referans katsayısıdır. C⁺ artışları, C⁻ azalışları izler. İkisinden biri h = 5 karar sınırını aşarsa sinyal oluşur."
        )
    with st.expander("EWMA • Zamana bağlı kontrol sınırları"):
        st.latex(r"E_0=\mu_0,\quad E_i=\lambda X_i+(1-\lambda)E_{i-1}")
        st.latex(
            r"\mathrm{LCL}_i,\ \mathrm{UCL}_i=\mu_0\mp L\sigma_0\sqrt{\frac{\lambda}{2-\lambda}[1-(1-\lambda)^{2i}]}"
        )
        st.write(
            "λ = 0,2 güncel ölçümün ağırlığıdır. L = 3 sınır genişliğini belirler. Eᵢ kendi sınırlarının dışına çıkarsa sinyal oluşur."
        )
    with st.expander("Yapay kayma ve sinyal alma süresi"):
        st.latex(
            r"X'_i=X_i+\delta\sigma_0\,\mathbf{1}_{i\geq t_0},\qquad D=t_{ilk}-t_0+1"
        )
        st.write(
            "δ işaretli kayma büyüklüğü, t₀ başlangıç gözlemidir. İlk sinyal kaymanın başladığı gözlemdeyse süre 1 olur. Sinyal yoksa süre hesaplanmaz. Tek seri üzerindeki bu süre ARL tahmini değildir."
        )
    st.markdown("### Referans kontrol limitleri")

    limit_df = pd.DataFrame(
        {
            "Parametre": [
                "μ₀",
                "σ₀",
                "X̄ CL",
                "X̄ UCL",
                "X̄ LCL",
                "R̄",
                "R UCL",
                "R LCL",
                "CUSUM k",
                "CUSUM h",
                "EWMA λ",
                "EWMA L",
            ],
            "Değer": [
                MU0,
                SIGMA0,
                XBARBAR,
                X_UCL,
                X_LCL,
                RBAR,
                R_UCL,
                R_LCL,
                K,
                H,
                LAMBDA,
                L_EWMA,
            ],
        }
    )

    limit_df["Değer"] = limit_df["Değer"].map(fmt)
    st.dataframe(limit_df, hide_index=True, height=465)
    st.markdown("### Referans verileri ve hesap sonuçları")
    for label, table in zip(["Bireysel", "Gruplu"], detail_tables(DATA)):
        st.dataframe(table, hide_index=True, height=325)
        export_csv(table, label + " hesapları indir", "referans_" + label)
    export_csv(
        pd.DataFrame({"Gözlem": obs, "Dolum ağırlığı (mg)": DATA}),
        "40 ölçümü CSV olarak indir",
        "kapsul_dolum_40_veri",
    )
    st.markdown("#### Veri ve yöntem kaynakları")
    st.write(
        "Proje verisi • Bitmiş Ürün Başlangıç grubundan seçilen 40 kapsül dolum ağırlığı (mg)."
    )
    if SOURCE_URL:
        st.markdown(f"[Özgün veri kaynağı]({SOURCE_URL})")
    st.markdown(
        "[NIST · CUSUM](https://www.itl.nist.gov/div898/software/dataplot/refman1/auxillar/cusum.htm) · [NIST · EWMA](https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc324.htm)"
    )
# ============================================================
# ALT BİLGİ
# ============================================================
st.markdown("---")

st.caption(
    "Kalite Kontrol Dönem Projesi • "
    "Shewhart X̄–R • CUSUM • EWMA • "
    "Yapay Kayma • Sinyal Alma Süresi"
)
