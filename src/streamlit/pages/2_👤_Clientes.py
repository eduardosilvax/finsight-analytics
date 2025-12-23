"""
FinSight Analytics - Clients Page

Customer management with real data from Neon database.
"""
import streamlit as st
import pandas as pd
from datetime import datetime
import uuid

# Import theme and database
import sys
sys.path.insert(0, str(__file__).rsplit("/pages", 1)[0])
from theme import apply_theme, page_header, footer, COLORS
from database import get_customers, get_customer_count, query_df, execute

st.set_page_config(page_title="Clientes | FinSight", page_icon="👤", layout="wide")
apply_theme()

page_header("Gestão de Clientes", "Cadastro e gerenciamento de clientes", "👤")

# ===== Filters and Search =====
col1, col2, col3 = st.columns([2, 1, 1])

with col1:
    search = st.text_input("🔍 Buscar cliente", placeholder="Nome ou email...")

with col2:
    status_filter = st.selectbox("Status", ["Todos", "Ativos", "Inativos"])

with col3:
    sort_by = st.selectbox("Ordenar por", ["Mais recentes", "Nome A-Z", "Nome Z-A"])

# ===== Stats Cards =====
st.markdown("---")
col1, col2, col3, col4 = st.columns(4)

# Get real data
customers_df = get_customers(limit=500)
total_customers = len(customers_df) if not customers_df.empty else 0
active_customers = len(customers_df[customers_df['is_active'] == True]) if not customers_df.empty else 0

with col1:
    st.metric("👥 Total Clientes", f"{total_customers}")

with col2:
    st.metric("✅ Ativos", f"{active_customers}")

with col3:
    st.metric("⏸️ Inativos", f"{total_customers - active_customers}")

with col4:
    # Get average score for customers
    avg_score_df = query_df("""
        SELECT AVG(cs.score) as avg_score
        FROM customers c
        LEFT JOIN credit_scores cs ON c.id = cs.customer_id
    """)
    avg_score = avg_score_df['avg_score'].iloc[0] if not avg_score_df.empty and avg_score_df['avg_score'].iloc[0] else 0
    st.metric("📊 Score Médio", f"{avg_score:.0f}")

st.markdown("---")

# ===== Tabs =====
tab1, tab2 = st.tabs(["📋 Lista de Clientes", "➕ Novo Cliente"])

with tab1:
    if not customers_df.empty:
        # Apply filters
        filtered_df = customers_df.copy()
        
        if search:
            filtered_df = filtered_df[
                filtered_df['name'].str.contains(search, case=False, na=False) |
                filtered_df['email'].str.contains(search, case=False, na=False)
            ]
        
        if status_filter == "Ativos":
            filtered_df = filtered_df[filtered_df['is_active'] == True]
        elif status_filter == "Inativos":
            filtered_df = filtered_df[filtered_df['is_active'] == False]
        
        # Sort
        if sort_by == "Nome A-Z":
            filtered_df = filtered_df.sort_values('name')
        elif sort_by == "Nome Z-A":
            filtered_df = filtered_df.sort_values('name', ascending=False)
        else:
            filtered_df = filtered_df.sort_values('created_at', ascending=False)
        
        # Display table
        display_df = filtered_df[['name', 'email', 'document_number', 'phone', 'is_active', 'created_at']].copy()
        display_df.columns = ['Nome', 'Email', 'Documento', 'Telefone', 'Ativo', 'Cadastro']
        display_df['Ativo'] = display_df['Ativo'].apply(lambda x: '✅' if x else '❌')
        display_df['Cadastro'] = pd.to_datetime(display_df['Cadastro']).dt.strftime('%d/%m/%Y')
        
        st.dataframe(
            display_df,
            hide_index=True,
            use_container_width=True,
            height=400
        )
        
        st.caption(f"Mostrando {len(filtered_df)} de {total_customers} clientes")
        
        # Export button
        col1, col2, col3 = st.columns([1, 1, 2])
        with col1:
            csv = filtered_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Exportar CSV",
                data=csv,
                file_name="clientes_finsight.csv",
                mime="text/csv"
            )
    else:
        st.info("Nenhum cliente cadastrado ainda.")

with tab2:
    st.markdown("### Cadastrar Novo Cliente")
    
    with st.form("new_customer_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Nome completo *")
            email = st.text_input("Email *")
            phone = st.text_input("Telefone")
        
        with col2:
            document = st.text_input("CPF/CNPJ *")
            birth_date = st.date_input("Data de nascimento", value=None)
        
        submitted = st.form_submit_button("💾 Cadastrar Cliente", use_container_width=True)
        
        if submitted:
            if name and email and document:
                # Insert into database
                new_id = str(uuid.uuid4())
                success = execute("""
                    INSERT INTO customers (id, name, email, document_number, phone, birth_date, is_active, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, true, NOW())
                """, (new_id, name, email, document, phone, birth_date))
                
                if success:
                    st.success(f"✅ Cliente {name} cadastrado com sucesso!")
                    st.rerun()
                else:
                    st.error("Erro ao cadastrar cliente")
            else:
                st.warning("Preencha todos os campos obrigatórios (*)")

footer()
