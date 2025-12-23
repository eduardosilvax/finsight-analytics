"""
FinSight Analytics - Clean macOS-Style Theme

Minimalist design with white tones and subtle accents.
"""
import streamlit as st


# Clean color palette - macOS inspired
COLORS = {
    "primary": "#007AFF",      # Apple blue
    "primary_light": "#5AC8FA",
    "secondary": "#5856D6",    # Purple accent
    "accent": "#34C759",       # Apple green
    "success": "#34C759",
    "warning": "#FF9500",
    "error": "#FF3B30",
    "info": "#5AC8FA",
    "gray": "#8E8E93",
    "light_gray": "#F2F2F7",
    "dark": "#1C1C1E",
}


def apply_theme() -> None:
    """
    Apply clean macOS-style theme.
    """
    st.markdown(get_theme_css(), unsafe_allow_html=True)


def get_theme_css() -> str:
    """Generate clean, minimalist CSS."""
    return f"""
    <style>
        /* ===== Import SF Pro-like font ===== */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
        
        /* ===== Global Styles ===== */
        html, body, [class*="css"] {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        }}

        /* ===== Main Content Area ===== */
        .main > div {{
            padding: 1.5rem 2rem;
            max-width: 1400px;
        }}

        /* ===== Headers - Clean and Simple ===== */
        h1 {{
            color: #1D1D1F !important;
            font-weight: 600 !important;
            font-size: 2rem !important;
            letter-spacing: -0.02em;
        }}
        
        h2 {{
            color: #1D1D1F !important;
            font-weight: 600 !important;
            font-size: 1.5rem !important;
        }}
        
        h3, h4 {{
            color: #1D1D1F !important;
            font-weight: 500 !important;
        }}

        /* ===== Sidebar - Clean White/Light Gray ===== */
        section[data-testid="stSidebar"] {{
            background: #FAFAFA !important;
            border-right: 1px solid #E5E5E5;
        }}
        
        section[data-testid="stSidebar"] * {{
            color: #1D1D1F !important;
        }}
        
        section[data-testid="stSidebar"] .stSelectbox label,
        section[data-testid="stSidebar"] .stSlider label {{
            color: #6E6E73 !important;
            font-size: 0.85rem;
            font-weight: 500;
        }}

        /* Sidebar navigation items */
        section[data-testid="stSidebar"] [data-testid="stSidebarNavItems"] a {{
            border-radius: 8px;
            margin: 2px 8px;
            padding: 8px 12px !important;
            transition: background 0.15s ease;
        }}
        
        section[data-testid="stSidebar"] [data-testid="stSidebarNavItems"] a:hover {{
            background: #E8E8ED !important;
        }}
        
        section[data-testid="stSidebar"] [data-testid="stSidebarNavItems"] a[aria-selected="true"] {{
            background: #E8E8ED !important;
            font-weight: 500;
        }}

        /* ===== Metrics Cards - Clean White ===== */
        [data-testid="stMetric"] {{
            background: #FFFFFF;
            padding: 1.25rem;
            border-radius: 12px;
            border: 1px solid #E5E5EA;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
        }}
        
        [data-testid="stMetric"] label {{
            color: #6E6E73 !important;
            font-size: 0.85rem !important;
            font-weight: 500 !important;
        }}
        
        [data-testid="stMetric"] [data-testid="stMetricValue"] {{
            color: #1D1D1F !important;
            font-weight: 600 !important;
            font-size: 1.75rem !important;
        }}
        
        [data-testid="stMetric"] [data-testid="stMetricDelta"] {{
            color: {COLORS["success"]} !important;
        }}

        /* ===== Buttons - Minimal Apple Style ===== */
        .stButton > button {{
            background: {COLORS["primary"]} !important;
            color: white !important;
            border: none !important;
            border-radius: 8px;
            padding: 0.5rem 1.25rem;
            font-weight: 500;
            font-size: 0.9rem;
            transition: all 0.15s ease;
        }}
        
        .stButton > button:hover {{
            background: #0066CC !important;
            transform: translateY(-1px);
            box-shadow: 0 4px 12px rgba(0, 122, 255, 0.25);
        }}
        
        .stButton > button:active {{
            transform: translateY(0);
        }}

        /* Secondary/Ghost Buttons */
        .stButton > button[kind="secondary"] {{
            background: transparent !important;
            color: {COLORS["primary"]} !important;
            border: 1px solid #E5E5EA !important;
        }}

        /* ===== Download Button ===== */
        .stDownloadButton > button {{
            background: #F2F2F7 !important;
            color: {COLORS["primary"]} !important;
            border: none !important;
            border-radius: 8px;
        }}
        
        .stDownloadButton > button:hover {{
            background: #E5E5EA !important;
        }}

        /* ===== Tabs - Clean Underline Style ===== */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 0;
            background: transparent;
            border-bottom: 1px solid #E5E5EA;
        }}
        
        .stTabs [data-baseweb="tab"] {{
            border-radius: 0;
            padding: 12px 20px;
            background: transparent;
            color: #6E6E73;
            font-weight: 500;
            border-bottom: 2px solid transparent;
        }}
        
        .stTabs [aria-selected="true"] {{
            background: transparent !important;
            color: {COLORS["primary"]} !important;
            border-bottom: 2px solid {COLORS["primary"]} !important;
        }}

        /* ===== Input Fields - Clean Style ===== */
        .stTextInput input, .stTextArea textarea {{
            border-radius: 8px;
            border: 1px solid #E5E5EA;
            background: #FFFFFF;
            padding: 0.6rem 0.8rem;
        }}
        
        .stTextInput input:focus, .stTextArea textarea:focus {{
            border-color: {COLORS["primary"]} !important;
            box-shadow: 0 0 0 3px rgba(0, 122, 255, 0.12);
        }}

        /* ===== Select Box ===== */
        .stSelectbox [data-baseweb="select"] {{
            border-radius: 8px;
            border: 1px solid #E5E5EA;
        }}

        /* ===== Slider ===== */
        .stSlider [data-baseweb="slider"] [role="slider"] {{
            background-color: {COLORS["primary"]} !important;
        }}

        /* ===== DataFrames - Clean Table ===== */
        .stDataFrame {{
            border-radius: 12px;
            overflow: hidden;
            border: 1px solid #E5E5EA;
        }}
        
        .stDataFrame thead th {{
            background: #F9F9F9 !important;
            font-weight: 500 !important;
            color: #6E6E73 !important;
            font-size: 0.8rem !important;
            text-transform: uppercase;
            letter-spacing: 0.03em;
        }}

        /* ===== Progress Bars ===== */
        .stProgress > div > div {{
            background: {COLORS["primary"]} !important;
            border-radius: 10px;
        }}

        /* ===== Divider ===== */
        hr {{
            border-color: #E5E5EA !important;
            margin: 1.5rem 0;
        }}

        /* ===== Chat Messages ===== */
        .stChatMessage {{
            background: #F9F9F9;
            border-radius: 12px;
            border: 1px solid #E5E5EA;
        }}
        
        .stChatMessage[data-testid="assistant-message"] {{
            background: #FFFFFF;
        }}

        /* ===== Expander ===== */
        .streamlit-expanderHeader {{
            background: #F9F9F9;
            border-radius: 10px;
            font-weight: 500;
        }}

        /* ===== File Uploader ===== */
        .stFileUploader > div > button {{
            background: #F2F2F7 !important;
            color: {COLORS["primary"]} !important;
            border: 1px dashed #C7C7CC !important;
            border-radius: 12px;
        }}

        /* ===== Multiselect Tags ===== */
        .stMultiSelect [data-baseweb="tag"] {{
            background-color: {COLORS["primary"]} !important;
            color: white !important;
            border-radius: 6px;
        }}

        /* ===== Alerts - Subtle ===== */
        .stAlert {{
            border-radius: 10px;
            border: none;
        }}
        
        [data-testid="stAlertSuccess"] {{
            background: #E8F8ED;
            color: #1D6F42;
        }}
        
        [data-testid="stAlertInfo"] {{
            background: #E5F3FF;
            color: #0066CC;
        }}
        
        [data-testid="stAlertWarning"] {{
            background: #FFF4E5;
            color: #A65D00;
        }}
        
        [data-testid="stAlertError"] {{
            background: #FFE5E5;
            color: #CC0000;
        }}

        /* ===== Info Cards ===== */
        .info-card {{
            background: #FFFFFF;
            padding: 1.25rem;
            border-radius: 12px;
            border: 1px solid #E5E5EA;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
        }}

        /* ===== Footer ===== */
        .footer {{
            text-align: center;
            padding: 1.5rem 0;
            margin-top: 2rem;
            border-top: 1px solid #E5E5EA;
            font-size: 0.85rem;
            color: #8E8E93;
        }}

        /* ===== Scrollbar - Subtle ===== */
        ::-webkit-scrollbar {{
            width: 8px;
            height: 8px;
        }}
        
        ::-webkit-scrollbar-track {{
            background: transparent;
        }}
        
        ::-webkit-scrollbar-thumb {{
            background: #C7C7CC;
            border-radius: 4px;
        }}
        
        ::-webkit-scrollbar-thumb:hover {{
            background: #8E8E93;
        }}
    </style>
    """


def page_header(title: str, subtitle: str = None, icon: str = None) -> None:
    """
    Display a clean page header.
    """
    if icon:
        st.title(f"{icon} {title}")
    else:
        st.title(title)
    
    if subtitle:
        st.markdown(f"<p style='color: #6E6E73; margin-top: -0.5rem;'>{subtitle}</p>", unsafe_allow_html=True)
    
    st.markdown("---")


def footer() -> None:
    """Display consistent footer."""
    st.markdown("""
    <div class="footer">
        FinSight Analytics v0.1.0 · Built with Streamlit
    </div>
    """, unsafe_allow_html=True)
