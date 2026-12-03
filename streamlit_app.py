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
DATA = np.array([
    25.18, 24.54, 25.35, 25.95, 25.21,
    24.41, 25.29, 25.19, 25.94, 25.98,
    25.68, 25.41, 24.80, 25.36, 25.61,
    25.52, 24.82, 25.15, 25.50, 24.16,
    25.49, 25.26, 24.72, 25.41, 25.28,
    24.37, 26.11, 26.07, 25.81, 25.62,
    24.13, 24.65, 24.70, 25.56, 25.28,
    25.27, 23.64, 25.17, 24.15, 25.19
], dtype=float)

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
st.markdown("""
<style>

.stApp {
    background:
        radial-gradient(circle at 10% 5%, rgba(14,165,233,.16), transparent 28%),
        radial-gradient(circle at 95% 15%, rgba(139,92,246,.15), transparent 28%),
        linear-gradient(135deg,#f5fbff 0%,#f8f7ff 52%,#eefaf8 100%);
}

.block-container {
    max-width: 1450px;
    padding-top: 1.4rem;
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
""", unsafe_allow_html=True)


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
            (LAMBDA / (2.0 - LAMBDA))
            * (1.0 - (1.0 - LAMBDA) ** (2 * t))
        )

        ucl[i] = MU0 + L_EWMA * se
        lcl[i] = MU0 - L_EWMA * se

    signal = (ewma > ucl) | (ewma < lcl)

    return ewma, ucl, lcl, signal


def xbar_r_analysis(values):
    values = np.asarray(values, dtype=float)

    group_count = len(values) // SUBGROUP_SIZE
    usable = values[:group_count * SUBGROUP_SIZE]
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

    valid = np.where(
        signal_array & (observations >= start_obs)
    )[0]

    if len(valid) == 0:
        return None, None

    first = int(valid[0] + 1)
    delay = first - start_obs + 1

    return first, delay


def scenario_analysis(delta_sigma, onset):
    shifted = DATA.copy()

    shift_amount = delta_sigma * SIGMA0
    shifted[onset - 1:] += shift_amount

    # ---------------------
    # Xbar-R
    # ---------------------
    xb, rr, xsig, rsig, xrsig = xbar_r_analysis(shifted)

    group_end_obs = np.arange(
        SUBGROUP_SIZE,
        SUBGROUP_SIZE * len(xb) + 1,
        SUBGROUP_SIZE
    )

    eligible = np.where(
        xrsig & (group_end_obs >= onset)
    )[0]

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

    delays = {
        "X̄–R": xr_delay,
        "CUSUM": c_delay,
        "EWMA": e_delay
    }

    detected = {
        k: v for k, v in delays.items()
        if v is not None
    }

    if detected:
        best_delay = min(detected.values())

        winners = [
            method
            for method, delay in detected.items()
            if delay == best_delay
        ]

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
        "winner_delay": best_delay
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
        font=dict(
            family="Arial",
            color="#183449"
        ),
        hovermode="x unified",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.03,
            xanchor="left",
            x=0
        )
    )

    fig.update_xaxes(
        showgrid=True,
        gridcolor="rgba(120,150,165,.13)"
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor="rgba(120,150,165,.13)"
    )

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
        unsafe_allow_html=True
    )


# ============================================================
# REFERANS PROSESİN DURUMU
# ============================================================
real_xb, real_rr, real_xsig, real_rsig, real_xrsig = xbar_r_analysis(DATA)

real_z, real_cp, real_cm, real_csig = cusum_analysis(DATA)

real_ewma, real_eucl, real_elcl, real_esig = ewma_analysis(DATA)

reference_ok = (
    not real_xrsig.any()
    and not real_csig.any()
    and not real_esig.any()
)

spec_rate = np.mean(
    (DATA >= LSL) & (DATA <= USL)
) * 100.0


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
    unsafe_allow_html=True
)


# ============================================================
# KPI KARTLARI
# ============================================================
c1, c2, c3, c4, c5 = st.columns(5)

with c1:
    metric_card(
        "Gözlem Sayısı",
        "40",
        "Bitmiş Ürün Başlangıç"
    )

with c2:
    metric_card(
        "Proses Ortalaması",
        f"{MU0:.4f} mg",
        f"Hedef: {TARGET:.1f} mg"
    )

with c3:
    metric_card(
        "Standart Sapma",
        f"{SIGMA0:.4f} mg",
        "Örnek standart sapma"
    )

with c4:
    metric_card(
        "Spesifikasyonda",
        f"%{spec_rate:.1f}",
        f"{LSL:.1f} – {USL:.1f} mg"
    )

with c5:
    metric_card(
        "Referans Proses",
        "KONTROLDE" if reference_ok else "UYARI",
        "3 yöntem birlikte"
    )


# ============================================================
# SEKME YAPISI
# ============================================================
tab1, tab2, tab3, tab4 = st.tabs([
    "🏠 Genel Bakış",
    "📈 Kontrol Grafikleri",
    "🧪 Yapay Kayma Testi",
    "🔎 Hesaplamalar ve Veri"
])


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
            kontrol dışı bir sinyal üretmemiştir. Referans proses
            kontrol altında kabul edilmiştir.
            </div>
            """,
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            """
            <div class="red-box">
            ⚠️ Referans proses içinde en az bir kontrol grafiği
            kontrol dışı sinyal üretmiştir.
            </div>
            """,
            unsafe_allow_html=True
        )

    st.write("")

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=np.arange(1, 41),
        y=DATA,
        mode="lines+markers",
        name="Dolum ağırlığı",
        line=dict(color="#087f8c", width=3),
        marker=dict(size=7, color="#0ea5a5")
    ))

    fig.add_hline(
        y=TARGET,
        line_dash="dash",
        line_color="#2563eb",
        annotation_text="Hedef 25 mg"
    )

    fig.add_hline(
        y=USL,
        line_dash="dot",
        line_color="#dc3545",
        annotation_text="USL 27,5"
    )

    fig.add_hline(
        y=LSL,
        line_dash="dot",
        line_color="#dc3545",
        annotation_text="LSL 22,5"
    )

    fig.update_layout(
        title="40 Gerçek Dolum Ağırlığı Ölçümü",
        xaxis_title="Gözlem No",
        yaxis_title="Dolum Ağırlığı (mg)"
    )

    chart_style(fig, 430)

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            f"""
            <div class="panel">
            <b>📦 X̄–R</b><br><br>
            Alt grup sayısı: <b>8</b><br>
            Alt grup büyüklüğü: <b>5</b><br>
            X̄ merkez çizgisi: <b>{XBARBAR:.4f}</b><br>
            R̄: <b>{RBAR:.4f}</b>
            </div>
            """,
            unsafe_allow_html=True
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
            unsafe_allow_html=True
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
            unsafe_allow_html=True
        )


# ============================================================
# TAB 2 - KONTROL GRAFİKLERİ
# ============================================================
with tab2:

    st.markdown("### Shewhart X̄ kontrol grafiği")

    gx = np.arange(1, len(real_xb) + 1)

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=gx,
        y=real_xb,
        mode="lines+markers",
        name="X̄",
        line=dict(color="#2563eb", width=3),
        marker=dict(size=9)
    ))

    fig.add_hline(
        y=XBARBAR,
        line_color="#0f766e",
        annotation_text="CL"
    )

    fig.add_hline(
        y=X_UCL,
        line_dash="dash",
        line_color="#dc3545",
        annotation_text="UCL"
    )

    fig.add_hline(
        y=X_LCL,
        line_dash="dash",
        line_color="#dc3545",
        annotation_text="LCL"
    )

    fig.update_layout(
        xaxis_title="Alt Grup",
        yaxis_title="X̄ (mg)"
    )

    chart_style(fig)

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )

    st.markdown("### R kontrol grafiği")

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=gx,
        y=real_rr,
        mode="lines+markers",
        name="R",
        line=dict(color="#8b5cf6", width=3),
        marker=dict(size=9)
    ))

    fig.add_hline(
        y=RBAR,
        line_color="#0f766e",
        annotation_text="R̄"
    )

    fig.add_hline(
        y=R_UCL,
        line_dash="dash",
        line_color="#dc3545",
        annotation_text="UCL"
    )

    fig.add_hline(
        y=R_LCL,
        line_dash="dash",
        line_color="#dc3545",
        annotation_text="LCL"
    )

    fig.update_layout(
        xaxis_title="Alt Grup",
        yaxis_title="R (mg)"
    )

    chart_style(fig)

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )

    st.markdown("### CUSUM")

    obs = np.arange(1, 41)

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=obs,
        y=real_cp,
        mode="lines",
        name="C⁺",
        line=dict(color="#0ea5e9", width=3)
    ))

    fig.add_trace(go.Scatter(
        x=obs,
        y=real_cm,
        mode="lines",
        name="C⁻",
        line=dict(color="#8b5cf6", width=3)
    ))

    fig.add_hline(
        y=H,
        line_dash="dash",
        line_color="#dc3545",
        annotation_text="h = 5"
    )

    fig.update_layout(
        xaxis_title="Gözlem No",
        yaxis_title="CUSUM"
    )

    chart_style(fig)

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )

    st.markdown("### EWMA")

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=obs,
        y=real_ewma,
        mode="lines+markers",
        name="EWMA Zₜ",
        line=dict(color="#0f9d76", width=3),
        marker=dict(size=5)
    ))

    fig.add_trace(go.Scatter(
        x=obs,
        y=real_eucl,
        mode="lines",
        name="UCL",
        line=dict(color="#dc3545", dash="dash")
    ))

    fig.add_trace(go.Scatter(
        x=obs,
        y=real_elcl,
        mode="lines",
        name="LCL",
        line=dict(color="#dc3545", dash="dash")
    ))

    fig.add_hline(
        y=MU0,
        line_color="#475569",
        annotation_text="CL"
    )

    fig.update_layout(
        xaxis_title="Gözlem No",
        yaxis_title="EWMA"
    )

    chart_style(fig)

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )


# ============================================================
# TAB 3 - YAPAY KAYMA
# ============================================================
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
        unsafe_allow_html=True
    )

    st.write("")

    a, b = st.columns([1, 1])

    with a:
        onset = st.slider(
            "Kaymanın başlayacağı gözlem",
            min_value=6,
            max_value=31,
            value=11,
            step=1
        )

    with b:
        selected_delta = st.selectbox(
            "Grafikte gösterilecek kayma",
            [0.25, 0.50, 1.00, 1.50, 2.00],
            index=1,
            format_func=lambda x: f"+{x:.2f}σ".replace(".", ",")
        )

    deltas = [0.25, 0.50, 1.00, 1.50, 2.00]

    rows = []

    scenario_results = {}

    for delta in deltas:
        res = scenario_analysis(delta, onset)

        scenario_results[delta] = res

        def result_text(first, delay):
            if first is None:
                return "Tespit edilmedi"

            return f"{first}. gözlem • Süre {delay}"

        rows.append({
            "Kayma": f"+{delta:.2f}σ".replace(".", ","),
            "Kayma (mg)": round(res["shift_mg"], 4),

            "X̄–R": result_text(
                res["xr_first"],
                res["xr_delay"]
            ),

            "CUSUM": result_text(
                res["c_first"],
                res["c_delay"]
            ),

            "EWMA": result_text(
                res["e_first"],
                res["e_delay"]
            ),

            "En erken tespit": res["winner"]
        })

    result_df = pd.DataFrame(rows)

    st.dataframe(
        result_df,
        use_container_width=True,
        hide_index=True
    )

    selected = scenario_results[selected_delta]

    st.markdown("---")
    st.markdown(
        f"### Seçili Senaryo: +{selected_delta:.2f}σ".replace(".", ",")
    )

    m1, m2, m3, m4 = st.columns(4)

    with m1:
        metric_card(
            "Gerçek Kayma",
            f"{selected['shift_mg']:.4f} mg",
            "σ × kayma büyüklüğü"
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
                else "40 gözlem içinde yok"
            )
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
                else "40 gözlem içinde yok"
            )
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
                else "40 gözlem içinde yok"
            )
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
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            """
            <div class="red-box">
            ⚠️ Seçilen kayma 40 gözlem içinde üç yöntem tarafından
            da tespit edilmemiştir.
            </div>
            """,
            unsafe_allow_html=True
        )

    st.write("")

    # Kaydırılmış veri
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=obs,
        y=DATA,
        mode="lines",
        name="Gerçek veri",
        line=dict(
            color="#94a3b8",
            width=2,
            dash="dot"
        )
    ))

    fig.add_trace(go.Scatter(
        x=obs,
        y=selected["shifted"],
        mode="lines+markers",
        name="Yapay kaymalı veri",
        line=dict(
            color="#e11d48",
            width=3
        ),
        marker=dict(size=6)
    ))

    fig.add_vline(
        x=onset,
        line_dash="dash",
        line_color="#f59e0b",
        annotation_text="Kayma başlangıcı"
    )

    fig.update_layout(
        title=dict(text="Gerçek Veri ve Yapay Kaydırılmış Seri", x=0.02, xanchor="left", y=0.98, yanchor="top", font=dict(size=21, color="#183449")),
        xaxis_title="Gözlem No",
        yaxis_title="Dolum Ağırlığı (mg)"
    )

    chart_style(fig, 430)
    fig.update_layout(legend=dict(orientation="h", yanchor="top", y=-0.18, xanchor="center", x=0.5, font=dict(size=13)), margin=dict(l=18, r=18, t=78, b=92))

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )

    # Sinyal süresi karşılaştırması
    labels = ["X̄–R", "CUSUM", "EWMA"]

    delays = [
        selected["xr_delay"],
        selected["c_delay"],
        selected["e_delay"]
    ]

    display_delays = [
        d if d is not None else 0
        for d in delays
    ]

    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=labels,
        y=display_delays,
        text=[
            str(d) if d is not None else "Tespit yok"
            for d in delays
        ],
        textposition="outside",
        marker_color=[
            "#2563eb",
            "#8b5cf6",
            "#0f9d76"
        ]
    ))

    fig.update_layout(
        title="Sinyal Alma Süresi Karşılaştırması",
        yaxis_title="Gözlem Sayısı"
    )

    chart_style(fig, 380)

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )


# ============================================================
# TAB 4 - HESAPLAMALAR VE VERİ
# ============================================================
with tab4:

    st.markdown("### 🔎 Sistem nasıl karar veriyor?")

    st.markdown(
        f"""
        <div class="panel">

        <b>1. Referans proses</b><br>
        μ₀ = <b>{MU0:.5f} mg</b><br>
        σ₀ = <b>{SIGMA0:.5f} mg</b>

        <br><br>

        <b>2. Yapay kayma</b><br>
        Yeni değer = Gerçek değer + δ × σ₀

        <br><br>

        <b>3. CUSUM</b><br>
        Standartlaştırılmış veri:
        Zᵢ = (Xᵢ − μ₀) / σ₀<br>
        k = {K}, h = {H}

        <br><br>

        <b>4. EWMA</b><br>
        Zₜ = λXₜ + (1−λ)Zₜ₋₁<br>
        λ = {LAMBDA}, L = {L_EWMA}

        <br><br>

        <b>5. Performans ölçütü</b><br>
        Sinyal alma süresi =
        İlk sinyal gözlemi − Kayma başlangıcı + 1

        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("### Referans kontrol limitleri")

    limit_df = pd.DataFrame({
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
            "EWMA L"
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
            L_EWMA
        ]
    })

    st.dataframe(
        limit_df,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### Kullanılan 40 gerçek ölçüm")

    data_df = pd.DataFrame({
        "Gözlem No": np.arange(1, 41),
        "Bitmiş Ürün Başlangıç Dolum Ağırlığı (mg)": DATA
    })

    st.dataframe(
        data_df,
        use_container_width=True,
        hide_index=True,
        height=430
    )

    st.download_button(
        "⬇️ 40 veriyi CSV olarak indir",
        data=data_df.to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name="kapsul_dolum_40_veri.csv",
        mime="text/csv"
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

