"""
FinSight Analytics - Dashboard Page

Main analytics dashboard with real-time metrics and charts from Neon database.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

# Import theme and database
import sys
sys.path.insert(0, str(__file__).rsplit("/pages", 1)[0])
from theme import apply_theme, page_header, footer, COLORS
from database import (
    get_customer_count, get_transaction_count, get_average_score,
    get_score_distribution, get_transaction_summary, get_monthly_transactions,
    get_credit_scores
)

st.set_page_config(page_title="Dashboard | FinSight", page_icon="📊", layout="wide")
apply_theme()

page_header("Dashboard", "Visualização em tempo real das métricas do sistema", "📊")

# Date filter
col1, col2 = st.columns([3, 1])
with col2:
    period = st.selectbox(
        "Período",
        ["Últimos 7 dias", "Últimos 30 dias", "Últimos 90 dias", "Todo período"],
        index=1
    )

# ===== KPI Metrics =====
st.markdown("### 📈 Indicadores Principais")

col1, col2, col3, col4 = st.columns(4)

with col1:
    total_customers = get_customer_count()
    st.metric(
        label="👤 Total Clientes",
        value=f"{total_customers:,}",
        delta="+12%" if total_customers > 0 else None
    )

with col2:
    total_transactions = get_transaction_count()
    st.metric(
        label="💳 Transações",
        value=f"{total_transactions:,}",
        delta="+8%" if total_transactions > 0 else None
    )

with col3:
    avg_score = get_average_score()
    st.metric(
        label="📊 Score Médio",
        value=f"{avg_score:.0f}",
        delta="+15" if avg_score > 0 else None
    )

with col4:
    # Calculate approval rate based on scores
    scores_df = get_credit_scores()
    if not scores_df.empty:
        approved = len(scores_df[scores_df['score'] >= 600])
        approval_rate = (approved / len(scores_df)) * 100
    else:
        approval_rate = 0
    st.metric(
        label="✅ Taxa Aprovação",
        value=f"{approval_rate:.0f}%",
        delta="+3%" if approval_rate > 0 else None
    )

st.markdown("---")

# ===== Charts Row 1 =====
col1, col2 = st.columns(2)

with col1:
    st.markdown("#### 📊 Distribuição por Nível de Risco")
    risk_df = get_score_distribution()
    
    if not risk_df.empty:
        # Map risk levels to Portuguese
        risk_map = {
            'very_low': 'Muito Baixo',
            'low': 'Baixo', 
            'medium': 'Médio',
            'high': 'Alto',
            'very_high': 'Muito Alto'
        }
        risk_df['risk_label'] = risk_df['risk_level'].map(risk_map).fillna(risk_df['risk_level'])
        
        fig = px.pie(
            risk_df,
            values='count',
            names='risk_label',
            color='risk_label',
            color_discrete_map={
                'Muito Baixo': '#10B981',
                'Baixo': '#34D399',
                'Médio': '#FBBF24',
                'Alto': '#F97316',
                'Muito Alto': '#EF4444'
            },
            hole=0.4
        )
        fig.update_layout(
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=-0.2),
            margin=dict(t=20, b=20, l=20, r=20)
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Sem dados de risco disponíveis")

with col2:
    st.markdown("#### 💰 Transações por Categoria")
    category_df = get_transaction_summary()
    
    if not category_df.empty:
        fig = px.bar(
            category_df,
            x='category',
            y='total',
            color='category',
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        fig.update_layout(
            showlegend=False,
            xaxis_title="Categoria",
            yaxis_title="Total (R$)",
            margin=dict(t=20, b=20, l=20, r=20),
            yaxis_tickformat=",.0f"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Sem dados de transações disponíveis")

st.markdown("---")

# ===== Charts Row 2 =====
col1, col2 = st.columns(2)

with col1:
    st.markdown("#### 📈 Evolução Mensal de Transações")
    monthly_df = get_monthly_transactions()
    
    if not monthly_df.empty:
        monthly_df['month'] = pd.to_datetime(monthly_df['month'])
        
        fig = px.line(
            monthly_df,
            x='month',
            y='total',
            color='type',
            markers=True,
            color_discrete_map={'credit': '#10B981', 'debit': '#EF4444'}
        )
        fig.update_layout(
            xaxis_title="Mês",
            yaxis_title="Total (R$)",
            legend_title="Tipo",
            margin=dict(t=20, b=20, l=20, r=20)
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Sem dados mensais disponíveis")

with col2:
    st.markdown("#### 🎯 Distribuição de Scores")
    scores_df = get_credit_scores()
    
    if not scores_df.empty:
        fig = px.histogram(
            scores_df,
            x='score',
            nbins=20,
            color_discrete_sequence=[COLORS['primary']]
        )
        fig.update_layout(
            xaxis_title="Score",
            yaxis_title="Quantidade",
            margin=dict(t=20, b=20, l=20, r=20)
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Sem dados de scores disponíveis")

st.markdown("---")

# ===== Recent Activity =====
st.markdown("### 🔄 Últimos Scores Calculados")

scores_df = get_credit_scores(limit=10)
if not scores_df.empty:
    display_df = scores_df[['customer_name', 'score', 'risk_level', 'calculated_at']].copy()
    display_df.columns = ['Cliente', 'Score', 'Risco', 'Data']
    display_df['Data'] = pd.to_datetime(display_df['Data']).dt.strftime('%d/%m/%Y %H:%M')
    
    # Add color to risk level
    risk_colors = {
        'very_low': '🟢', 'low': '🟢', 'medium': '🟡', 'high': '🟠', 'very_high': '🔴'
    }
    display_df['Risco'] = display_df['Risco'].apply(lambda x: f"{risk_colors.get(x, '⚪')} {x}")
    
    st.dataframe(display_df, hide_index=True, use_container_width=True)
else:
    st.info("Nenhum score calculado ainda")

footer()
