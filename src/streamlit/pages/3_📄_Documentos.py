"""
FinSight Analytics - Documents Page

Document upload and management interface.
"""
import streamlit as st
import pandas as pd
from datetime import datetime
import uuid

# Import and apply theme
import sys
sys.path.insert(0, str(__file__).rsplit("/pages", 1)[0])
from theme import apply_theme, page_header, footer, COLORS

st.set_page_config(page_title="Documentos | FinSight", page_icon="📄", layout="wide")
apply_theme()

page_header("Gestão de Documentos", "Upload e processamento de documentos financeiros", "📄")

# Initialize session state
if 'documents' not in st.session_state:
    st.session_state.documents = pd.DataFrame({
        'ID': ['D001', 'D002', 'D003', 'D004', 'D005'],
        'Cliente': ['João Silva', 'Maria Santos', 'Pedro Oliveira', 'Ana Costa', 'João Silva'],
        'Tipo': ['Extrato Bancário', 'Comprovante de Renda', 'Declaração IR', 'Contrato', 'Extrato Bancário'],
        'Arquivo': ['extrato_jan.pdf', 'holerite.pdf', 'irpf_2023.pdf', 'contrato.pdf', 'extrato_fev.pdf'],
        'Status': ['✅ Processado', '✅ Processado', '⏳ Processando', '❌ Erro', '✅ Processado'],
        'Score': ['780', '650', '-', '-', '720'],
        'Upload': ['22/12/2024', '21/12/2024', '20/12/2024', '19/12/2024', '18/12/2024']
    })

# Tabs
tab1, tab2, tab3 = st.tabs(["📋 Documentos", "📤 Upload", "🔍 Pesquisa Semântica"])

with tab1:
    st.markdown("---")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        type_filter = st.selectbox(
            "Tipo de Documento",
            ["Todos", "Extrato Bancário", "Comprovante de Renda", "Declaração IR", "Contrato", "Outro"],
            key="doc_type_filter"
        )
    with col2:
        status_filter = st.selectbox(
            "Status",
            ["Todos", "✅ Processado", "⏳ Processando", "❌ Erro"],
            key="doc_status_filter"
        )
    with col3:
        client_search = st.text_input("Buscar cliente", "", key="doc_client_search")
    
    # Filter data
    filtered = st.session_state.documents.copy()
    if type_filter != "Todos":
        filtered = filtered[filtered['Tipo'] == type_filter]
    if status_filter != "Todos":
        filtered = filtered[filtered['Status'] == status_filter]
    if client_search:
        filtered = filtered[filtered['Cliente'].str.contains(client_search, case=False)]
    
    # Stats
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Documentos", len(st.session_state.documents))
    with col2:
        processados = len(st.session_state.documents[st.session_state.documents['Status'] == '✅ Processado'])
        st.metric("Processados", processados)
    with col3:
        pendentes = len(st.session_state.documents[st.session_state.documents['Status'] == '⏳ Processando'])
        st.metric("Pendentes", pendentes)
    with col4:
        erros = len(st.session_state.documents[st.session_state.documents['Status'] == '❌ Erro'])
        st.metric("Erros", erros)
    
    st.markdown("---")
    
    # Table
    st.dataframe(filtered, hide_index=True, use_container_width=True)
    
    # Actions
    col1, col2 = st.columns([1, 5])
    with col1:
        st.download_button(
            "📥 Exportar",
            filtered.to_csv(index=False).encode('utf-8'),
            "documentos.csv",
            "text/csv"
        )

with tab2:
    st.markdown("---")
    st.subheader("📤 Upload de Novo Documento")
    
    with st.form("upload_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            client_name = st.selectbox(
                "Cliente *",
                ["João Silva", "Maria Santos", "Pedro Oliveira", "Ana Costa", "Carlos Lima"],
                key="upload_client"
            )
            doc_type = st.selectbox(
                "Tipo de Documento *",
                ["Extrato Bancário", "Comprovante de Renda", "Declaração IR", "Contrato", "Nota Fiscal", "Outro"],
                key="upload_type"
            )
        
        with col2:
            period = st.text_input("Período de Referência", placeholder="Ex: Janeiro 2024", key="upload_period")
            notes = st.text_area("Observações", height=80, key="upload_notes")
        
        st.markdown("---")
        
        uploaded_file = st.file_uploader(
            "Selecione o arquivo",
            type=['pdf', 'png', 'jpg', 'jpeg', 'docx'],
            help="Formatos aceitos: PDF, PNG, JPG, DOCX (máx. 10MB)",
            key="file_uploader"
        )
        
        if uploaded_file:
            st.success(f"📎 Arquivo selecionado: **{uploaded_file.name}** ({uploaded_file.size / 1024:.1f} KB)")
        
        col1, col2 = st.columns([1, 3])
        with col1:
            process_ai = st.checkbox("Processar com IA", value=True, key="process_ai")
        
        submitted = st.form_submit_button("📤 Fazer Upload", use_container_width=True)
        
        if submitted:
            if uploaded_file and client_name:
                # Add to documents
                new_doc = pd.DataFrame({
                    'ID': [f'D{str(uuid.uuid4())[:4].upper()}'],
                    'Cliente': [client_name],
                    'Tipo': [doc_type],
                    'Arquivo': [uploaded_file.name],
                    'Status': ['⏳ Processando' if process_ai else '✅ Processado'],
                    'Score': ['-'],
                    'Upload': [datetime.now().strftime('%d/%m/%Y')]
                })
                st.session_state.documents = pd.concat([st.session_state.documents, new_doc], ignore_index=True)
                
                st.success(f"✅ Documento **{uploaded_file.name}** enviado com sucesso!")
                
                if process_ai:
                    with st.spinner("🤖 Processando documento com IA..."):
                        import time
                        time.sleep(2)
                    st.info("📊 Documento enviado para processamento. Acompanhe o status na lista.")
            else:
                st.error("Por favor, selecione um cliente e um arquivo.")

with tab3:
    st.markdown("---")
    st.subheader("🔍 Pesquisa Semântica")
    st.markdown("Use linguagem natural para buscar informações nos documentos.")
    
    query = st.text_input(
        "Digite sua pergunta",
        placeholder="Ex: Qual foi o saldo bancário do João em janeiro?",
        key="semantic_query"
    )
    
    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("🔍 Buscar", use_container_width=True, key="btn_semantic_search"):
            if query:
                with st.spinner("Buscando nos documentos..."):
                    import time
                    time.sleep(1.5)
                
                st.markdown("---")
                st.markdown("### 📋 Resultados")
                
                # Mock results
                st.markdown("""
                <div style="background: #f0f7ff; padding: 1rem; border-radius: 8px; border-left: 4px solid #667eea; margin-bottom: 1rem;">
                    <strong>📄 extrato_jan.pdf</strong> (João Silva)<br>
                    <span style="color: #666;">Score de relevância: 0.92</span><br><br>
                    "...o saldo em conta corrente no final de <mark>janeiro</mark> foi de R$ 15.432,50, 
                    representando um aumento de 12% em relação ao mês anterior..."
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown("""
                <div style="background: #f0f7ff; padding: 1rem; border-radius: 8px; border-left: 4px solid #667eea; margin-bottom: 1rem;">
                    <strong>📄 extrato_fev.pdf</strong> (João Silva)<br>
                    <span style="color: #666;">Score de relevância: 0.78</span><br><br>
                    "...comparativo com <mark>janeiro</mark>: entrada de R$ 8.500,00 (salário) 
                    e saídas totais de R$ 6.250,00..."
                </div>
                """, unsafe_allow_html=True)
            else:
                st.warning("Digite uma pergunta para buscar.")
