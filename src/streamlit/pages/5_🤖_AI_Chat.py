"""
FinSight Analytics - AI Chat Page

Conversational AI interface for document Q&A.
"""
import streamlit as st
from datetime import datetime
import os

# Import and apply theme
import sys
sys.path.insert(0, str(__file__).rsplit("/pages", 1)[0])
from theme import apply_theme, page_header, footer, COLORS

st.set_page_config(page_title="AI Chat | FinSight", page_icon="🤖", layout="wide")
apply_theme()

page_header("AI Chat", "Converse com seus documentos usando inteligência artificial", "🤖")

# Initialize chat history
if 'messages' not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": """Olá! 👋 Sou o assistente de IA do FinSight Analytics.

Posso ajudá-lo a:
- 📄 **Analisar documentos** - Extrair informações de extratos, comprovantes, etc.
- 💳 **Entender scores** - Explicar fatores que afetam o score de crédito
- 🔍 **Buscar informações** - Encontrar dados específicos nos documentos do cliente
- 📊 **Gerar relatórios** - Resumir situação financeira

Como posso ajudar você hoje?"""
        }
    ]

# Sidebar with context
with st.sidebar:
    st.markdown("### 📋 Contexto")
    
    selected_client = st.selectbox(
        "Cliente Ativo",
        ["Nenhum", "João Silva", "Maria Santos", "Pedro Oliveira", "Ana Costa"],
        key="chat_client"
    )
    
    if selected_client != "Nenhum":
        st.success(f"Contexto: **{selected_client}**")
        
        st.markdown("**Documentos disponíveis:**")
        if selected_client == "João Silva":
            st.markdown("- 📄 extrato_jan.pdf")
            st.markdown("- 📄 extrato_fev.pdf")
        elif selected_client == "Maria Santos":
            st.markdown("- 📄 holerite.pdf")
        else:
            st.markdown("- 📄 Sem documentos")
    
    st.markdown("---")
    
    st.markdown("### ⚙️ Configurações")
    
    model = st.selectbox(
        "Modelo",
        ["GPT-4o", "GPT-4", "GPT-3.5-turbo"],
        key="chat_model"
    )
    
    temperature = st.slider(
        "Temperatura",
        0.0, 1.0, 0.7,
        help="Maior = mais criativo, Menor = mais preciso",
        key="chat_temp"
    )
    
    include_docs = st.checkbox("Incluir documentos no contexto", value=True, key="include_docs")
    
    st.markdown("---")
    
    if st.button("🗑️ Limpar Conversa", use_container_width=True, key="clear_chat"):
        st.session_state.messages = [st.session_state.messages[0]]
        st.rerun()

# Main chat area
chat_container = st.container()

# Display chat history
with chat_container:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Digite sua mensagem...", key="chat_input"):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Generate response
    with st.chat_message("assistant"):
        with st.spinner("Pensando..."):
            import time
            time.sleep(1)
            
            # Mock responses based on keywords
            prompt_lower = prompt.lower()
            
            if "saldo" in prompt_lower or "extrato" in prompt_lower:
                response = """📊 **Análise de Saldo**

Com base nos documentos do cliente **João Silva**, encontrei as seguintes informações:

| Período | Saldo Inicial | Saldo Final | Variação |
|---------|---------------|-------------|----------|
| Janeiro/2024 | R$ 12.500,00 | R$ 15.432,50 | +23,5% |
| Fevereiro/2024 | R$ 15.432,50 | R$ 18.756,00 | +21,5% |

**Observações:**
- ✅ Tendência positiva de crescimento
- ✅ Fluxo de caixa saudável
- 📈 Média de entrada: R$ 8.500,00/mês

Deseja mais detalhes sobre algum período específico?"""

            elif "score" in prompt_lower or "crédito" in prompt_lower:
                response = """💳 **Análise de Score de Crédito**

O score de crédito é calculado com base em **5 fatores principais**:

1. **Renda (25%)** - Capacidade de pagamento
2. **Histórico de Pagamentos (25%)** - Pontualidade
3. **Taxa de Endividamento (20%)** - Dívidas vs. Renda
4. **Relação Despesas/Receitas (20%)** - Gestão financeira
5. **Documentação (10%)** - Verificação de dados

**Faixas de Score:**
- 🟢 **800-1000**: Excelente - Aprovação garantida
- 🟢 **600-799**: Bom - Alta probabilidade de aprovação
- 🟡 **400-599**: Regular - Análise adicional necessária
- 🔴 **0-399**: Baixo - Crédito não recomendado

Posso calcular o score de algum cliente específico?"""

            elif "documento" in prompt_lower or "upload" in prompt_lower:
                response = """📄 **Sobre Documentos**

Os tipos de documentos aceitos para análise são:

| Tipo | Formatos | Peso no Score |
|------|----------|---------------|
| Extrato Bancário | PDF, PNG | Alto |
| Comprovante de Renda | PDF, DOCX | Alto |
| Declaração de IR | PDF | Médio |
| Contrato | PDF, DOCX | Baixo |

**Para fazer upload:**
1. Vá para a página **📄 Documentos**
2. Clique em **Upload**
3. Selecione o cliente e o tipo
4. Faça o upload do arquivo

O processamento com IA é automático e leva cerca de 30 segundos.

Posso ajudar com algo mais específico sobre documentos?"""

            elif "ajuda" in prompt_lower or "help" in prompt_lower:
                response = """🆘 **Como posso ajudar?**

Aqui estão algumas coisas que posso fazer:

**📄 Análise de Documentos**
- "Analise o extrato do João"
- "Qual o saldo em janeiro?"
- "Resuma os gastos do cliente"

**💳 Crédito e Score**
- "Explique o score de crédito"
- "Por que o cliente foi reprovado?"
- "Quais fatores afetam o score?"

**🔍 Busca de Informações**
- "Encontre o comprovante de renda"
- "Qual a renda mensal do Pedro?"
- "Liste os documentos da Maria"

**📊 Relatórios**
- "Gere um resumo financeiro"
- "Compare os últimos 3 meses"
- "Qual a tendência de gastos?"

Basta digitar sua pergunta em linguagem natural!"""

            else:
                response = f"""Entendi sua pergunta sobre: **{prompt[:50]}{'...' if len(prompt) > 50 else ''}**

Para fornecer uma resposta mais precisa, preciso de um pouco mais de contexto:

1. Você está perguntando sobre um **cliente específico**? Se sim, selecione-o na barra lateral.

2. Se está buscando informações em **documentos**, certifique-se de que estão carregados no sistema.

3. Para **análise de crédito**, posso explicar métricas ou calcular scores.

Como posso direcionar melhor minha resposta?"""
        
        st.markdown(response)
        st.session_state.messages.append({"role": "assistant", "content": response})

# Footer with tips
st.markdown("---")
st.markdown("""
<div style="background: #f0f7ff; padding: 1rem; border-radius: 8px; font-size: 0.85rem;">
    💡 <strong>Dicas:</strong> 
    • Selecione um cliente na barra lateral para contexto
    • Use linguagem natural para fazer perguntas
    • Pergunte "ajuda" para ver exemplos de comandos
</div>
""", unsafe_allow_html=True)
