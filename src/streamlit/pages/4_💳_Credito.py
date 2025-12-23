"""
FinSight Analytics - Credit Analysis Page

Credit scoring calculator and history.
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import numpy as np

# Import and apply theme
import sys
sys.path.insert(0, str(__file__).rsplit("/pages", 1)[0])
from theme import apply_theme, page_header, footer, COLORS

st.set_page_config(page_title="Crédito | FinSight", page_icon="💳", layout="wide")
apply_theme()

page_header("Análise de Crédito", "Cálculo e visualização de scores de crédito", "💳")

# Tabs
tab1, tab2, tab3 = st.tabs(["🧮 Calcular Score", "📊 Histórico", "📈 Analytics"])

with tab1:
    st.markdown("---")
    st.subheader("Calcular Score de Crédito")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Client selection
        client = st.selectbox(
            "Selecione o Cliente",
            ["João Silva", "Maria Santos", "Pedro Oliveira", "Ana Costa", "Carlos Lima"],
            key="calc_client"
        )
        
        st.markdown("---")
        
        # Score factors (sliders for demo)
        st.markdown("#### Fatores de Análise")
        
        income = st.slider("💰 Renda Mensal (R$)", 1000, 50000, 8500, step=500, key="income_slider")
        expenses = st.slider("💸 Despesas Mensais (R$)", 500, 30000, 4200, step=500, key="expenses_slider")
        debt = st.slider("📊 Dívidas Ativas (R$)", 0, 100000, 15000, step=1000, key="debt_slider")
        history_score = st.slider("📅 Histórico de Pagamentos (%)", 0, 100, 85, key="history_slider")
        docs_verified = st.slider("📄 Documentos Verificados (%)", 0, 100, 90, key="docs_slider")
        
        if st.button("🧮 Calcular Score", use_container_width=True, key="btn_calculate"):
            with st.spinner("Calculando score..."):
                import time
                time.sleep(1.5)
            
            # Calculate score (simplified formula)
            income_score = min(100, (income / 500) * 10)
            expense_ratio = min(100, max(0, 100 - (expenses / income * 100)))
            debt_ratio = max(0, 100 - (debt / income * 100))
            
            final_score = int(
                (income_score * 0.25 + 
                 expense_ratio * 0.20 + 
                 debt_ratio * 0.20 + 
                 history_score * 0.25 + 
                 docs_verified * 0.10) * 10
            )
            final_score = min(1000, max(0, final_score))
            
            # Risk level
            if final_score >= 800:
                risk = "🟢 Muito Baixo"
                risk_color = "#10B981"
                approved = True
            elif final_score >= 600:
                risk = "🟡 Baixo"
                risk_color = "#34D399"
                approved = True
            elif final_score >= 400:
                risk = "🟠 Médio"
                risk_color = "#FBBF24"
                approved = False
            else:
                risk = "🔴 Alto"
                risk_color = "#EF4444"
                approved = False
            
            st.session_state.last_score = {
                'client': client,
                'score': final_score,
                'risk': risk,
                'risk_color': risk_color,
                'approved': approved,
                'income_score': income_score,
                'expense_score': expense_ratio,
                'debt_score': debt_ratio,
                'history_score': history_score,
                'docs_score': docs_verified
            }
            st.rerun()
    
    with col2:
        st.markdown("#### 📊 Resultado")
        
        if 'last_score' in st.session_state:
            score_data = st.session_state.last_score
            
            # Score gauge
            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=score_data['score'],
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': f"Score de {score_data['client']}", 'font': {'size': 16}},
                gauge={
                    'axis': {'range': [0, 1000], 'tickwidth': 1},
                    'bar': {'color': score_data['risk_color']},
                    'bgcolor': 'white',
                    'steps': [
                        {'range': [0, 400], 'color': '#FEE2E2'},
                        {'range': [400, 600], 'color': '#FEF3C7'},
                        {'range': [600, 800], 'color': '#D1FAE5'},
                        {'range': [800, 1000], 'color': '#A7F3D0'}
                    ],
                }
            ))
            fig.update_layout(height=250, margin=dict(t=50, b=0, l=30, r=30))
            st.plotly_chart(fig, use_container_width=True)
            
            # Details
            st.markdown(f"**Risco:** {score_data['risk']}")
            
            if score_data['approved']:
                st.success("✅ **APROVADO** para crédito")
            else:
                st.error("❌ **NÃO APROVADO** para crédito")
            
            # Score breakdown
            st.markdown("---")
            st.markdown("**Breakdown:**")
            
            breakdown = pd.DataFrame({
                'Fator': ['Renda', 'Despesas', 'Dívidas', 'Histórico', 'Documentos'],
                'Score': [
                    score_data['income_score'],
                    score_data['expense_score'],
                    score_data['debt_score'],
                    score_data['history_score'],
                    score_data['docs_score']
                ]
            })
            
            fig = px.bar(breakdown, x='Score', y='Fator', orientation='h',
                        color='Score', color_continuous_scale='Greens')
            fig.update_layout(height=200, showlegend=False, margin=dict(t=10, b=10, l=0, r=0))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Preencha os dados e clique em 'Calcular Score' para ver o resultado.")

with tab2:
    st.markdown("---")
    st.subheader("📊 Histórico de Scores")
    
    # Mock history data
    history_df = pd.DataFrame({
        'ID': ['S001', 'S002', 'S003', 'S004', 'S005', 'S006'],
        'Cliente': ['João Silva', 'Maria Santos', 'João Silva', 'Pedro Oliveira', 'Ana Costa', 'Carlos Lima'],
        'Score': [780, 650, 720, 580, 810, 690],
        'Risco': ['🟢 Muito Baixo', '🟡 Baixo', '🟡 Baixo', '🟠 Médio', '🟢 Muito Baixo', '🟡 Baixo'],
        'Status': ['✅ Aprovado', '✅ Aprovado', '✅ Aprovado', '❌ Reprovado', '✅ Aprovado', '✅ Aprovado'],
        'Data': ['22/12/2024', '21/12/2024', '15/12/2024', '10/12/2024', '08/12/2024', '05/12/2024']
    })
    
    st.dataframe(
        history_df,
        hide_index=True,
        use_container_width=True,
        column_config={
            "Score": st.column_config.ProgressColumn(
                "Score",
                min_value=0,
                max_value=1000,
                format="%d"
            )
        }
    )

with tab3:
    st.markdown("---")
    st.subheader("📈 Analytics de Crédito")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Distribuição de Scores")
        np.random.seed(42)
        scores = np.random.normal(650, 150, 500)
        scores = np.clip(scores, 0, 1000)
        
        fig = px.histogram(scores, nbins=20, color_discrete_sequence=['#667eea'])
        fig.update_layout(
            showlegend=False,
            xaxis_title="Score",
            yaxis_title="Frequência",
            height=300
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### Taxa de Aprovação por Mês")
        months_data = pd.DataFrame({
            'Mês': ['Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez'],
            'Taxa': [72, 75, 78, 76, 80, 78]
        })
        
        fig = px.line(months_data, x='Mês', y='Taxa', markers=True,
                     color_discrete_sequence=['#10B981'])
        fig.update_layout(
            yaxis_title="Taxa de Aprovação (%)",
            height=300
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Summary metrics
    st.markdown("---")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Score Médio", "720", "+15")
    with col2:
        st.metric("Taxa de Aprovação", "78%", "+3%")
    with col3:
        st.metric("Análises (mês)", "156", "+23")
    with col4:
        st.metric("Tempo Médio", "2.3s", "-0.5s")
