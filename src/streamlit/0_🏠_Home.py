"""
FinSight Analytics - Main Dashboard App

Configures the multi-page Streamlit application.
"""
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="FinSight Analytics",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": "https://github.com/yourusername/finsight-analytics",
        "Report a bug": "https://github.com/yourusername/finsight-analytics/issues",
        "About": "# FinSight Analytics\nPlataforma de análise de crédito inteligente."
    }
)

# Import and apply clean macOS theme
from theme import apply_theme, footer
apply_theme()


def main():
    """Main dashboard entry point."""
    
    # Sidebar - Clean and minimal
    with st.sidebar:
        st.markdown("## FinSight")
        st.caption("Analytics Platform")
        st.markdown("---")
        
        # Navigation hint
        st.markdown("""
        **Navegação**
        
        Use o menu acima para navegar entre as páginas.
        """)
        
        st.markdown("---")
        
        # Status - Minimal
        st.caption("Status dos Serviços")
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("🟢 API")
            st.markdown("🟢 DB")
        with col2:
            st.markdown("🟢 Redis")
            st.markdown("🟢 Neon")

    # Main content - Welcome page
    st.title("FinSight Analytics")
    st.markdown("Plataforma de Análise de Crédito Inteligente")
    
    st.markdown("""
    Bem-vindo ao **FinSight Analytics**! Esta plataforma oferece análise de crédito 
    inteligente usando tecnologias de ponta em IA e processamento de documentos.
    """)
    
    st.markdown("---")
    
    # Quick stats
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Total Clientes",
            value="50",
            delta="+12%",
        )

    with col2:
        st.metric(
            label="Documentos",
            value="122",
            delta="+23",
        )

    with col3:
        st.metric(
            label="Score Médio",
            value="594",
            delta="+15",
        )

    with col4:
        st.metric(
            label="Taxa Aprovação",
            value="78%",
            delta="+3%",
        )

    st.markdown("---")
    
    # Quick actions
    st.markdown("### Ações Rápidas")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="info-card">
            <h4>👤 Novo Cliente</h4>
            <p style="color: #6E6E73; font-size: 0.9rem;">Cadastre um novo cliente no sistema.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Cadastrar Cliente", key="btn_new_client"):
            st.switch_page("pages/2_👤_Clientes.py")

    with col2:
        st.markdown("""
        <div class="info-card">
            <h4>📄 Upload Documento</h4>
            <p style="color: #6E6E73; font-size: 0.9rem;">Faça upload de documentos para análise.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Upload Documento", key="btn_upload_doc"):
            st.switch_page("pages/3_📄_Documentos.py")

    with col3:
        st.markdown("""
        <div class="info-card">
            <h4>💳 Calcular Score</h4>
            <p style="color: #6E6E73; font-size: 0.9rem;">Calcule o score de crédito de um cliente.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Calcular Score", key="btn_calc_score"):
            st.switch_page("pages/4_💳_Credito.py")

    st.markdown("---")
    
    # Recent activity
    st.markdown("### Atividade Recente")
    
    import pandas as pd
    
    activities = pd.DataFrame({
        "Horário": ["10:30", "10:25", "10:20", "10:15", "10:10"],
        "Evento": [
            "Novo cliente cadastrado",
            "Score calculado: 780",
            "Documento processado",
            "Score calculado: 620",
            "Upload de documento"
        ],
        "Cliente": ["João Silva", "Maria Santos", "Pedro Lima", "Ana Costa", "Carlos Oliveira"],
        "Status": ["✅", "✅", "✅", "⚠️", "✅"]
    })
    
    st.dataframe(activities, hide_index=True, use_container_width=True)

    footer()


if __name__ == "__main__":
    main()
