import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import json
import base64
import os
from datetime import datetime
from github import Github

# -------------------------------------------------------------
# FUNÇÃO AUXILIAR PARA LEITURA DE FICHEIROS EM BASE64
# -------------------------------------------------------------
def get_base64_file(caminho):
    if os.path.exists(caminho):
        try:
            with open(caminho, "rb") as f:
                return base64.b64encode(f.read()).decode("utf-8")
        except Exception:
            return ""
    return ""

icone_favicon = "JE.png" if os.path.exists("JE.png") else "🔷"

# -------------------------------------------------------------
# CONFIGURAÇÃO DA PÁGINA
# -------------------------------------------------------------
st.set_page_config(
    page_title="BIM INSIGHT | Portal de Gestão Estratégica",
    page_icon=icone_favicon,
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------------------------------------------------
# INTEGRAÇÃO COM A BASE DE DADOS NO GITHUB
# -------------------------------------------------------------
GITHUB_TOKEN = st.secrets.get("GITHUB_TOKEN", "")
REPO_NAME = st.secrets.get("REPO_NAME", "")
DATA_FILE_PATH = "dados.json"

@st.cache_data(ttl=5)
def carregar_dados():
    try:
        g = Github(GITHUB_TOKEN)
        repo = g.get_repo(REPO_NAME)
        conteudo = repo.get_contents(DATA_FILE_PATH)
        dados = json.loads(conteudo.decoded_content.decode("utf-8"))
        return dados, conteudo.sha
    except Exception:
        try:
            with open("dados.json", "r", encoding="utf-8") as f:
                return json.load(f), None
        except Exception:
            return {"empresas": {}}, None

def salvar_dados(novos_dados, sha=None):
    conteudo_str = json.dumps(novos_dados, indent=2, ensure_ascii=False)
    try:
        g = Github(GITHUB_TOKEN)
        repo = g.get_repo(REPO_NAME)
        if sha:
            repo.update_file(DATA_FILE_PATH, "Atualização via Portal BIM INSIGHT", conteudo_str, sha)
        else:
            conteudo_atual = repo.get_contents(DATA_FILE_PATH)
            repo.update_file(DATA_FILE_PATH, "Atualização via Portal BIM INSIGHT", conteudo_str, conteudo_atual.sha)
        st.cache_data.clear()
        return True
    except Exception:
        with open("dados.json", "w", encoding="utf-8") as f:
            f.write(conteudo_str)
        st.cache_data.clear()
        return True

DADOS, SHA_ATUAL = carregar_dados()
ADMIN_SENHA = st.secrets.get("ADMIN_SENHA", "admin123")

# -------------------------------------------------------------
# GESTÃO DE SESSÃO DO UTILIZADOR
# -------------------------------------------------------------
if "usuario_logado" not in st.session_state:
    st.session_state["usuario_logado"] = None
if "tipo_usuario" not in st.session_state:
    st.session_state["tipo_usuario"] = None

def login(usuario, senha):
    if usuario.lower() == "admin" and senha == ADMIN_SENHA:
        st.session_state["usuario_logado"] = "ADMIN"
        st.session_state["tipo_usuario"] = "admin"
        return True
    empresas = DADOS.get("empresas", {})
    if usuario in empresas and empresas[usuario]["senha"] == senha:
        st.session_state["usuario_logado"] = usuario
        st.session_state["tipo_usuario"] = "cliente"
        return True
    return False

def logout():
    st.session_state["usuario_logado"] = None
    st.session_state["tipo_usuario"] = None
    st.rerun()

# -------------------------------------------------------------
# TELA DE LOGIN COM BACKGROUND EM VÍDEO
# -------------------------------------------------------------
if not st.session_state["usuario_logado"]:
    b64_video = ""
    try:
        with open("124333-730771399_medium.mp4", "rb") as vf:
            b64_video = base64.b64encode(vf.read()).decode()
    except Exception:
        pass

    b64_logo = ""
    try:
        with open("logo.png", "rb") as lf:
            b64_logo = base64.b64encode(lf.read()).decode()
    except Exception:
        pass

    st.markdown(
        f"""
        <style>
            header[data-testid="stHeader"] {{
                background: transparent !important;
                z-index: 100;
            }}
            .stApp {{
                background: transparent !important;
            }}
            .bg-video-container {{
                position: fixed;
                top: 0;
                left: 0;
                width: 100vw;
                height: 100vh;
                overflow: hidden;
                z-index: -2;
            }}
            .bg-video {{
                width: 100%;
                height: 100%;
                object-fit: cover;
            }}
            .bg-overlay {{
                position: fixed;
                top: 0;
                left: 0;
                width: 100vw;
                height: 100vh;
                background: rgba(11, 17, 32, 0.82);
                backdrop-filter: blur(4px);
                z-index: -1;
            }}
            div[data-testid="stForm"] {{
                background: rgba(15, 23, 42, 0.90) !important;
                border: 1px solid #334155 !important;
                box-shadow: 0 20px 45px rgba(0, 0, 0, 0.6) !important;
                border-radius: 14px !important;
                padding: 24px !important;
            }}
            div[data-testid="stForm"] label,
            div[data-testid="stForm"] label p {{
                color: #CBD5E1 !important;
                font-weight: 600 !important;
                font-size: 0.88rem !important;
            }}

            div[data-testid="stForm"] input,
            div[data-testid="stForm"] input[type="text"],
            div[data-testid="stForm"] input[type="password"] {{
                color: #000000 !important;
                -webkit-text-fill-color: #000000 !important;
                font-weight: 600 !important;
                font-size: 0.95rem !important;
                caret-color: #000000 !important;
            }}

            div[data-testid="stForm"] svg {{
                fill: #475569 !important;
                color: #475569 !important;
            }}

            div[data-testid="stForm"] [data-testid="stVerticalBlock"] > div:has(button),
            div[data-testid="stForm"] > div:last-child {{
                border-top: 1px solid #334155 !important;
                margin-top: 14px !important;
                padding-top: 14px !important;
            }}
        </style>
        
        <div class="bg-video-container">
            <video class="bg-video" autoplay loop muted playsinline>
                <source src="data:video/mp4;base64,{b64_video}" type="video/mp4">
            </video>
        </div>
        <div class="bg-overlay"></div>
        """,
        unsafe_allow_html=True
    )

    col_logo, _ = st.columns([1, 4])
    with col_logo:
        if b64_logo:
            st.markdown(
                f"""
                <div style="margin-top: 10px; margin-left: 10px; width: 140px;">
                    <img src="data:image/png;base64,{b64_logo}" style="width: 100%; height: auto; display: block; filter: invert(1) brightness(1.2);">
                </div>
                """,
                unsafe_allow_html=True
            )

    st.markdown("""
        <div style="text-align: center; margin-top: 35px; margin-bottom: 25px;">
            <h1 style="font-size: 2.3rem; font-weight: 800; letter-spacing: 0.05em; margin-bottom: 4px; color: #ffffff; text-shadow: 0 2px 10px rgba(0,0,0,0.6);">PORTAL BIM INSIGHT</h1>
            <p style="color: #cbd5e1; font-size: 1.1rem; margin-top: 0px; text-shadow: 0 2px 6px rgba(0,0,0,0.6);">Acompanhamento Estratégico</p>
        </div>
    """, unsafe_allow_html=True)

    c1, c2, c3 = st.columns([1, 1.15, 1])
    with c2:
        with st.form("form_login"):
            usuario = st.text_input("Código de Acesso / Usuário")
            senha = st.text_input("Senha", type="password")
            btn_entrar = st.form_submit_button("Entrar no Portal", use_container_width=True)
            
            if btn_entrar:
                if login(usuario, senha):
                    st.success("Acesso autorizado!")
                    st.rerun()
                else:
                    st.error("Credenciais inválidas. Verifique o código e a senha.")
    st.stop()

# -------------------------------------------------------------
# PALETA 60-30-10: BASE #F8F9FA | ESTRUTURA #0A192F | DESTAQUE #F26419
# -------------------------------------------------------------
st.markdown("""
<style>
    .stApp,
    section[data-testid="stMain"],
    div[data-testid="stAppViewBlockContainer"],
    div[data-testid="stMainBlockContainer"] {
        background-color: #F8F9FA !important;
        color: #0A192F !important;
    }
    
    section[data-testid="stMain"] h1,
    section[data-testid="stMain"] h2,
    section[data-testid="stMain"] h3,
    section[data-testid="stMain"] h4 {
        color: #0A192F !important;
        font-weight: 800 !important;
    }
    section[data-testid="stMain"] p,
    section[data-testid="stMain"] span,
    section[data-testid="stMain"] div,
    section[data-testid="stMain"] label {
        color: #1B263B !important;
    }

    section[data-testid="stSidebar"] {
        background-color: #0A192F !important;
        border-right: 1px solid #1B263B !important;
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span {
        color: #F8F9FA !important;
    }

    button[kind="primary"], div.stButton > button {
        background-color: #F26419 !important;
        color: #FFFFFF !important;
        border: 1px solid #F26419 !important;
        border-radius: 8px !important;
        font-weight: 700 !important;
        box-shadow: 0 2px 10px rgba(242, 100, 25, 0.25) !important;
        transition: all 0.2s ease-in-out !important;
    }
    button[kind="primary"]:hover, div.stButton > button:hover {
        background-color: #D9530F !important;
        border-color: #D9530F !important;
        transform: translateY(-1px);
        box-shadow: 0 4px 14px rgba(242, 100, 25, 0.35) !important;
    }

    div[data-testid="stRadio"] div[role="radiogroup"] {
        gap: 6px !important;
    }
    div[data-testid="stRadio"] div[role="radiogroup"] label > div:first-child,
    div[data-testid="stRadio"] div[role="radiogroup"] label input[type="radio"],
    div[data-testid="stRadio"] svg {
        display: none !important;
        opacity: 0 !important;
        width: 0 !important;
        height: 0 !important;
        visibility: hidden !important;
    }
    div[data-testid="stRadio"] div[role="radiogroup"] label {
        display: flex !important;
        align-items: center !important;
        background: rgba(255, 255, 255, 0.04) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 8px !important;
        padding: 9px 14px !important;
        margin: 0 !important;
        cursor: pointer !important;
        transition: all 0.2s ease-in-out !important;
        width: 100% !important;
        box-sizing: border-box !important;
    }
    div[data-testid="stRadio"] div[role="radiogroup"] label:hover {
        background: rgba(242, 100, 25, 0.12) !important;
        border-color: rgba(242, 100, 25, 0.4) !important;
        transform: translateX(3px);
    }
    div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) {
        background: rgba(242, 100, 25, 0.18) !important;
        border-left: 4px solid #F26419 !important;
        border-top: 1px solid rgba(242, 100, 25, 0.3) !important;
        border-right: 1px solid rgba(242, 100, 25, 0.3) !important;
        border-bottom: 1px solid rgba(242, 100, 25, 0.3) !important;
        box-shadow: 0 2px 10px rgba(242, 100, 25, 0.2) !important;
    }
    div[data-testid="stRadio"] div[role="radiogroup"] label p,
    div[data-testid="stRadio"] div[role="radiogroup"] label div[data-testid="stMarkdownContainer"] p {
        color: #94A3B8 !important;
        font-size: 0.88rem !important;
        font-weight: 600 !important;
        margin: 0 !important;
        letter-spacing: 0.02em !important;
    }
    div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) p,
    div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) div[data-testid="stMarkdownContainer"] p {
        color: #F8F9FA !important;
        font-weight: 800 !important;
    }

    .metric-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 18px 20px;
        box-shadow: 0 4px 16px rgba(10, 25, 47, 0.05);
        border-top: 3px solid #0A192F;
    }
    .metric-title {
        font-size: 0.8rem;
        font-weight: 700;
        color: #475569 !important;
        letter-spacing: 0.02em;
        margin-bottom: 6px;
    }
    .metric-value {
        font-size: 1.65rem;
        font-weight: 900;
        color: #0A192F !important;
        margin-bottom: 4px;
    }
    .metric-sub {
        font-size: 0.78rem;
        color: #64748B !important;
        font-weight: 600;
    }
    .swot-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 16px;
        box-shadow: 0 2px 10px rgba(10, 25, 47, 0.04);
        height: 100%;
    }
    .swot-title {
        font-weight: 800;
        font-size: 0.95rem;
        color: #0A192F !important;
        margin-bottom: 8px;
    }
    .doc-box {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 24px 20px;
        margin-top: 10px;
        margin-bottom: 12px;
        box-shadow: 0 2px 8px rgba(10, 25, 47, 0.03);
    }
</style>
""", unsafe_allow_html=True)

# -------------------------------------------------------------
# FUNÇÃO AUXILIAR PARA RENDERIZAR BADGE DE STATUS (ISO 19650)
# -------------------------------------------------------------
def get_status_badge(status):
    status = status if status else "Published"
    status_lower = status.lower()
    
    if status_lower == "wip":
        bg_color = "#EAB308"
        texto = "WIP (Trabalho em Curso)"
    elif status_lower == "shared":
        bg_color = "#0284C7"
        texto = "Shared (Partilhado)"
    elif status_lower == "archived":
        bg_color = "#64748B"
        texto = "Archived (Arquivado)"
    else:
        bg_color = "#16A34A"
        texto = "Published (Publicado)"

    return f'<span style="background: {bg_color}; color: #FFFFFF !important; padding: 3px 9px; border-radius: 4px; font-weight: 800; font-size: 0.76rem; letter-spacing: 0.03em;">{texto}</span>'

# -------------------------------------------------------------
# PAINEL DO ADMINISTRADOR (CONSULTORIA)
# -------------------------------------------------------------
if st.session_state["tipo_usuario"] == "admin":
    st.sidebar.markdown("**Administrador Conectado**")
    if st.sidebar.button("Terminar Sessão", use_container_width=True):
        logout()

    st.title("Painel de Gestão & Diagnóstico BIM (Admin)")
    tab_cad, tab_av, tab_swot, tab_doc, tab_doc_del, tab_del = st.tabs([
        "➕ Registar Empresa", 
        "📝 Inserir Nova Avaliação", 
        "🎯 Identidade & SWOT",
        "📁 Upload de Documentos", 
        "🗑️ Gerir / Excluir Documentos",
        "⚠️ Eliminar Empresa"
    ])
    
    # 1. Registar Empresa
    with tab_cad:
        st.subheader("Nova Empresa Cliente")
        with st.form("form_nova_empresa"):
            id_emp = st.text_input("ID único da Empresa (sem espaços, minúsculo)", placeholder="ex: fz_arquitetura")
            nome_emp = st.text_input("Nome da Empresa", placeholder="ex: FZ Arquitetura, Projeto e Gerenciamento")
            senha_emp = st.text_input("Senha de acesso do cliente", type="password")
            if st.form_submit_button("Salvar Empresa"):
                if id_emp and nome_emp and senha_emp:
                    DADOS.setdefault("empresas", {})[id_emp] = {
                        "nome": nome_emp,
                        "senha": senha_emp,
                        "avaliacoes": [],
                        "documentos": [],
                        "identidade_atual": {},
                        "identidade_sugestao": {},
                        "swot": {}
                    }
                    if salvar_dados(DADOS, SHA_ATUAL):
                        st.success(f"Empresa '{nome_emp}' registrada com sucesso!")
                        st.rerun()
                else:
                    st.warning("Preencha todos os campos obrigatórios.")

    # 2. Inserir Nova Avaliação
    with tab_av:
        st.subheader("Registrar Ciclo de Maturidade BIM")
        empresas_opts = list(DADOS.get("empresas", {}).keys())
        if not empresas_opts:
            st.info("Cadastre uma empresa primeiro.")
        else:
            emp_sel = st.selectbox("Selecione a Empresa", empresas_opts, format_func=lambda x: DADOS["empresas"][x]["nome"])
            with st.form("form_avaliacao"):
                c1, c2 = st.columns(2)
                ciclo_nome = c1.text_input("Identificação do Ciclo", value="Ciclo 1 - Start")
                data_av = c2.date_input("Data da Avaliação", value=datetime.today())
                
                st.markdown("### Pontuação por Domínio (0 a 40 pts - Matriz Succar)")
                st.caption("0: Ad-hoc | 10: Definido | 20: Gerenciado | 30: Integrado | 40: Otimizado")
                
                col_tec, col_proc, col_pol = st.columns(3)
                with col_tec:
                    st.markdown("**Tecnologia**")
                    p_soft = st.slider("Software", 0, 40, 20, step=10)
                    p_hard = st.slider("Hardware", 0, 40, 20, step=10)
                    p_rede = st.slider("Rede / Infra", 0, 40, 10, step=10)
                
                with col_proc:
                    st.markdown("**Processos**")
                    p_rec = st.slider("Recursos & Pessoal", 0, 40, 20, step=10)
                    p_flux = st.slider("Fluxo de Trabalho", 0, 40, 20, step=10)
                    p_prod = st.slider("Produtos & Serviços", 0, 40, 15, step=10)
                
                with col_pol:
                    st.markdown("**Políticas & Estágios**")
                    p_pol = st.slider("Políticas & Contratos", 0, 40, 10, step=10)
                    p_est1 = st.slider("Estágio 1 (Modelagem)", 0, 40, 20, step=10)
                    p_est2 = st.slider("Estágio 2 (Colaboração)", 0, 40, 10, step=10)
                    p_est3 = st.slider("Estágio 3 (Integração)", 0, 40, 0, step=10)
                
                btn_salvar_av = st.form_submit_button("Salvar Avaliação no Banco", use_container_width=True)
                if btn_salvar_av:
                    pontos = [p_soft, p_hard, p_rede, p_rec, p_flux, p_prod, p_pol, p_est1, p_est2, p_est3]
                    media = sum(pontos) / len(pontos)
                    
                    nivel = "Ad-Hoc / Inicial"
                    if media >= 35: nivel = "Otimizado"
                    elif media >= 25: nivel = "Integrado"
                    elif media >= 15: nivel = "Gerenciado"
                    elif media >= 5: nivel = "Definido"
                    
                    nova_av = {
                        "data": str(data_av),
                        "ciclo": ciclo_nome,
                        "software": p_soft,
                        "hardware": p_hard,
                        "rede": p_rede,
                        "recursos": p_rec,
                        "fluxo": p_flux,
                        "produtos": p_prod,
                        "politicas": p_pol,
                        "estagio_modelagem": p_est1,
                        "estagio_colaboracao": p_est2,
                        "estagio_integracao": p_est3,
                        "media_global": round(media, 1),
                        "nivel": nivel
                    }
                    DADOS["empresas"][emp_sel]["avaliacoes"].append(nova_av)
                    if salvar_dados(DADOS, SHA_ATUAL):
                        st.success("Avaliação gravada e sincronizada com sucesso!")
                        st.rerun()

    # 3. Gerir Identidade Estratégica & Análise SWOT
    with tab_swot:
        st.subheader("Configurar Identidade Estratégica & Análise SWOT")
        empresas_opts = list(DADOS.get("empresas", {}).keys())
        if not empresas_opts:
            st.info("Cadastre uma empresa primeiro.")
        else:
            emp_sel_swot = st.selectbox("Selecione a Empresa", empresas_opts, format_func=lambda x: DADOS["empresas"][x]["nome"], key="sel_emp_swot")
            dados_emp_atual = DADOS["empresas"][emp_sel_swot]
            
            id_atual = dados_emp_atual.get("identidade_atual", dados_emp_atual.get("identidade", {}))
            id_sugestao = dados_emp_atual.get("identidade_sugestao", {})
            swot_atual = dados_emp_atual.get("swot", {})
            
            padrao_atual_missao = id_atual.get("missao", "Oferecer Conceito e Eficiência na Execução e Gestão de Projetos, Planejamento e Acompanhamento de Empreendimentos. Ser referência em entregas nos prazos estabelecidos e de acordo com melhores técnicas aplicáveis.")
            padrao_atual_visao = id_atual.get("visao", "Buscar garantir que o projeto tenha soluções inteligentes, viabilidade na execução e supere as expectativas do cliente.")
            padrao_atual_valores = id_atual.get("valores", "Ter compromisso de buscar soluções que tenham padrão de qualidade, sem esquecermos do melhor custo benefício. A arquitetura e a sustentabilidade se unem. Creditamos os valores considerados pelo cliente.")

            padrao_sugestao_missao = id_sugestao.get("missao", "Desenvolver projetos integrados e gestão técnica com excelência orientada à metodologia BIM, transformando necessidades espaciais e operacionais em soluções arquitetónicas eficientes, sustentáveis e de alta previsibilidade construtiva.")
            padrao_sugestao_visao = id_sugestao.get("visao", "Consolidar-se como referência em maturidade digital e processos BIM integrados (ISO 19650), antecipando decisões executivas, otimizando custos e garantindo entregáveis de alto desempenho.")
            padrao_sugestao_valores = id_sugestao.get("valores", "• Rigor Técnico: Modelação precisa e consistência da informação.\n• Colaboração Aberta: Integração transparente entre disciplinas e stakeholders.\n• Inovação Contínua: Adoção prática das melhores diretrizes e normas digitais.\n• Sustentabilidade: Redução mensurável de retrabalhos via coordenação virtual.")

            with st.form("form_identidade_swot"):
                st.markdown("### 🏛️ Estado Atual da Empresa (Como está hoje)")
                txt_atual_missao = st.text_area("Missão Vigente", value=padrao_atual_missao, height=80)
                txt_atual_visao = st.text_area("Visão Vigente", value=padrao_atual_visao, height=80)
                txt_atual_valores = st.text_area("Valores Vigentes", value=padrao_atual_valores, height=90)

                st.markdown("---")
                st.markdown("### 💡 Estado Proposto")
                txt_sug_missao = st.text_area("Proposta de Missão", value=padrao_sugestao_missao, height=80)
                txt_sug_visao = st.text_area("Proposta de Visão", value=padrao_sugestao_visao, height=80)
                txt_sug_valores = st.text_area("Proposta de Valores", value=padrao_sugestao_valores, height=100)

                st.markdown("---")
                st.markdown("### 📊 Matriz SWOT")
                c_swot_a, c_swot_b = st.columns(2)
                with c_swot_a:
                    txt_forcas = st.text_area("🟢 Forças (Strengths)", value=swot_atual.get("forcas", "• Engajamento da liderança na consolidação dos fluxos digitais.\n• Reputação consolidada em arquitetura de alto padrão e detalhe executivo.\n• Disponibilidade técnica da equipa."), height=100)
                    txt_fraquezas = st.text_area("🟡 Fraquezas (Weaknesses)", value=swot_atual.get("fraquezas", "• Necessidade de padronização nas famílias e templates paramétricos.\n• Fluxos de deteção de interferências (Clash Detection) em fase inicial.\n• Documentação de processos (BEP) em consolidação."), height=100)
                with c_swot_b:
                    txt_oportunidades = st.text_area("🔵 Oportunidades (Opportunities)", value=swot_atual.get("oportunidades", "• Diferenciação comercial perante editais e clientes corporativos com exigência BIM.\n• Redução drástica de retrabalhos em obra através da pré-construção virtual.\n• Oferta de serviços de coordenação BIM avançada."), height=100)
                    txt_ameacas = st.text_area("🔴 Ameaças (Threats)", value=swot_atual.get("ameacas", "• Projetistas complementares com entregas limitadas a CAD 2D tradicional.\n• Prazos agressivos de mercado no início dos projetos.\n• Custos recorrentes de licenciamento e estações de alta performance."), height=100)

                if st.form_submit_button("Gravar Alterações de Identidade & SWOT", use_container_width=True):
                    DADOS["empresas"][emp_sel_swot]["identidade_atual"] = {
                        "missao": txt_atual_missao,
                        "visao": txt_atual_visao,
                        "valores": txt_atual_valores
                    }
                    DADOS["empresas"][emp_sel_swot]["identidade_sugestao"] = {
                        "missao": txt_sug_missao,
                        "visao": txt_sug_visao,
                        "valores": txt_sug_valores
                    }
                    DADOS["empresas"][emp_sel_swot]["swot"] = {
                        "forcas": txt_forcas,
                        "fraquezas": txt_fraquezas,
                        "oportunidades": txt_oportunidades,
                        "ameacas": txt_ameacas
                    }
                    if salvar_dados(DADOS, SHA_ATUAL):
                        st.success("Identidade Estratégica e Matriz SWOT guardadas com sucesso!")
                        st.rerun()

    # 4. Upload de Documentos
    with tab_doc:
        st.subheader("Subir Relatório ou Diretrizes para a Empresa")
        empresas_opts = list(DADOS.get("empresas", {}).keys())
        if empresas_opts:
            emp_doc = st.selectbox("Selecione a Empresa Destinatária", empresas_opts, format_func=lambda x: DADOS["empresas"][x]["nome"], key="sel_emp_doc")
            
            c_doc1, c_doc2 = st.columns(2)
            with c_doc1:
                categoria = st.selectbox("Tipo de Documento", [
                    "PIB", "BEP", "MIDP", "OIR", "AIR", "PIR", "EIR", "Geral"
                ])
            with c_doc2:
                status_doc = st.selectbox("Estado do Documento (CDE / ISO 19650)", [
                    "Published", "Shared", "WIP", "Archived"
                ], help="WIP: Em elaboração | Shared: Em revisão/coordenação | Published: Oficial homologado | Archived: Histórico arquivado")

            doc_nome = st.text_input("Título do Documento (Ex: Plano de Implementação BIM - Revisão A)")
            s_doc = st.text_input("Subtítulo / Descrição (Ex: Versão preliminar para homologação)")
            arquivo = st.file_uploader("Selecione o arquivo (PDF, DWG, XLSX, ZIP)", type=["pdf", "xlsx", "docx", "zip"])
            
            if st.button("Enviar Arquivo"):
                if arquivo and doc_nome:
                    bytes_data = arquivo.read()
                    base64_str = base64.b64encode(bytes_data).decode("utf-8")
                    novo_doc = {
                        "categoria": categoria,
                        "status": status_doc,
                        "titulo": doc_nome,
                        "subtitulo": s_doc,
                        "nome_arquivo": arquivo.name,
                        "data_envio": datetime.now().strftime("%d/%m/%Y %H:%M"),
                        "conteudo_b64": base64_str
                    }
                    DADOS["empresas"][emp_doc].setdefault("documentos", []).append(novo_doc)
                    if salvar_dados(DADOS, SHA_ATUAL):
                        st.success(f"Documento '{arquivo.name}' disponibilizado no estado [{status_doc}] com sucesso!")
                        st.rerun()
                else:
                    st.warning("Forneça o título e selecione um arquivo.")

    # 5. Gerir, Atualizar Estado e Excluir Documentos
    with tab_doc_del:
        st.subheader("Gerenciar Estado e Excluir Emissões")
        empresas_opts = list(DADOS.get("empresas", {}).keys())
        if empresas_opts:
            emp_sel_docs = st.selectbox("Selecione a Empresa", empresas_opts, format_func=lambda x: DADOS["empresas"][x]["nome"], key="sel_emp_gerir_docs")
            docs_empresa = DADOS["empresas"][emp_sel_docs].get("documentos", [])
            
            if not docs_empresa:
                st.info("Nenhum documento cadastrado para esta empresa.")
            else:
                st.markdown(f"**Total de Documentos Registados:** {len(docs_empresa)}")
                lista_status = ["Published", "Shared", "WIP", "Archived"]
                
                for idx, doc in enumerate(docs_empresa):
                    c_del1, c_del2, c_del3, c_del4 = st.columns([3.2, 1.8, 1.4, 0.8])
                    with c_del1:
                        st.markdown(f"📄 **{doc.get('titulo', 'Documento')}** (`{doc.get('nome_arquivo', '')}`)")
                        st.caption(f"Categoria: **{doc.get('categoria', 'Geral')}** | Data: {doc.get('data_envio', '-')}")
                    with c_del2:
                        st.caption(doc.get('subtitulo', ''))
                    with c_del3:
                        status_atual = doc.get("status", "Published")
                        idx_sel = lista_status.index(status_atual) if status_atual in lista_status else 0
                        novo_st = st.selectbox("Estado", lista_status, index=idx_sel, key=f"sel_st_doc_{idx}")
                        if novo_st != status_atual:
                            doc["status"] = novo_st
                            if salvar_dados(DADOS, SHA_ATUAL):
                                st.toast(f"Estado de '{doc.get('titulo')}' atualizado para {novo_st}!")
                                st.rerun()
                    with c_del4:
                        st.write("")
                        if st.button("🗑️", key=f"btn_del_doc_{idx}", help="Excluir documento definitivamente"):
                            DADOS["empresas"][emp_sel_docs]["documentos"].pop(idx)
                            if salvar_dados(DADOS, SHA_ATUAL):
                                st.success("Documento removido com sucesso!")
                                st.rerun()
                    st.markdown("<hr style='margin: 8px 0; border: none; border-top: 1px solid #E2E8F0;'>", unsafe_allow_html=True)

    # 6. Eliminar Empresa
    with tab_del:
        st.subheader("Eliminar Empresa")
        empresas_opts = list(DADOS.get("empresas", {}).keys())
        if empresas_opts:
            emp_rm = st.selectbox("Empresa a remover", empresas_opts, format_func=lambda x: DADOS["empresas"][x]["nome"], key="rm_emp")
            if st.button("Confirmar Eliminação Definitiva", type="primary"):
                del DADOS["empresas"][emp_rm]
                if salvar_dados(DADOS, SHA_ATUAL):
                    st.success("Empresa eliminada do sistema!")
                    st.rerun()
    st.stop()

# -------------------------------------------------------------
# ÁREA DO CLIENTE (PORTAL BIM INSIGHT)
# -------------------------------------------------------------
empresa_id = st.session_state["usuario_logado"]
empresa_dados = DADOS.get("empresas", {}).get(empresa_id, {})
nome_empresa = empresa_dados.get("nome", "Organização")
avaliacoes = empresa_dados.get("avaliacoes", [])
documentos = empresa_dados.get("documentos", [])

identidade_atual_emp = empresa_dados.get("identidade_atual", empresa_dados.get("identidade", {}))
identidade_sugestao_emp = empresa_dados.get("identidade_sugestao", {})
swot_emp = empresa_dados.get("swot", {})

b64_je_icon = get_base64_file("JE.png")

with st.sidebar:
    if b64_je_icon:
        icone_marca_html = f'<img src="data:image/png;base64,{b64_je_icon}" style="width: 38px; height: 38px; object-fit: contain; border-radius: 4px; filter: invert(1); display: block;">'
    else:
        icone_marca_html = '<div style="width: 36px; height: 36px; background: #1B263B; border-radius: 6px; display: flex; align-items: center; justify-content: center; font-weight: 900; font-size: 1rem; color: #F26419;">JE</div>'

    html_header_side = f"""
        <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 24px; padding-top: 8px;">
            {icone_marca_html}
            <div>
                <div style="font-weight: 900; font-size: 1.05rem; letter-spacing: 0.04em; color: #F8F9FA;">BIM INSIGHT</div>
                <div style="font-size: 0.72rem; color: #94A3B8;">Acompanhamento Estratégico</div>
            </div>
        </div>
    """
    st.markdown(html_header_side, unsafe_allow_html=True)
    
    lista_abas = [
        "Visão Geral",
        "PIB",
        "BEP",
        "MIDP",
        "OIR",
        "AIR",
        "PIR",
        "EIR",
        "Entregáveis"
    ]
    
    menu_selecionado = st.radio(
        "Navegação",
        lista_abas,
        label_visibility="collapsed"
    )
    
    st.markdown("<div style='margin-top: 60px;'></div>", unsafe_allow_html=True)
    primeiro_nome = nome_empresa.split()[0] if nome_empresa else "Cliente"
    st.caption(f"Conectado como: **{primeiro_nome}**")
    if st.button("Terminar Sessão", use_container_width=True):
        logout()

# CABEÇALHO EXECUTIVO NA ÁREA PRINCIPAL
html_topo_exec = f"""
    <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 24px;">
        <div>
            <h1 style="font-size: 1.95rem; font-weight: 900; color: #0A192F; margin: 0;">{nome_empresa}</h1>
            <p style="font-size: 0.95rem; color: #F26419; margin: 4px 0 0 0; font-weight: 700;">Visão Estratégica BIM</p>
        </div>
        <div style="text-align: right; color: #475569; font-size: 0.82rem; line-height: 1.4; font-weight: 600;">
            Mais eficiência.<br>Melhores decisões.<br>Resultados sustentáveis.
        </div>
    </div>
"""
st.markdown(html_topo_exec, unsafe_allow_html=True)

# -------------------------------------------------------------
# FUNÇÃO PARA RENDERIZAR MÓDULO DOCUMENTAL (LEITOR PDF.JS VIA CANVAS)
# -------------------------------------------------------------
def renderizar_modulo_documental(sigla, nome_completo, descricao):
    st.markdown(f"""
        <div style="margin-bottom: 20px;">
            <div style="display: flex; align-items: center; gap: 10px;">
                <span style="background: #F26419; color: #FFFFFF !important; font-weight: 800; font-size: 0.85rem; padding: 4px 10px; border-radius: 6px;">{sigla}</span>
                <h2 style="font-size: 1.4rem; font-weight: 800; color: #0A192F; margin: 0;">{nome_completo}</h2>
            </div>
            <p style="font-size: 0.9rem; color: #475569; margin: 6px 0 0 0; font-weight: 500;">{descricao}</p>
        </div>
    """, unsafe_allow_html=True)

    docs_categoria = [d for d in documentos if d.get("categoria") == sigla or sigla in d.get("titulo", "").upper()]

    if not docs_categoria:
        st.markdown(f"""
            <div class="doc-box" style="text-align: center;">
                <div style="font-size: 2rem; margin-bottom: 8px;">📑</div>
                <div style="font-weight: 800; font-size: 1.1rem; color: #0A192F;">Documento em Fase de Estruturação / Homologação</div>
                <div style="font-size: 0.88rem; color: #64748B; margin-top: 6px;">
                    O documento de <b>{sigla}</b> está a ser desenvolvido com a equipa técnica. Assim que for concluído e homologado, o leitor interativo ficará disponível nesta secção.
                </div>
            </div>
        """, unsafe_allow_html=True)
    else:
        if len(docs_categoria) > 1:
            titulos_docs = [d.get("titulo", sigla) for d in docs_categoria]
            doc_selecionado_nome = st.selectbox("Selecione a revisão / emissão para leitura:", titulos_docs, key=f"sel_view_{sigla}")
            doc_atual = next(d for d in docs_categoria if d.get("titulo") == doc_selecionado_nome)
        else:
            doc_atual = docs_categoria[0]

        t_doc = doc_atual.get('titulo', sigla)
        s_doc = doc_atual.get('subtitulo', doc_atual.get('nome_arquivo', ''))
        dt_doc = doc_atual.get('data_envio', '-')
        nome_arquivo = doc_atual.get('nome_arquivo', f'{sigla}.pdf')
        b64_conteudo = doc_atual.get('conteudo_b64', '')
        bytes_bin = base64.b64decode(b64_conteudo)

        status_badge_html = get_status_badge(doc_atual.get("status", "Published"))

        col_bar1, col_bar2 = st.columns([3.5, 1.5])
        with col_bar1:
            st.markdown(f"""
                <div style="padding: 4px 0 10px 0;">
                    <div style="font-weight: 800; font-size: 1.1rem; color: #0A192F;">📖 {t_doc}</div>
                    <div style="font-size: 0.85rem; color: #475569;">{s_doc}</div>
                    <div style="font-size: 0.78rem; color: #64748B; margin-top: 4px; display: flex; align-items: center; gap: 8px;">
                        {status_badge_html}
                        <span>• Disponibilizado em: {dt_doc}</span>
                    </div>
                </div>
            """, unsafe_allow_html=True)
        with col_bar2:
            st.write("")
            st.download_button(
                label="⬇️ Baixar Cópia (PDF)",
                data=bytes_bin,
                file_name=nome_arquivo,
                use_container_width=True,
                key=f"dl_viewer_{sigla}_{doc_atual.get('titulo', '')}"
            )

        if nome_arquivo.lower().endswith(".pdf"):
            html_pdfjs = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="utf-8">
                <script src="https://cdnjs.cloudflare.com/ajax/libs/pdf.js/2.16.105/pdf.min.js"></script>
                <style>
                    body {{
                        margin: 0;
                        padding: 0;
                        background: #F1F5F9;
                        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                    }}
                    #viewer_wrapper {{
                        display: flex;
                        flex-direction: column;
                        width: 100%;
                        height: 850px;
                        background: #1E293B;
                        border-radius: 10px;
                        overflow: hidden;
                        border: 1px solid #CBD5E1;
                    }}
                    #viewer_wrapper:fullscreen {{
                        width: 100vw !important;
                        height: 100vh !important;
                        border-radius: 0 !important;
                    }}
                    #toolbar {{
                        display: flex;
                        align-items: center;
                        justify-content: space-between;
                        background: #0A192F;
                        color: #FFFFFF;
                        padding: 10px 18px;
                        user-select: none;
                        flex-shrink: 0;
                    }}
                    .btn-group {{
                        display: flex;
                        gap: 8px;
                        align-items: center;
                    }}
                    .tool-btn {{
                        background: #1B263B;
                        color: #FFFFFF;
                        border: 1px solid #334155;
                        padding: 6px 12px;
                        border-radius: 6px;
                        cursor: pointer;
                        font-weight: 600;
                        font-size: 0.84rem;
                        transition: all 0.2s;
                        display: inline-flex;
                        align-items: center;
                        gap: 4px;
                    }}
                    .tool-btn:hover {{
                        background: #F26419;
                        border-color: #F26419;
                    }}
                    #page_info, #zoom_info {{
                        font-size: 0.86rem;
                        font-weight: 600;
                        color: #E2E8F0;
                    }}
                    #pdf_container {{
                        flex: 1;
                        width: 100%;
                        overflow: auto;
                        display: flex;
                        justify-content: center;
                        align-items: flex-start;
                        background: #334155;
                        padding: 24px 0;
                    }}
                    canvas {{
                        box-shadow: 0 10px 30px rgba(0,0,0,0.45);
                        border-radius: 4px;
                        background: #FFFFFF;
                        margin: 0 auto;
                        display: block;
                    }}
                </style>
            </head>
            <body>
                <div id="viewer_wrapper">
                    <div id="toolbar">
                        <div class="btn-group">
                            <button class="tool-btn" id="prev_page">◀ Anterior</button>
                            <span id="page_info">Página <span id="page_num">1</span> de <span id="page_count">-</span></span>
                            <button class="tool-btn" id="next_page">Próxima ▶</button>
                        </div>
                        <div class="btn-group">
                            <button class="tool-btn" id="zoom_out">🔍 -</button>
                            <span id="zoom_info">130%</span>
                            <button class="tool-btn" id="zoom_in">🔍 +</button>
                            <button class="tool-btn" id="btn_fullscreen" style="margin-left: 10px; background: #F26419; border-color: #F26419;">⛶ Ecrã Inteiro</button>
                        </div>
                    </div>
                    <div id="pdf_container">
                        <canvas id="pdf_canvas"></canvas>
                    </div>
                </div>

                <script>
                    const pdfData = atob("{b64_conteudo}");
                    pdfjsLib.GlobalWorkerOptions.workerSrc = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/2.16.105/pdf.worker.min.js';

                    let pdfDoc = null,
                        pageNum = 1,
                        scale = 1.30,
                        currentRenderTask = null,
                        canvas = document.getElementById('pdf_canvas'),
                        ctx = canvas.getContext('2d');

                    function renderPage(num) {{
                        if (currentRenderTask) {{
                            currentRenderTask.cancel();
                        }}

                        pdfDoc.getPage(num).then(function(page) {{
                            let viewport = page.getViewport({{scale: scale}});
                            canvas.height = viewport.height;
                            canvas.width = viewport.width;

                            let renderContext = {{
                                canvasContext: ctx,
                                viewport: viewport
                            }};
                            
                            currentRenderTask = page.render(renderContext);
                            currentRenderTask.promise.then(function() {{
                                currentRenderTask = null;
                            }}).catch(function(err) {{
                                if (err && err.name !== 'RenderingCancelledException') {{
                                    console.error("Erro na renderização:", err);
                                }}
                            }});
                        }});

                        document.getElementById('page_num').textContent = num;
                        document.getElementById('zoom_info').textContent = Math.round(scale * 100) + '%';
                    }}

                    document.getElementById('prev_page').addEventListener('click', function() {{
                        if (pageNum <= 1) return;
                        pageNum--;
                        renderPage(pageNum);
                    }});

                    document.getElementById('next_page').addEventListener('click', function() {{
                        if (pageNum >= pdfEsse erro aconteceu exatamente pelo mesmo motivo anterior: a marcação textual `` ficou acidentalmente anexada ao final da variável Python na linha de código, o que quebra a sintaxe da linguagem.

Aqui está o código completo do **`app.py`** 100% limpo, sem nenhuma tag solta, com o controle dos 4 estados (**WIP**, **Shared**, **Published**, **Archived**) e o leitor de PDF via canvas plenamente funcional:

```python
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import json
import base64
import os
from datetime import datetime
from github import Github

# -------------------------------------------------------------
# FUNÇÃO AUXILIAR PARA LEITURA DE FICHEIROS EM BASE64
# -------------------------------------------------------------
def get_base64_file(caminho):
    if os.path.exists(caminho):
        try:
            with open(caminho, "rb") as f:
                return base64.b64encode(f.read()).decode("utf-8")
        except Exception:
            return ""
    return ""

icone_favicon = "JE.png" if os.path.exists("JE.png") else "🔷"

# -------------------------------------------------------------
# CONFIGURAÇÃO DA PÁGINA
# -------------------------------------------------------------
st.set_page_config(
    page_title="BIM INSIGHT | Portal de Gestão Estratégica",
    page_icon=icone_favicon,
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------------------------------------------------
# INTEGRAÇÃO COM A BASE DE DADOS NO GITHUB
# -------------------------------------------------------------
GITHUB_TOKEN = st.secrets.get("GITHUB_TOKEN", "")
REPO_NAME = st.secrets.get("REPO_NAME", "")
DATA_FILE_PATH = "dados.json"

@st.cache_data(ttl=5)
def carregar_dados():
    try:
        g = Github(GITHUB_TOKEN)
        repo = g.get_repo(REPO_NAME)
        conteudo = repo.get_contents(DATA_FILE_PATH)
        dados = json.loads(conteudo.decoded_content.decode("utf-8"))
        return dados, conteudo.sha
    except Exception:
        try:
            with open("dados.json", "r", encoding="utf-8") as f:
                return json.load(f), None
        except Exception:
            return {"empresas": {}}, None

def salvar_dados(novos_dados, sha=None):
    conteudo_str = json.dumps(novos_dados, indent=2, ensure_ascii=False)
    try:
        g = Github(GITHUB_TOKEN)
        repo = g.get_repo(REPO_NAME)
        if sha:
            repo.update_file(DATA_FILE_PATH, "Atualização via Portal BIM INSIGHT", conteudo_str, sha)
        else:
            conteudo_atual = repo.get_contents(DATA_FILE_PATH)
            repo.update_file(DATA_FILE_PATH, "Atualização via Portal BIM INSIGHT", conteudo_str, conteudo_atual.sha)
        st.cache_data.clear()
        return True
    except Exception:
        with open("dados.json", "w", encoding="utf-8") as f:
            f.write(conteudo_str)
        st.cache_data.clear()
        return True

DADOS, SHA_ATUAL = carregar_dados()
ADMIN_SENHA = st.secrets.get("ADMIN_SENHA", "admin123")

# -------------------------------------------------------------
# GESTÃO DE SESSÃO DO UTILIZADOR
# -------------------------------------------------------------
if "usuario_logado" not in st.session_state:
    st.session_state["usuario_logado"] = None
if "tipo_usuario" not in st.session_state:
    st.session_state["tipo_usuario"] = None

def login(usuario, senha):
    if usuario.lower() == "admin" and senha == ADMIN_SENHA:
        st.session_state["usuario_logado"] = "ADMIN"
        st.session_state["tipo_usuario"] = "admin"
        return True
    empresas = DADOS.get("empresas", {})
    if usuario in empresas and empresas[usuario]["senha"] == senha:
        st.session_state["usuario_logado"] = usuario
        st.session_state["tipo_usuario"] = "cliente"
        return True
    return False

def logout():
    st.session_state["usuario_logado"] = None
    st.session_state["tipo_usuario"] = None
    st.rerun()

# -------------------------------------------------------------
# TELA DE LOGIN COM BACKGROUND EM VÍDEO
# -------------------------------------------------------------
if not st.session_state["usuario_logado"]:
    b64_video = ""
    try:
        with open("124333-730771399_medium.mp4", "rb") as vf:
            b64_video = base64.b64encode(vf.read()).decode()
    except Exception:
        pass

    b64_logo = ""
    try:
        with open("logo.png", "rb") as lf:
            b64_logo = base64.b64encode(lf.read()).decode()
    except Exception:
        pass

    st.markdown(
        f"""
        <style>
            header[data-testid="stHeader"] {{
                background: transparent !important;
                z-index: 100;
            }}
            .stApp {{
                background: transparent !important;
            }}
            .bg-video-container {{
                position: fixed;
                top: 0;
                left: 0;
                width: 100vw;
                height: 100vh;
                overflow: hidden;
                z-index: -2;
            }}
            .bg-video {{
                width: 100%;
                height: 100%;
                object-fit: cover;
            }}
            .bg-overlay {{
                position: fixed;
                top: 0;
                left: 0;
                width: 100vw;
                height: 100vh;
                background: rgba(11, 17, 32, 0.82);
                backdrop-filter: blur(4px);
                z-index: -1;
            }}
            div[data-testid="stForm"] {{
                background: rgba(15, 23, 42, 0.90) !important;
                border: 1px solid #334155 !important;
                box-shadow: 0 20px 45px rgba(0, 0, 0, 0.6) !important;
                border-radius: 14px !important;
                padding: 24px !important;
            }}
            div[data-testid="stForm"] label,
            div[data-testid="stForm"] label p {{
                color: #CBD5E1 !important;
                font-weight: 600 !important;
                font-size: 0.88rem !important;
            }}

            div[data-testid="stForm"] input,
            div[data-testid="stForm"] input[type="text"],
            div[data-testid="stForm"] input[type="password"] {{
                color: #000000 !important;
                -webkit-text-fill-color: #000000 !important;
                font-weight: 600 !important;
                font-size: 0.95rem !important;
                caret-color: #000000 !important;
            }}

            div[data-testid="stForm"] svg {{
                fill: #475569 !important;
                color: #475569 !important;
            }}

            div[data-testid="stForm"] [data-testid="stVerticalBlock"] > div:has(button),
            div[data-testid="stForm"] > div:last-child {{
                border-top: 1px solid #334155 !important;
                margin-top: 14px !important;
                padding-top: 14px !important;
            }}
        </style>
        
        <div class="bg-video-container">
            <video class="bg-video" autoplay loop muted playsinline>
                <source src="data:video/mp4;base64,{b64_video}" type="video/mp4">
            </video>
        </div>
        <div class="bg-overlay"></div>
        """,
        unsafe_allow_html=True
    )

    col_logo, _ = st.columns([1, 4])
    with col_logo:
        if b64_logo:
            st.markdown(
                f"""
                <div style="margin-top: 10px; margin-left: 10px; width: 140px;">
                    <img src="data:image/png;base64,{b64_logo}" style="width: 100%; height: auto; display: block; filter: invert(1) brightness(1.2);">
                </div>
                """,
                unsafe_allow_html=True
            )

    st.markdown("""
        <div style="text-align: center; margin-top: 35px; margin-bottom: 25px;">
            <h1 style="font-size: 2.3rem; font-weight: 800; letter-spacing: 0.05em; margin-bottom: 4px; color: #ffffff; text-shadow: 0 2px 10px rgba(0,0,0,0.6);">PORTAL BIM INSIGHT</h1>
            <p style="color: #cbd5e1; font-size: 1.1rem; margin-top: 0px; text-shadow: 0 2px 6px rgba(0,0,0,0.6);">Acompanhamento Estratégico</p>
        </div>
    """, unsafe_allow_html=True)

    c1, c2, c3 = st.columns([1, 1.15, 1])
    with c2:
        with st.form("form_login"):
            usuario = st.text_input("Código de Acesso / Usuário")
            senha = st.text_input("Senha", type="password")
            btn_entrar = st.form_submit_button("Entrar no Portal", use_container_width=True)
            
            if btn_entrar:
                if login(usuario, senha):
                    st.success("Acesso autorizado!")
                    st.rerun()
                else:
                    st.error("Credenciais inválidas. Verifique o código e a senha.")
    st.stop()

# -------------------------------------------------------------
# PALETA 60-30-10: BASE #F8F9FA | ESTRUTURA #0A192F | DESTAQUE #F26419
# -------------------------------------------------------------
st.markdown("""
<style>
    .stApp,
    section[data-testid="stMain"],
    div[data-testid="stAppViewBlockContainer"],
    div[data-testid="stMainBlockContainer"] {
        background-color: #F8F9FA !important;
        color: #0A192F !important;
    }
    
    section[data-testid="stMain"] h1,
    section[data-testid="stMain"] h2,
    section[data-testid="stMain"] h3,
    section[data-testid="stMain"] h4 {
        color: #0A192F !important;
        font-weight: 800 !important;
    }
    section[data-testid="stMain"] p,
    section[data-testid="stMain"] span,
    section[data-testid="stMain"] div,
    section[data-testid="stMain"] label {
        color: #1B263B !important;
    }

    section[data-testid="stSidebar"] {
        background-color: #0A192F !important;
        border-right: 1px solid #1B263B !important;
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span {
        color: #F8F9FA !important;
    }

    button[kind="primary"], div.stButton > button {
        background-color: #F26419 !important;
        color: #FFFFFF !important;
        border: 1px solid #F26419 !important;
        border-radius: 8px !important;
        font-weight: 700 !important;
        box-shadow: 0 2px 10px rgba(242, 100, 25, 0.25) !important;
        transition: all 0.2s ease-in-out !important;
    }
    button[kind="primary"]:hover, div.stButton > button:hover {
        background-color: #D9530F !important;
        border-color: #D9530F !important;
        transform: translateY(-1px);
        box-shadow: 0 4px 14px rgba(242, 100, 25, 0.35) !important;
    }

    div[data-testid="stRadio"] div[role="radiogroup"] {
        gap: 6px !important;
    }
    div[data-testid="stRadio"] div[role="radiogroup"] label > div:first-child,
    div[data-testid="stRadio"] div[role="radiogroup"] label input[type="radio"],
    div[data-testid="stRadio"] svg {
        display: none !important;
        opacity: 0 !important;
        width: 0 !important;
        height: 0 !important;
        visibility: hidden !important;
    }
    div[data-testid="stRadio"] div[role="radiogroup"] label {
        display: flex !important;
        align-items: center !important;
        background: rgba(255, 255, 255, 0.04) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 8px !important;
        padding: 9px 14px !important;
        margin: 0 !important;
        cursor: pointer !important;
        transition: all 0.2s ease-in-out !important;
        width: 100% !important;
        box-sizing: border-box !important;
    }
    div[data-testid="stRadio"] div[role="radiogroup"] label:hover {
        background: rgba(242, 100, 25, 0.12) !important;
        border-color: rgba(242, 100, 25, 0.4) !important;
        transform: translateX(3px);
    }
    div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) {
        background: rgba(242, 100, 25, 0.18) !important;
        border-left: 4px solid #F26419 !important;
        border-top: 1px solid rgba(242, 100, 25, 0.3) !important;
        border-right: 1px solid rgba(242, 100, 25, 0.3) !important;
        border-bottom: 1px solid rgba(242, 100, 25, 0.3) !important;
        box-shadow: 0 2px 10px rgba(242, 100, 25, 0.2) !important;
    }
    div[data-testid="stRadio"] div[role="radiogroup"] label p,
    div[data-testid="stRadio"] div[role="radiogroup"] label div[data-testid="stMarkdownContainer"] p {
        color: #94A3B8 !important;
        font-size: 0.88rem !important;
        font-weight: 600 !important;
        margin: 0 !important;
        letter-spacing: 0.02em !important;
    }
    div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) p,
    div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) div[data-testid="stMarkdownContainer"] p {
        color: #F8F9FA !important;
        font-weight: 800 !important;
    }

    .metric-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 18px 20px;
        box-shadow: 0 4px 16px rgba(10, 25, 47, 0.05);
        border-top: 3px solid #0A192F;
    }
    .metric-title {
        font-size: 0.8rem;
        font-weight: 700;
        color: #475569 !important;
        letter-spacing: 0.02em;
        margin-bottom: 6px;
    }
    .metric-value {
        font-size: 1.65rem;
        font-weight: 900;
        color: #0A192F !important;
        margin-bottom: 4px;
    }
    .metric-sub {
        font-size: 0.78rem;
        color: #64748B !important;
        font-weight: 600;
    }
    .swot-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 16px;
        box-shadow: 0 2px 10px rgba(10, 25, 47, 0.04);
        height: 100%;
    }
    .swot-title {
        font-weight: 800;
        font-size: 0.95rem;
        color: #0A192F !important;
        margin-bottom: 8px;
    }
    .doc-box {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 24px 20px;
        margin-top: 10px;
        margin-bottom: 12px;
        box-shadow: 0 2px 8px rgba(10, 25, 47, 0.03);
    }
</style>
""", unsafe_allow_html=True)

# -------------------------------------------------------------
# FUNÇÃO AUXILIAR PARA RENDERIZAR BADGE DE STATUS (ISO 19650)
# -------------------------------------------------------------
def get_status_badge(status):
    status = status if status else "Published"
    status_lower = status.lower()
    
    if status_lower == "wip":
        bg_color = "#EAB308"
        texto = "WIP (Trabalho em Curso)"
    elif status_lower == "shared":
        bg_color = "#0284C7"
        texto = "Shared (Partilhado)"
    elif status_lower == "archived":
        bg_color = "#64748B"
        texto = "Archived (Arquivado)"
    else:
        bg_color = "#16A34A"
        texto = "Published (Publicado)"

    return f'<span style="background: {bg_color}; color: #FFFFFF !important; padding: 3px 9px; border-radius: 4px; font-weight: 800; font-size: 0.76rem; letter-spacing: 0.03em;">{texto}</span>'

# -------------------------------------------------------------
# PAINEL DO ADMINISTRADOR (CONSULTORIA)
# -------------------------------------------------------------
if st.session_state["tipo_usuario"] == "admin":
    st.sidebar.markdown("**Administrador Conectado**")
    if st.sidebar.button("Terminar Sessão", use_container_width=True):
        logout()

    st.title("Painel de Gestão & Diagnóstico BIM (Admin)")
    tab_cad, tab_av, tab_swot, tab_doc, tab_doc_del, tab_del = st.tabs([
        "➕ Registar Empresa", 
        "📝 Inserir Nova Avaliação", 
        "🎯 Identidade & SWOT",
        "📁 Upload de Documentos", 
        "🗑️ Gerir / Excluir Documentos",
        "⚠️ Eliminar Empresa"
    ])
    
    # 1. Registar Empresa
    with tab_cad:
        st.subheader("Nova Empresa Cliente")
        with st.form("form_nova_empresa"):
            id_emp = st.text_input("ID único da Empresa (sem espaços, minúsculo)", placeholder="ex: fz_arquitetura")
            nome_emp = st.text_input("Nome da Empresa", placeholder="ex: FZ Arquitetura, Projeto e Gerenciamento")
            senha_emp = st.text_input("Senha de acesso do cliente", type="password")
            if st.form_submit_button("Salvar Empresa"):
                if id_emp and nome_emp and senha_emp:
                    DADOS.setdefault("empresas", {})[id_emp] = {
                        "nome": nome_emp,
                        "senha": senha_emp,
                        "avaliacoes": [],
                        "documentos": [],
                        "identidade_atual": {},
                        "identidade_sugestao": {},
                        "swot": {}
                    }
                    if salvar_dados(DADOS, SHA_ATUAL):
                        st.success(f"Empresa '{nome_emp}' registrada com sucesso!")
                        st.rerun()
                else:
                    st.warning("Preencha todos os campos obrigatórios.")

    # 2. Inserir Nova Avaliação
    with tab_av:
        st.subheader("Registrar Ciclo de Maturidade BIM")
        empresas_opts = list(DADOS.get("empresas", {}).keys())
        if not empresas_opts:
            st.info("Cadastre uma empresa primeiro.")
        else:
            emp_sel = st.selectbox("Selecione a Empresa", empresas_opts, format_func=lambda x: DADOS["empresas"][x]["nome"])
            with st.form("form_avaliacao"):
                c1, c2 = st.columns(2)
                ciclo_nome = c1.text_input("Identificação do Ciclo", value="Ciclo 1 - Start")
                data_av = c2.date_input("Data da Avaliação", value=datetime.today())
                
                st.markdown("### Pontuação por Domínio (0 a 40 pts - Matriz Succar)")
                st.caption("0: Ad-hoc | 10: Definido | 20: Gerenciado | 30: Integrado | 40: Otimizado")
                
                col_tec, col_proc, col_pol = st.columns(3)
                with col_tec:
                    st.markdown("**Tecnologia**")
                    p_soft = st.slider("Software", 0, 40, 20, step=10)
                    p_hard = st.slider("Hardware", 0, 40, 20, step=10)
                    p_rede = st.slider("Rede / Infra", 0, 40, 10, step=10)
                
                with col_proc:
                    st.markdown("**Processos**")
                    p_rec = st.slider("Recursos & Pessoal", 0, 40, 20, step=10)
                    p_flux = st.slider("Fluxo de Trabalho", 0, 40, 20, step=10)
                    p_prod = st.slider("Produtos & Serviços", 0, 40, 15, step=10)
                
                with col_pol:
                    st.markdown("**Políticas & Estágios**")
                    p_pol = st.slider("Políticas & Contratos", 0, 40, 10, step=10)
                    p_est1 = st.slider("Estágio 1 (Modelagem)", 0, 40, 20, step=10)
                    p_est2 = st.slider("Estágio 2 (Colaboração)", 0, 40, 10, step=10)
                    p_est3 = st.slider("Estágio 3 (Integração)", 0, 40, 0, step=10)
                
                btn_salvar_av = st.form_submit_button("Salvar Avaliação no Banco", use_container_width=True)
                if btn_salvar_av:
                    pontos = [p_soft, p_hard, p_rede, p_rec, p_flux, p_prod, p_pol, p_est1, p_est2, p_est3]
                    media = sum(pontos) / len(pontos)
                    
                    nivel = "Ad-Hoc / Inicial"
                    if media >= 35: nivel = "Otimizado"
                    elif media >= 25: nivel = "Integrado"
                    elif media >= 15: nivel = "Gerenciado"
                    elif media >= 5: nivel = "Definido"
                    
                    nova_av = {
                        "data": str(data_av),
                        "ciclo": ciclo_nome,
                        "software": p_soft,
                        "hardware": p_hard,
                        "rede": p_rede,
                        "recursos": p_rec,
                        "fluxo": p_flux,
                        "produtos": p_prod,
                        "politicas": p_pol,
                        "estagio_modelagem": p_est1,
                        "estagio_colaboracao": p_est2,
                        "estagio_integracao": p_est3,
                        "media_global": round(media, 1),
                        "nivel": nivel
                    }
                    DADOS["empresas"][emp_sel]["avaliacoes"].append(nova_av)
                    if salvar_dados(DADOS, SHA_ATUAL):
                        st.success("Avaliação gravada e sincronizada com sucesso!")
                        st.rerun()

    # 3. Gerir Identidade Estratégica & Análise SWOT
    with tab_swot:
        st.subheader("Configurar Identidade Estratégica & Análise SWOT")
        empresas_opts = list(DADOS.get("empresas", {}).keys())
        if not empresas_opts:
            st.info("Cadastre uma empresa primeiro.")
        else:
            emp_sel_swot = st.selectbox("Selecione a Empresa", empresas_opts, format_func=lambda x: DADOS["empresas"][x]["nome"], key="sel_emp_swot")
            dados_emp_atual = DADOS["empresas"][emp_sel_swot]
            
            id_atual = dados_emp_atual.get("identidade_atual", dados_emp_atual.get("identidade", {}))
            id_sugestao = dados_emp_atual.get("identidade_sugestao", {})
            swot_atual = dados_emp_atual.get("swot", {})
            
            padrao_atual_missao = id_atual.get("missao", "Oferecer Conceito e Eficiência na Execução e Gestão de Projetos, Planejamento e Acompanhamento de Empreendimentos. Ser referência em entregas nos prazos estabelecidos e de acordo com melhores técnicas aplicáveis.")
            padrao_atual_visao = id_atual.get("visao", "Buscar garantir que o projeto tenha soluções inteligentes, viabilidade na execução e supere as expectativas do cliente.")
            padrao_atual_valores = id_atual.get("valores", "Ter compromisso de buscar soluções que tenham padrão de qualidade, sem esquecermos do melhor custo benefício. A arquitetura e a sustentabilidade se unem. Creditamos os valores considerados pelo cliente.")

            padrao_sugestao_missao = id_sugestao.get("missao", "Desenvolver projetos integrados e gestão técnica com excelência orientada à metodologia BIM, transformando necessidades espaciais e operacionais em soluções arquitetónicas eficientes, sustentáveis e de alta previsibilidade construtiva.")
            padrao_sugestao_visao = id_sugestao.get("visao", "Consolidar-se como referência em maturidade digital e processos BIM integrados (ISO 19650), antecipando decisões executivas, otimizando custos e garantindo entregáveis de alto desempenho.")
            padrao_sugestao_valores = id_sugestao.get("valores", "• Rigor Técnico: Modelação precisa e consistência da informação.\n• Colaboração Aberta: Integração transparente entre disciplinas e stakeholders.\n• Inovação Contínua: Adoção prática das melhores diretrizes e normas digitais.\n• Sustentabilidade: Redução mensurável de retrabalhos via coordenação virtual.")

            with st.form("form_identidade_swot"):
                st.markdown("### 🏛️ Estado Atual da Empresa (Como está hoje)")
                txt_atual_missao = st.text_area("Missão Vigente", value=padrao_atual_missao, height=80)
                txt_atual_visao = st.text_area("Visão Vigente", value=padrao_atual_visao, height=80)
                txt_atual_valores = st.text_area("Valores Vigentes", value=padrao_atual_valores, height=90)

                st.markdown("---")
                st.markdown("### 💡 Estado Proposto")
                txt_sug_missao = st.text_area("Proposta de Missão", value=padrao_sugestao_missao, height=80)
                txt_sug_visao = st.text_area("Proposta de Visão", value=padrao_sugestao_visao, height=80)
                txt_sug_valores = st.text_area("Proposta de Valores", value=padrao_sugestao_valores, height=100)

                st.markdown("---")
                st.markdown("### 📊 Matriz SWOT")
                c_swot_a, c_swot_b = st.columns(2)
                with c_swot_a:
                    txt_forcas = st.text_area("🟢 Forças (Strengths)", value=swot_atual.get("forcas", "• Engajamento da liderança na consolidação dos fluxos digitais.\n• Reputação consolidada em arquitetura de alto padrão e detalhe executivo.\n• Disponibilidade técnica da equipa."), height=100)
                    txt_fraquezas = st.text_area("🟡 Fraquezas (Weaknesses)", value=swot_atual.get("fraquezas", "• Necessidade de padronização nas famílias e templates paramétricos.\n• Fluxos de deteção de interferências (Clash Detection) em fase inicial.\n• Documentação de processos (BEP) em consolidação."), height=100)
                with c_swot_b:
                    txt_oportunidades = st.text_area("🔵 Oportunidades (Opportunities)", value=swot_atual.get("oportunidades", "• Diferenciação comercial perante editais e clientes corporativos com exigência BIM.\n• Redução drástica de retrabalhos em obra através da pré-construção virtual.\n• Oferta de serviços de coordenação BIM avançada."), height=100)
                    txt_ameacas = st.text_area("🔴 Ameaças (Threats)", value=swot_atual.get("ameacas", "• Projetistas complementares com entregas limitadas a CAD 2D tradicional.\n• Prazos agressivos de mercado no início dos projetos.\n• Custos recorrentes de licenciamento e estações de alta performance."), height=100)

                if st.form_submit_button("Gravar Alterações de Identidade & SWOT", use_container_width=True):
                    DADOS["empresas"][emp_sel_swot]["identidade_atual"] = {
                        "missao": txt_atual_missao,
                        "visao": txt_atual_visao,
                        "valores": txt_atual_valores
                    }
                    DADOS["empresas"][emp_sel_swot]["identidade_sugestao"] = {
                        "missao": txt_sug_missao,
                        "visao": txt_sug_visao,
                        "valores": txt_sug_valores
                    }
                    DADOS["empresas"][emp_sel_swot]["swot"] = {
                        "forcas": txt_forcas,
                        "fraquezas": txt_fraquezas,
                        "oportunidades": txt_oportunidades,
                        "ameacas": txt_ameacas
                    }
                    if salvar_dados(DADOS, SHA_ATUAL):
                        st.success("Identidade Estratégica e Matriz SWOT guardadas com sucesso!")
                        st.rerun()

    # 4. Upload de Documentos
    with tab_doc:
        st.subheader("Subir Relatório ou Diretrizes para a Empresa")
        empresas_opts = list(DADOS.get("empresas", {}).keys())
        if empresas_opts:
            emp_doc = st.selectbox("Selecione a Empresa Destinatária", empresas_opts, format_func=lambda x: DADOS["empresas"][x]["nome"], key="sel_emp_doc")
            
            c_doc1, c_doc2 = st.columns(2)
            with c_doc1:
                categoria = st.selectbox("Tipo de Documento", [
                    "PIB", "BEP", "MIDP", "OIR", "AIR", "PIR", "EIR", "Geral"
                ])
            with c_doc2:
                status_doc = st.selectbox("Estado do Documento (CDE / ISO 19650)", [
                    "Published", "Shared", "WIP", "Archived"
                ], help="WIP: Em elaboração | Shared: Em revisão/coordenação | Published: Oficial homologado | Archived: Histórico arquivado")

            doc_nome = st.text_input("Título do Documento (Ex: Plano de Implementação BIM - Revisão A)")
            s_doc = st.text_input("Subtítulo / Descrição (Ex: Versão preliminar para homologação)")
            arquivo = st.file_uploader("Selecione o arquivo (PDF, DWG, XLSX, ZIP)", type=["pdf", "xlsx", "docx", "zip"])
            
            if st.button("Enviar Arquivo"):
                if arquivo and doc_nome:
                    bytes_data = arquivo.read()
                    base64_str = base64.b64encode(bytes_data).decode("utf-8")
                    novo_doc = {
                        "categoria": categoria,
                        "status": status_doc,
                        "titulo": doc_nome,
                        "subtitulo": s_doc,
                        "nome_arquivo": arquivo.name,
                        "data_envio": datetime.now().strftime("%d/%m/%Y %H:%M"),
                        "conteudo_b64": base64_str
                    }
                    DADOS["empresas"][emp_doc].setdefault("documentos", []).append(novo_doc)
                    if salvar_dados(DADOS, SHA_ATUAL):
                        st.success(f"Documento '{arquivo.name}' disponibilizado no estado [{status_doc}] com sucesso!")
                        st.rerun()
                else:
                    st.warning("Forneça o título e selecione um arquivo.")

    # 5. Gerir, Atualizar Estado e Excluir Documentos
    with tab_doc_del:
        st.subheader("Gerenciar Estado e Excluir Emissões")
        empresas_opts = list(DADOS.get("empresas", {}).keys())
        if empresas_opts:
            emp_sel_docs = st.selectbox("Selecione a Empresa", empresas_opts, format_func=lambda x: DADOS["empresas"][x]["nome"], key="sel_emp_gerir_docs")
            docs_empresa = DADOS["empresas"][emp_sel_docs].get("documentos", [])
            
            if not docs_empresa:
                st.info("Nenhum documento cadastrado para esta empresa.")
            else:
                st.markdown(f"**Total de Documentos Registados:** {len(docs_empresa)}")
                
                lista_status = ["Published", "Shared", "WIP", "Archived"]
                
                for idx, doc in enumerate(docs_empresa):
                    c_del1, c_del2, c_del3, c_del4 = st.columns([3.2, 1.8, 1.4, 0.8])
                    with c_del1:
                        st.markdown(f"📄 **{doc.get('titulo', 'Documento')}** (`{doc.get('nome_arquivo', '')}`)")
                        st.caption(f"Categoria: **{doc.get('categoria', 'Geral')}** | Data: {doc.get('data_envio', '-')}")
                    with c_del2:
                        st.caption(doc.get('subtitulo', ''))
                    with c_del3:
                        status_atual = doc.get("status", "Published")
                        idx_sel = lista_status.index(status_atual) if status_atual in lista_status else 0
                        novo_st = st.selectbox("Estado", lista_status, index=idx_sel, key=f"sel_st_doc_{idx}")
                        if novo_st != status_atual:
                            doc["status"] = novo_st
                            if salvar_dados(DADOS, SHA_ATUAL):
                                st.toast(f"Estado de '{doc.get('titulo')}' atualizado para {novo_st}!")
                                st.rerun()
                    with c_del4:
                        st.write("")
                        if st.button("🗑️", key=f"btn_del_doc_{idx}", help="Excluir documento definitivamente"):
                            DADOS["empresas"][emp_sel_docs]["documentos"].pop(idx)
                            if salvar_dados(DADOS, SHA_ATUAL):
                                st.success("Documento removido com sucesso!")
                                st.rerun()
                    st.markdown("<hr style='margin: 8px 0; border: none; border-top: 1px solid #E2E8F0;'>", unsafe_allow_html=True)

    # 6. Eliminar Empresa
    with tab_del:
        st.subheader("Eliminar Empresa")
        empresas_opts = list(DADOS.get("empresas", {}).keys())
        if empresas_opts:
            emp_rm = st.selectbox("Empresa a remover", empresas_opts, format_func=lambda x: DADOS["empresas"][x]["nome"], key="rm_emp")
            if st.button("Confirmar Eliminação Definitiva", type="primary"):
                del DADOS["empresas"][emp_rm]
                if salvar_dados(DADOS, SHA_ATUAL):
                    st.success("Empresa eliminada do sistema!")
                    st.rerun()
    st.stop()

# -------------------------------------------------------------
# ÁREA DO CLIENTE (PORTAL BIM INSIGHT)
# -------------------------------------------------------------
empresa_id = st.session_state["usuario_logado"]
empresa_dados = DADOS.get("empresas", {}).get(empresa_id, {})
nome_empresa = empresa_dados.get("nome", "Organização")
avaliacoes = empresa_dados.get("avaliacoes", [])
documentos = empresa_dados.get("documentos", [])

identidade_atual_emp = empresa_dados.get("identidade_atual", empresa_dados.get("identidade", {}))
identidade_sugestao_emp = empresa_dados.get("identidade_sugestao", {})
swot_emp = empresa_dados.get("swot", {})

b64_je_icon = get_base64_file("JE.png")

with st.sidebar:
    if b64_je_icon:
        icone_marca_html = f'<img src="data:image/png;base64,{b64_je_icon}" style="width: 38px; height: 38px; object-fit: contain; border-radius: 4px; filter: invert(1); display: block;">'
    else:
        icone_marca_html = '<div style="width: 36px; height: 36px; background: #1B263B; border-radius: 6px; display: flex; align-items: center; justify-content: center; font-weight: 900; font-size: 1rem; color: #F26419;">JE</div>'

    html_header_side = f"""
        <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 24px; padding-top: 8px;">
            {icone_marca_html}
            <div>
                <div style="font-weight: 900; font-size: 1.05rem; letter-spacing: 0.04em; color: #F8F9FA;">BIM INSIGHT</div>
                <div style="font-size: 0.72rem; color: #94A3B8;">Acompanhamento Estratégico</div>
            </div>
        </div>
    """
    st.markdown(html_header_side, unsafe_allow_html=True)
    
    lista_abas = [
        "Visão Geral",
        "PIB",
        "BEP",
        "MIDP",
        "OIR",
        "AIR",
        "PIR",
        "EIR",
        "Entregáveis"
    ]
    
    menu_selecionado = st.radio(
        "Navegação",
        lista_abas,
        label_visibility="collapsed"
    )
    
    st.markdown("<div style='margin-top: 60px;'></div>", unsafe_allow_html=True)
    primeiro_nome = nome_empresa.split()[0] if nome_empresa else "Cliente"
    st.caption(f"Conectado como: **{primeiro_nome}**")
    if st.button("Terminar Sessão", use_container_width=True):
        logout()

# CABEÇALHO EXECUTIVO NA ÁREA PRINCIPAL
html_topo_exec = f"""
    <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 24px;">
        <div>
            <h1 style="font-size: 1.95rem; font-weight: 900; color: #0A192F; margin: 0;">{nome_empresa}</h1>
            <p style="font-size: 0.95rem; color: #F26419; margin: 4px 0 0 0; font-weight: 700;">Visão Estratégica BIM</p>
        </div>
        <div style="text-align: right; color: #475569; font-size: 0.82rem; line-height: 1.4; font-weight: 600;">
            Mais eficiência.<br>Melhores decisões.<br>Resultados sustentáveis.
        </div>
    </div>
"""
st.markdown(html_topo_exec, unsafe_allow_html=True)

# -------------------------------------------------------------
# FUNÇÃO PARA RENDERIZAR MÓDULO DOCUMENTAL (SEM CAIXAS INTERMEDIÁRIAS)
# -------------------------------------------------------------
def renderizar_modulo_documental(sigla, nome_completo, descricao):
    st.markdown(f"""
        <div style="margin-bottom: 20px;">
            <div style="display: flex; align-items: center; gap: 10px;">
                <span style="background: #F26419; color: #FFFFFF !important; font-weight: 800; font-size: 0.85rem; padding: 4px 10px; border-radius: 6px;">{sigla}</span>
                <h2 style="font-size: 1.4rem; font-weight: 800; color: #0A192F; margin: 0;">{nome_completo}</h2>
            </div>
            <p style="font-size: 0.9rem; color: #475569; margin: 6px 0 0 0; font-weight: 500;">{descricao}</p>
        </div>
    """, unsafe_allow_html=True)

    docs_categoria = [d for d in documentos if d.get("categoria") == sigla or sigla in d.get("titulo", "").upper()]

    if not docs_categoria:
        st.markdown(f"""
            <div class="doc-box" style="text-align: center;">
                <div style="font-size: 2rem; margin-bottom: 8px;">📑</div>
                <div style="font-weight: 800; font-size: 1.1rem; color: #0A192F;">Documento em Fase de Estruturação / Homologação</div>
                <div style="font-size: 0.88rem; color: #64748B; margin-top: 6px;">
                    O documento de <b>{sigla}</b> está a ser desenvolvido com a equipa técnica. Assim que for concluído e homologado, o leitor interativo ficará disponível nesta secção.
                </div>
            </div>
        """, unsafe_allow_html=True)
    else:
        if len(docs_categoria) > 1:
            titulos_docs = [d.get("titulo", sigla) for d in docs_categoria]
            doc_selecionado_nome = st.selectbox("Selecione a revisão / emissão para leitura:", titulos_docs, key=f"sel_view_{sigla}")
            doc_atual = next(d for d in docs_categoria if d.get("titulo") == doc_selecionado_nome)
        else:
            doc_atual = docs_categoria[0]

        t_doc = doc_atual.get('titulo', sigla)
        s_doc = doc_atual.get('subtitulo', doc_atual.get('nome_arquivo', ''))
        dt_doc = doc_atual.get('data_envio', '-')
        nome_arquivo = doc_atual.get('nome_arquivo', f'{sigla}.pdf')
        b64_conteudo = doc_atual.get('conteudo_b64', '')
        bytes_bin = base64.b64decode(b64_conteudo)

        status_badge_html = get_status_badge(doc_atual.get("status", "Published"))

        col_bar1, col_bar2 = st.columns([3.5, 1.5])
        with col_bar1:
            st.markdown(f"""
                <div style="padding: 4px 0 10px 0;">
                    <div style="font-weight: 800; font-size: 1.1rem; color: #0A192F;">📖 {t_doc}</div>
                    <div style="font-size: 0.85rem; color: #475569;">{s_doc}</div>
                    <div style="font-size: 0.78rem; color: #64748B; margin-top: 4px; display: flex; align-items: center; gap: 8px;">
                        {status_badge_html}
                        <span>• Disponibilizado em: {dt_doc}</span>
                    </div>
                </div>
            """, unsafe_allow_html=True)
        with col_bar2:
            st.write("")
            st.download_button(
                label="⬇️ Baixar Cópia (PDF)",
                data=bytes_bin,
                file_name=nome_arquivo,
                use_container_width=True,
                key=f"dl_viewer_{sigla}_{doc_atual.get('titulo', '')}"
            )

        # LEITOR PDF VIA CANVAS COM SUPORTE EDGE E FULLSCREEN
        if nome_arquivo.lower().endswith(".pdf"):
            html_pdfjs = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="utf-8">
                <script src="[https://cdnjs.cloudflare.com/ajax/libs/pdf.js/2.16.105/pdf.min.js](https://cdnjs.cloudflare.com/ajax/libs/pdf.js/2.16.105/pdf.min.js)"></script>
                <style>
                    body {{
                        margin: 0;
                        padding: 0;
                        background: #F1F5F9;
                        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                    }}
                    #viewer_wrapper {{
                        display: flex;
                        flex-direction: column;
                        width: 100%;
                        height: 850px;
                        background: #1E293B;
                        border-radius: 10px;
                        overflow: hidden;
                        border: 1px solid #CBD5E1;
                    }}
                    #viewer_wrapper:fullscreen {{
                        width: 100vw !important;
                        height: 100vh !important;
                        border-radius: 0 !important;
                    }}
                    #toolbar {{
                        display: flex;
                        align-items: center;
                        justify-content: space-between;
                        background: #0A192F;
                        color: #FFFFFF;
                        padding: 10px 18px;
                        user-select: none;
                        flex-shrink: 0;
                    }}
                    .btn-group {{
                        display: flex;
                        gap: 8px;
                        align-items: center;
                    }}
                    .tool-btn {{
                        background: #1B263B;
                        color: #FFFFFF;
                        border: 1px solid #334155;
                        padding: 6px 12px;
                        border-radius: 6px;
                        cursor: pointer;
                        font-weight: 600;
                        font-size: 0.84rem;
                        transition: all 0.2s;
                        display: inline-flex;
                        align-items: center;
                        gap: 4px;
                    }}
                    .tool-btn:hover {{
                        background: #F26419;
                        border-color: #F26419;
                    }}
                    #page_info, #zoom_info {{
                        font-size: 0.86rem;
                        font-weight: 600;
                        color: #E2E8F0;
                    }}
                    #pdf_container {{
                        flex: 1;
                        width: 100%;
                        overflow: auto;
                        display: flex;
                        justify-content: center;
                        align-items: flex-start;
                        background: #334155;
                        padding: 24px 0;
                    }}
                    canvas {{
                        box-shadow: 0 10px 30px rgba(0,0,0,0.45);
                        border-radius: 4px;
                        background: #FFFFFF;
                        margin: 0 auto;
                        display: block;
                    }}
                </style>
            </head>
            <body>
                <div id="viewer_wrapper">
                    <div id="toolbar">
                        <div class="btn-group">
                            <button class="tool-btn" id="prev_page">◀ Anterior</button>
                            <span id="page_info">Página <span id="page_num">1</span> de <span id="page_count">-</span></span>
                            <button class="tool-btn" id="next_page">Próxima ▶</button>
                        </div>
                        <div class="btn-group">
                            <button class="tool-btn" id="zoom_out">🔍 -</button>
                            <span id="zoom_info">130%</span>
                            <button class="tool-btn" id="zoom_in">🔍 +</button>
                            <button class="tool-btn" id="btn_fullscreen" style="margin-left: 10px; background: #F26419; border-color: #F26419;">⛶ Ecrã Inteiro</button>
                        </div>
                    </div>
                    <div id="pdf_container">
                        <canvas id="pdf_canvas"></canvas>
                    </div>
                </div>

                <script>
                    const pdfData = atob("{b64_conteudo}");
                    pdfjsLib.GlobalWorkerOptions.workerSrc = '[https://cdnjs.cloudflare.com/ajax/libs/pdf.js/2.16.105/pdf.worker.min.js](https://cdnjs.cloudflare.com/ajax/libs/pdf.js/2.16.105/pdf.worker.min.js)';

                    let pdfDoc = null,
                        pageNum = 1,
                        scale = 1.30,
                        currentRenderTask = null,
                        canvas = document.getElementById('pdf_canvas'),
                        ctx = canvas.getContext('2d');

                    function renderPage(num) {{
                        if (currentRenderTask) {{
                            currentRenderTask.cancel();
                        }}

                        pdfDoc.getPage(num).then(function(page) {{
                            let viewport = page.getViewport({{scale: scale}});
                            canvas.height = viewport.height;
                            canvas.width = viewport.width;

                            let renderContext = {{
                                canvasContext: ctx,
                                viewport: viewport
                            }};
                            
                            currentRenderTask = page.render(renderContext);
                            currentRenderTask.promise.then(function() {{
                                currentRenderTask = null;
                            }}).catch(function(err) {{
                                if (err && err.name !== 'RenderingCancelledException') {{
                                    console.error("Erro na renderização:", err);
                                }}
                            }});
                        }});

                        document.getElementById('page_num').textContent = num;
                        document.getElementById('zoom_info').textContent = Math.round(scale * 100) + '%';
                    }}

                    document.getElementById('prev_page').addEventListener('click', function() {{
                        if (pageNum <= 1) return;
                        pageNum--;
                        renderPage(pageNum);
                    }});

                    document.getElementById('next_page').addEventListener('click', function() {{
                        if (pageNum >= pdfDoc.numPages) return;
                        pageNum++;
                        renderPage(pageNum);
                    }});

                    document.getElementById('zoom_in').addEventListener('click', function() {{
                        if (scale >= 3.0) return;
                        scale = parseFloat((scale + 0.20).toFixed(2));
                        renderPage(pageNum);
                    }});

                    document.getElementById('zoom_out').addEventListener('click', function() {{
                        if (scale <= 0.60) return;
                        scale = parseFloat((scale - 0.20).toFixed(2));
                        renderPage(pageNum);
                    }});

                    const wrapper = document.getElementById('viewer_wrapper');
                    document.getElementById('btn_fullscreen').addEventListener('click', function() {{
                        if (!document.fullscreenElement) {{
                            wrapper.requestFullscreen().catch(err => {{
                                alert("Não foi possível ativar o modo ecrã inteiro: " + err.message);
                            }});
                        }} else {{
                            document.exitFullscreen();
                        }}
                    }});

                    let loadingTask = pdfjsLib.getDocument({{data: pdfData}});
                    loadingTask.promise.then(function(pdfDoc_) {{
                        pdfDoc = pdfDoc_;
                        document.getElementById('page_count').textContent = pdfDoc.numPages;
                        renderPage(pageNum);
                    }}).catch(function(error) {{
                        console.error('Erro ao processar PDF:', error);
                    }});
                </script>
            </body>
            </html>
            """
            st.components.v1.html(html_pdfjs, height=870)
        else:
            st.info(f"O ficheiro '{nome_arquivo}' não está em formato PDF direto para visualização embutida. Utilize o botão acima para descarregar.")

# -------------------------------------------------------------
# CONTEÚDO: VISÃO GERAL (DASHBOARD)
# -------------------------------------------------------------
if menu_selecionado == "Visão Geral":
    if not avaliacoes:
        st.info("Nenhuma avaliação registrada até o momento. O consultor está preparando seus dados.")
    else:
        ult_av = avaliacoes[-1]
        
        # 1. CARDS KPIS
        kpi1, kpi2, kpi3, kpi4 = st.columns(4)
        with kpi1:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-title">⏱️ Índice Médio Global</div>
                    <div class="metric-value">{ult_av['media_global']} pts</div>
                    <div class="metric-sub">/ 40 pts (Escala Succar)</div>
                </div>
            """, unsafe_allow_html=True)
        with kpi2:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-title">📚 Nível Predominante</div>
                    <div class="metric-value">{ult_av['nivel']}</div>
                    <div class="metric-sub">Estágio de Maturidade BIM</div>
                </div>
            """, unsafe_allow_html=True)
        with kpi3:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-title">🔄 Último Ciclo</div>
                    <div class="metric-value">{ult_av['ciclo']}</div>
                    <div class="metric-sub">Avaliação mais recente</div>
                </div>
            """, unsafe_allow_html=True)
        with kpi4:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-title">📋 Total de Revisões</div>
                    <div class="metric-value">{len(avaliacoes)} ciclos</div>
                    <div class="metric-sub">Histórico acumulado</div>
                </div>
            """, unsafe_allow_html=True)
                
        st.markdown("<div style='margin-top: 25px;'></div>", unsafe_allow_html=True)
        
        # 2. GRÁFICOS ANALÍTICOS (LARANJA INDUSTRIAL #F26419 + EIXOS NÍTIDOS)
        g1, g2 = st.columns(2)
        
        with g1:
            st.markdown("""
                <div style="margin-bottom: 8px;">
                    <h3 style="font-size: 1.2rem; font-weight: 800; color: #0A192F; margin: 0;">Equilíbrio de Competências (Radar)</h3>
                </div>
            """, unsafe_allow_html=True)
            
            categorias = ['Software', 'Hardware', 'Rede', 'Recursos', 'Fluxo', 'Produtos', 'Políticas']
            valores_atuais = [
                ult_av.get('software', 0), ult_av.get('hardware', 0), ult_av.get('rede', 0),
                ult_av.get('recursos', 0), ult_av.get('fluxo', 0), ult_av.get('produtos', 0), ult_av.get('politicas', 0)
            ]
            
            fig_radar = go.Figure()
            fig_radar.add_trace(go.Scatterpolar(
                r=valores_atuais,
                theta=categorias,
                fill='toself',
                fillcolor='rgba(242, 100, 25, 0.18)',
                name=ult_av['ciclo'],
                line=dict(color='#F26419', width=3),
                marker=dict(size=7, color='#F26419', line=dict(color='#FFFFFF', width=1.5))
            ))
            
            if len(avaliacoes) > 1:
                penult_av = avaliacoes[-2]
                valores_ant = [
                    penult_av.get('software', 0), penult_av.get('hardware', 0), penult_av.get('rede', 0),
                    penult_av.get('recursos', 0), penult_av.get('fluxo', 0), penult_av.get('produtos', 0), penult_av.get('politicas', 0)
                ]
                fig_radar.add_trace(go.Scatterpolar(
                    r=valores_ant,
                    theta=categorias,
                    name=penult_av['ciclo'],
                    line=dict(color='#0A192F', dash='dash', width=2),
                    marker=dict(size=5, color='#0A192F')
                ))
            
            fig_radar.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True, 
                        range=[0, 40],
                        gridcolor='#CBD5E1',
                        linecolor='#94A3B8',
                        tickfont=dict(size=9, color='#64748B', family='Arial, sans-serif')
                    ),
                    angularaxis=dict(
                        gridcolor='#CBD5E1',
                        linecolor='#94A3B8',
                        tickfont=dict(size=11, color='#0A192F', family='Arial, sans-serif', weight='bold')
                    )
                ),
                showlegend=True,
                legend=dict(font=dict(color='#0A192F', family='Arial, sans-serif')),
                margin=dict(l=40, r=40, t=30, b=30),
                height=350,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)'
            )
            st.plotly_chart(fig_radar, use_container_width=True)
            
        with g2:
            st.markdown("""
                <div style="margin-bottom: 8px;">
                    <h3 style="font-size: 1.2rem; font-weight: 800; color: #0A192F; margin: 0;">Evolução Histórica da Maturidade</h3>
                </div>
            """, unsafe_allow_html=True)
            
            df_hist = pd.DataFrame(avaliacoes)
            fig_line = go.Figure()
            fig_line.add_trace(go.Scatter(
                x=df_hist['ciclo'],
                y=df_hist['media_global'],
                mode='lines+markers+text',
                text=[f"{v} pts" for v in df_hist['media_global']],
                textposition="top center",
                textfont=dict(color='#0A192F', size=11, family='Arial, sans-serif', weight='bold'),
                line=dict(color='#F26419', width=3.5),
                marker=dict(size=9, color='#F26419', line=dict(color='#0A192F', width=2))
            ))
            fig_line.update_layout(
                yaxis=dict(
                    range=[0, 42], 
                    title=dict(text="Pontuação Média", font=dict(color='#0A192F', size=11, weight='bold')),
                    gridcolor='#CBD5E1',
                    linecolor='#94A3B8',
                    tickfont=dict(color='#475569', size=10)
                ),
                xaxis=dict(
                    title=dict(text="Ciclos de Auditoria", font=dict(color='#0A192F', size=11, weight='bold')),
                    gridcolor='#CBD5E1',
                    linecolor='#94A3B8',
                    tickfont=dict(color='#0A192F', size=10, weight='bold')
                ),
                height=350,
                margin=dict(l=40, r=40, t=30, b=30),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)'
            )
            st.plotly_chart(fig_line, use_container_width=True)

        # 3. IDENTIDADE ESTRATÉGICA CORPORATIVA COM SUB-ABAS (ATUAL VS ESTADO PROPOSTO)
        st.markdown("<div style='margin-top: 35px;'></div>", unsafe_allow_html=True)
        st.markdown("""
            <div style="margin-bottom: 12px;">
                <h3 style="font-size: 1.25rem; font-weight: 800; color: #0A192F; margin: 0;">🎯 Identidade Estratégica Corporativa</h3>
                <p style="font-size: 0.88rem; color: #475569; margin: 2px 0 0 0; font-weight: 500;">Diretrizes fundamentais para orientar a transformação digital e os padrões de entrega</p>
            </div>
        """, unsafe_allow_html=True)

        subtab_atual, subtab_sugestao = st.tabs(["🏛️ Estado Atual da Empresa", "💡 Estado Proposto"])

        with subtab_atual:
            missao_atual_txt = identidade_atual_emp.get(
                "missao", 
                "Oferecer Conceito e Eficiência na Execução e Gestão de Projetos, Planejamento e Acompanhamento de Empreendimentos. Ser referência em entregas nos prazos estabelecidos e de acordo com melhores técnicas aplicáveis."
            ).replace('\n', '<br>')
            visao_atual_txt = identidade_atual_emp.get(
                "visao", 
                "Buscar garantir que o projeto tenha soluções inteligentes, viabilidade na execução e supere as expectativas do cliente."
            ).replace('\n', '<br>')
            valores_atual_txt = identidade_atual_emp.get(
                "valores", 
                "Ter compromisso de buscar soluções que tenham padrão de qualidade, sem esquecermos do melhor custo benefício. A arquitetura e a sustentabilidade se unem. Creditamos os valores considerados pelo cliente."
            ).replace('\n', '<br>')

            col_m1, col_v1, col_val1 = st.columns(3)
            with col_m1:
                st.markdown(f"""
                    <div class="metric-card" style="min-height: 250px; border-top: 4px solid #0A192F;">
                        <div style="font-size: 1.2rem; margin-bottom: 8px;">🎯</div>
                        <div style="font-weight: 800; font-size: 1.05rem; color: #0A192F; margin-bottom: 8px;">Missão</div>
                        <div style="font-size: 0.86rem; color: #1B263B; line-height: 1.6; font-weight: 500;">
                            {missao_atual_txt}
                        </div>
                    </div>
                """, unsafe_allow_html=True)

            with col_v1:
                st.markdown(f"""
                    <div class="metric-card" style="min-height: 250px; border-top: 4px solid #0A192F;">
                        <div style="font-size: 1.2rem; margin-bottom: 8px;">🔭</div>
                        <div style="font-weight: 800; font-size: 1.05rem; color: #0A192F; margin-bottom: 8px;">Visão</div>
                        <div style="font-size: 0.86rem; color: #1B263B; line-height: 1.6; font-weight: 500;">
                            {visao_atual_txt}
                        </div>
                    </div>
                """, unsafe_allow_html=True)

            with col_val1:
                st.markdown(f"""
                    <div class="metric-card" style="min-height: 250px; border-top: 4px solid #0A192F;">
                        <div style="font-size: 1.2rem; margin-bottom: 8px;">💎</div>
                        <div style="font-weight: 800; font-size: 1.05rem; color: #0A192F; margin-bottom: 8px;">Valores</div>
                        <div style="font-size: 0.86rem; color: #1B263B; line-height: 1.6; font-weight: 500;">
                            {valores_atual_txt}
                        </div>
                    </div>
                """, unsafe_allow_html=True)

        with subtab_sugestao:
            missao_sug_txt = identidade_sugestao_emp.get(
                "missao", 
                "Desenvolver projetos integrados e gestão técnica com excelência orientada à metodologia BIM, transformando necessidades espaciais e operacionais em soluções arquitetónicas eficientes, sustentáveis e de alta previsibilidade construtiva."
            ).replace('\n', '<br>')
            visao_sug_txt = identidade_sugestao_emp.get(
                "visao", 
                "Consolidar-se como referência em maturidade digital e processos BIM integrados (ISO 19650), antecipando decisões executivas, otimizando custos e garantindo entregáveis de alto desempenho."
            ).replace('\n', '<br>')
            valores_sug_txt = identidade_sugestao_emp.get(
                "valores", 
                "• Rigor Técnico: Modelação precisa e consistência da informação.<br>• Colaboração Aberta: Integração transparente entre disciplinas e stakeholders.<br>• Inovação Contínua: Adoção prática das melhores diretrizes e normas digitais.<br>• Sustentabilidade: Redução mensurável de retrabalhos via coordenação virtual."
            ).replace('\n', '<br>')

            col_m2, col_v2, col_val2 = st.columns(3)
            with col_m2:
                st.markdown(f"""
                    <div class="metric-card" style="min-height: 250px; border-top: 4px solid #F26419;">
                        <div style="font-size: 1.2rem; margin-bottom: 8px;">💡</div>
                        <div style="font-weight: 800; font-size: 1.05rem; color: #0A192F; margin-bottom: 8px;">Missão</div>
                        <div style="font-size: 0.86rem; color: #1B263B; line-height: 1.6; font-weight: 500;">
                            {missao_sug_txt}
                        </div>
                    </div>
                """, unsafe_allow_html=True)

            with col_v2:
                st.markdown(f"""
                    <div class="metric-card" style="min-height: 250px; border-top: 4px solid #F26419;">
                        <div style="font-size: 1.2rem; margin-bottom: 8px;">🔭</div>
                        <div style="font-weight: 800; font-size: 1.05rem; color: #0A192F; margin-bottom: 8px;">Visão</div>
                        <div style="font-size: 0.86rem; color: #1B263B; line-height: 1.6; font-weight: 500;">
                            {visao_sug_txt}
                        </div>
                    </div>
                """, unsafe_allow_html=True)

            with col_val2:
                st.markdown(f"""
                    <div class="metric-card" style="min-height: 250px; border-top: 4px solid #F26419;">
                        <div style="font-size: 1.2rem; margin-bottom: 8px;">💎</div>
                        <div style="font-weight: 800; font-size: 1.05rem; color: #0A192F; margin-bottom: 8px;">Valores</div>
                        <div style="font-size: 0.86rem; color: #1B263B; line-height: 1.6; font-weight: 500;">
                            {valores_sug_txt}
                        </div>
                    </div>
                """, unsafe_allow_html=True)

        # 4. ANÁLISE SWOT
        st.markdown("<div style='margin-top: 35px;'></div>", unsafe_allow_html=True)
        st.markdown("""
            <div style="margin-bottom: 14px;">
                <h3 style="font-size: 1.25rem; font-weight: 800; color: #0A192F; margin: 0;">📊 Matriz SWOT da Transformação BIM</h3>
                <p style="font-size: 0.88rem; color: #475569; margin: 2px 0 0 0; font-weight: 500;">Mapeamento de forças internas e dinâmica externa de mercado</p>
            </div>
        """, unsafe_allow_html=True)

        forcas_exib = swot_emp.get("forcas", "Em desenvolvimento").replace('\n', '<br>')
        fraquezas_exib = swot_emp.get("fraquezas", "Em desenvolvimento").replace('\n', '<br>')
        oportunidades_exib = swot_emp.get("oportunidades", "Em desenvolvimento").replace('\n', '<br>')
        ameacas_exib = swot_emp.get("ameacas", "Em desenvolvimento").replace('\n', '<br>')

        c_swot1, c_swot2 = st.columns(2)
        with c_swot1:
            st.markdown(f"""
                <div class="swot-card" style="border-left: 4px solid #0A192F; margin-bottom: 12px;">
                    <div class="swot-title">🟢 Forças (Strengths)</div>
                    <div style="font-size: 0.88rem; color: #1B263B; line-height: 1.55; font-weight: 500;">
                        {forcas_exib}
                    </div>
                </div>
                <div class="swot-card" style="border-left: 4px solid #F26419;">
                    <div class="swot-title">🟡 Fraquezas (Weaknesses)</div>
                    <div style="font-size: 0.88rem; color: #1B263B; line-height: 1.55; font-weight: 500;">
                        {fraquezas_exib}
                    </div>
                </div>
            """, unsafe_allow_html=True)

        with c_swot2:
            st.markdown(f"""
                <div class="swot-card" style="border-left: 4px solid #0A192F; margin-bottom: 12px;">
                    <div class="swot-title">🔵 Oportunidades (Opportunities)</div>
                    <div style="font-size: 0.88rem; color: #1B263B; line-height: 1.55; font-weight: 500;">
                        {oportunidades_exib}
                    </div>
                </div>
                <div class="swot-card" style="border-left: 4px solid #F26419;">
                    <div class="swot-title">🔴 Ameaças (Threats)</div>
                    <div style="font-size: 0.88rem; color: #1B263B; line-height: 1.55; font-weight: 500;">
                        {ameacas_exib}
                    </div>
                </div>
            """, unsafe_allow_html=True)

# -------------------------------------------------------------
# CONTEÚDO DAS ABAS DE GOVERNANÇA ISO 19650
# -------------------------------------------------------------
elif menu_selecionado == "PIB":
    renderizar_modulo_documental(
        sigla="PIB",
        nome_completo="Plano de Implementação BIM",
        descricao="Diretriz corporativa estratégica que estabelece o roteiro, metas, papéis e infraestrutura para a adoção da metodologia BIM na organização."
    )

elif menu_selecionado == "BEP":
    renderizar_modulo_documental(
        sigla="BEP",
        nome_completo="BIM Execution Plan (Plano de Execução BIM)",
        descricao="Documento orientador que especifica a operacionalização dos requisitos de modelação, coordenação e entrega de informação pelas equipas envolvidas."
    )

elif menu_selecionado == "MIDP":
    renderizar_modulo_documental(
        sigla="MIDP",
        nome_completo="Master Information Delivery Plan",
        descricao="Plano Diretor de Entrega de Informação que consolida o cronograma das entregas de modelos, desenhos, especificações e relatórios de todas as disciplinas."
    )

elif menu_selecionado == "OIR":
    renderizar_modulo_documental(
        sigla="OIR",
        nome_completo="Organizational Information Requirements",
        descricao="Requisitos de Informação da Organização que decorrem dos objetivos estratégicos corporativos e das metas de gestão a nível empresarial."
    )

elif menu_selecionado == "AIR":
    renderizar_modulo_documental(
        sigla="AIR",
        nome_completo="Asset Information Requirements",
        descricao="Requisitos de Informação do Ativo que estabelecem os dados operacionais e de manutenção necessários para a fase de exploração do edifício (Facility Management)."
    )

elif menu_selecionado == "PIR":
    renderizar_modulo_documental(
        sigla="PIR",
        nome_completo="Project Information Requirements",
        descricao="Requisitos de Informação do Projeto que explicitam as informações críticas necessárias para apoiar decisões estratégicas em cada marco de aprovação do projeto."
    )

elif menu_selecionado == "EIR":
    renderizar_modulo_documental(
        sigla="EIR",
        nome_completo="Exchange Information Requirements",
        descricao="Caderno de encargos e requisitos de contratação BIM que define formalmente o que, quando e em que formato cada disciplina deve entregar os seus dados."
    )

# -------------------------------------------------------------
# CONTEÚDO: ENTREGÁVEIS (CENTRAL GERAL DE DOWNLOADS POR ÚLTIMO)
# -------------------------------------------------------------
elif menu_selecionado == "Entregáveis":
    total_docs = len(documentos)
    txt_docs = "documento disponível" if total_docs == 1 else "documentos disponíveis"
    
    st.markdown(f"""
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
            <div>
                <h2 style="font-size: 1.5rem; font-weight: 900; color: #0A192F; margin: 0;">📁 Central de Entregáveis</h2>
                <p style="font-size: 0.88rem; color: #475569; margin: 4px 0 0 0; font-weight: 500;">Repositório completo de documentos técnicos, relatórios e planos de implementação</p>
            </div>
            <div style="font-size: 0.84rem; color: #0A192F; background: #E2E8F0; padding: 6px 14px; border-radius: 20px; font-weight: 700;">
                📄 {total_docs} {txt_docs}
            </div>
        </div>
    """, unsafe_allow_html=True)

    categorias_disponiveis = ["Todos", "PIB", "BEP", "MIDP", "OIR", "AIR", "PIR", "EIR", "Geral"]
    filtro_cat = st.radio(
        "Filtrar por Categoria",
        categorias_disponiveis,
        horizontal=True,
        label_visibility="collapsed"
    )

    docs_filtrados = documentos
    if filtro_cat != "Todos":
        docs_filtrados = [d for d in documentos if d.get("categoria") == filtro_cat]

    if not docs_filtrados:
        st.info("Nenhum entregável disponível para a categoria selecionada.")
    else:
        st.markdown("<div style='margin-top: 15px;'></div>", unsafe_allow_html=True)
        for doc in docs_filtrados:
            col_d1, col_d2 = st.columns([3.8, 1.2])
            with col_d1:
                t_doc = doc.get('titulo', 'Documento')
                s_doc = doc.get('subtitulo', doc.get('nome_arquivo', ''))
                cat_doc = doc.get('categoria', 'Geral')
                dt_doc = doc.get('data_envio', '-')
                status_b = get_status_badge(doc.get("status", "Published"))
                
                st.markdown(f"""
                    <div style="padding: 8px 0;">
                        <div style="font-weight: 800; font-size: 1rem; color: #0A192F;">📄 {t_doc}</div>
                        <div style="font-size: 0.85rem; color: #475569; margin-top: 3px;">{s_doc}</div>
                        <div style="font-size: 0.78rem; color: #64748B; margin-top: 6px; display: flex; align-items: center; gap: 8px;">
                            <span style="background: #0A192F; color: #FFFFFF !important; padding: 2px 8px; border-radius: 4px; font-weight: 700;">{cat_doc}</span>
                            {status_b}
                            <span>• Disponibilizado em: {dt_doc}</span>
                        </div>
                    </div>
                """, unsafe_allow_html=True)
            with col_d2:
                st.write("")
                bytes_bin = base64.b64decode(doc['conteudo_b64'])
                st.download_button(
                    label="⬇️ Baixar documento",
                    data=bytes_bin,
                    file_name=doc.get('nome_arquivo', 'documento.pdf'),
                    use_container_width=True,
                    key=f"dl_entregaveis_{doc.get('titulo', '')}_{doc.get('nome_arquivo', '')}"
                )
            st.markdown("<div style='border-bottom: 1px solid #E2E8F0; margin-bottom: 10px;'></div>", unsafe_allow_html=True)
