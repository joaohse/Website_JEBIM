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
    page_title="PGBIM | Sua Plataforma de Gestão BIM",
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
            repo.update_file(DATA_FILE_PATH, "Atualização via Plataforma PGBIM", conteudo_str, sha)
        else:
            conteudo_atual = repo.get_contents(DATA_FILE_PATH)
            repo.update_file(DATA_FILE_PATH, "Atualização via Plataforma PGBIM", conteudo_str, conteudo_atual.sha)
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

# Carrega logo.png (João Esteves) e logopg.png (PGBIM)
b64_logo = get_base64_file("logo.png")
b64_logopg = get_base64_file("logopg.png")

# -------------------------------------------------------------
# TELA DE LOGIN COM BACKGROUND EM VÍDEO
# -------------------------------------------------------------
if not st.session_state["usuario_logado"]:
    b64_video = get_base64_file("124333-730771399_medium.mp4")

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

    # Logos alinhados no topo: João Esteves (esquerda) | PGBIM (direita)
    col_logo_esq, col_espaco, col_logo_dir = st.columns([1.2, 3.6, 1.2])
    with col_logo_esq:
        if b64_logo:
            st.markdown(
                f"""
                <div style="margin-top: 10px; margin-left: 10px; width: 140px;">
                    <img src="data:image/png;base64,{b64_logo}" style="width: 100%; height: auto; display: block; filter: invert(1) brightness(1.2);">
                </div>
                """,
                unsafe_allow_html=True
            )
    with col_logo_dir:
        if b64_logopg:
            st.markdown(
                f"""
                <div style="margin-top: 10px; margin-right: 10px; width: 140px; margin-left: auto;">
                    <img src="data:image/png;base64,{b64_logopg}" style="width: 100%; height: auto; display: block; filter: invert(1) brightness(1.2);">
                </div>
                """,
                unsafe_allow_html=True
            )

    # Título centralizado e enquadrado exatamente na largura do subtítulo
    st.markdown(
        """
        <div style="display: flex; justify-content: center; width: 100%; margin-top: 35px; margin-bottom: 25px;">
            <div style="display: inline-flex; flex-direction: column; align-items: stretch;">
                <div style="
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                    font-size: 5.15rem;
                    font-weight: 800;
                    line-height: 0.95;
                    margin: 0 0 8px 0 !important;
                    padding: 0 !important;
                    color: #ffffff;
                    text-shadow: 0 2px 10px rgba(0,0,0,0.6);
                    width: 100%;
                ">
                    <span>P</span><span>G</span><span>B</span><span>I</span><span>M</span>
                </div>
                <p style="
                    color: #cbd5e1;
                    font-size: 1.15rem;
                    font-weight: 500;
                    margin: 0 !important;
                    padding: 0 !important;
                    white-space: nowrap;
                    text-align: center;
                    text-shadow: 0 2px 6px rgba(0,0,0,0.6);
                ">Sua Plataforma de Gestão BIM</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    c1, c2, c3 = st.columns([1, 1.15, 1])
    with c2:
        with st.form("form_login"):
            usuario = st.text_input("Código de Acesso / Usuário")
            senha = st.text_input("Senha", type="password")
            btn_entrar = st.form_submit_button("Entrar no PGBIM", use_container_width=True)
            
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
    if b64_logopg:
        st.sidebar.markdown(
            f"""
            <div style="text-align: center; padding: 8px 0 16px 0;">
                <img src="data:image/png;base64,{b64_logopg}" style="max-width: 170px; width: 100%; height: auto; filter: invert(1) brightness(1.2);">
            </div>
            """,
            unsafe_allow_html=True
        )
    st.sidebar.markdown("**Administrador Conectado**")
    if st.sidebar.button("Terminar Sessão", use_container_width=True):
        logout()

    st.title("Painel de Gestão & Diagnóstico BIM — PGBIM (Admin)")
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
# ÁREA DO CLIENTE (PLATAFORMA PGBIM - 5 MÓDULOS)
# -------------------------------------------------------------
empresa_id = st.session_state["usuario_logado"]
empresa_dados = DADOS.get("empresas", {}).get(empresa_id, {})
nome_empresa = empresa_dados.get("nome", empresa_id)
avaliacoes = empresa_dados.get("avaliacoes", [])
documentos = empresa_dados.get("documentos", [])

if b64_logopg:
    st.sidebar.markdown(
        f"""
        <div style="text-align: center; padding: 10px 0 18px 0; border-bottom: 1px solid rgba(255,255,255,0.1); margin-bottom: 16px;">
            <img src="data:image/png;base64,{b64_logopg}" style="max-width: 175px; width: 100%; height: auto; filter: invert(1) brightness(1.2);">
        </div>
        """,
        unsafe_allow_html=True
    )
else:
    st.sidebar.markdown(
        """
        <div style="text-align: center; padding: 10px 0 16px 0; border-bottom: 1px solid rgba(255,255,255,0.1); margin-bottom: 16px;">
            <div style="font-size: 1.8rem; font-weight: 900; color: #FFFFFF; letter-spacing: 0.08em;">PGBIM</div>
            <div style="font-size: 0.62rem; color: #94A3B8; letter-spacing: 0.06em;">SUA PLATAFORMA DE GESTÃO BIM</div>
        </div>
        """,
        unsafe_allow_html=True
    )

st.sidebar.markdown(f"**Empresa:** {nome_empresa}")
menu = st.sidebar.radio(
    "Módulos PGBIM",
    [
        "📊 1. Diagnóstico & Documentação",
        "🧱 2. Templates & Bibliotecas",
        "🎓 3. Treinamento & Capacitação",
        "🚀 4. Projeto Piloto",
        "📈 5. Monitoramento & KPIs"
    ]
)
st.sidebar.markdown("---")
if st.sidebar.button("Terminar Sessão", use_container_width=True):
    logout()

# -------------------------------------------------------------
# MÓDULO 1: DIAGNÓSTICO & DOCUMENTAÇÃO
# -------------------------------------------------------------
if menu == "📊 1. Diagnóstico & Documentação":
    st.title(f"PGBIM — {nome_empresa}")
    tab_dash, tab_swot, tab_docs = st.tabs([
        "📊 Dashboard & Maturidade",
        "🎯 Identidade & SWOT",
        "📁 Documentos (CDE)"
    ])

    with tab_dash:
        if not avaliacoes:
            st.info("Ainda não há avaliações de maturidade BIM registradas para esta empresa.")
        else:
            ultima = avaliacoes[-1]
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-title">MÉDIA GLOBAL</div>
                        <div class="metric-value">{ultima.get('media_global', 0)} / 40</div>
                        <div class="metric-sub">Ciclo: {ultima.get('ciclo', '-')}</div>
                    </div>
                """, unsafe_allow_html=True)
            with c2:
                st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-title">NÍVEL DE MATURIDADE</div>
                        <div class="metric-value" style="font-size: 1.35rem;">{ultima.get('nivel', '-')}</div>
                        <div class="metric-sub">Matriz Succar</div>
                    </div>
                """, unsafe_allow_html=True)
            with c3:
                st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-title">CICLOS AVALIADOS</div>
                        <div class="metric-value">{len(avaliacoes)}</div>
                        <div class="metric-sub">Último: {ultima.get('data', '-')}</div>
                    </div>
                """, unsafe_allow_html=True)
            with c4:
                st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-title">DOCUMENTOS CDE</div>
                        <div class="metric-value">{len(documentos)}</div>
                        <div class="metric-sub">Repositório ISO 19650</div>
                    </div>
                """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            categorias = [
                "Software", "Hardware", "Rede / Infra",
                "Recursos", "Fluxo", "Produtos",
                "Políticas", "Modelagem", "Colaboração", "Integração"
            ]
            valores = [
                ultima.get("software", 0), ultima.get("hardware", 0), ultima.get("rede", 0),
                ultima.get("recursos", 0), ultima.get("fluxo", 0), ultima.get("produtos", 0),
                ultima.get("politicas", 0), ultima.get("estagio_modelagem", 0),
                ultima.get("estagio_colaboracao", 0), ultima.get("estagio_integracao", 0)
            ]

            fig = go.Figure()
            fig.add_trace(go.Scatterpolar(
                r=valores + [valores[0]],
                theta=categorias + [categorias[0]],
                fill='toself',
                name=ultima.get("ciclo", "Atual"),
                line=dict(color='#F26419', width=3),
                fillcolor='rgba(242, 100, 25, 0.2)'
            ))
            fig.update_layout(
                polar=dict(radialaxis=dict(visible=True, range=[0, 40])),
                showlegend=True,
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                margin=dict(l=40, r=40, t=40, b=40),
                height=430
            )
            st.plotly_chart(fig, use_container_width=True)

    with tab_swot:
        st.subheader("Identidade Estratégica & Análise SWOT")
        id_atual = empresa_dados.get("identidade_atual", {})
        id_sug = empresa_dados.get("identidade_sugestao", {})
        swot = empresa_dados.get("swot", {})

        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("#### 🏛️ Estado Atual")
            st.markdown(f"**Missão:** {id_atual.get('missao', 'Não definida.')}")
            st.markdown(f"**Visão:** {id_atual.get('visao', 'Não definida.')}")
            st.markdown(f"**Valores:**\n\n{id_atual.get('valores', 'Não definidos.')}")
        with col_b:
            st.markdown("#### 💡 Estado Proposto (BIM)")
            st.markdown(f"**Missão:** {id_sug.get('missao', 'Não definida.')}")
            st.markdown(f"**Visão:** {id_sug.get('visao', 'Não definida.')}")
            st.markdown(f"**Valores:**\n\n{id_sug.get('valores', 'Não definidos.')}")

        st.markdown("---")
        st.markdown("#### 📊 Matriz SWOT")
        sc1, sc2 = st.columns(2)
        with sc1:
            st.markdown(f'<div class="swot-card"><div class="swot-title">🟢 Forças</div>{swot.get("forcas", "-").replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown(f'<div class="swot-card"><div class="swot-title">🟡 Fraquezas</div>{swot.get("fraquezas", "-").replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)
        with sc2:
            st.markdown(f'<div class="swot-card"><div class="swot-title">🔵 Oportunidades</div>{swot.get("oportunidades", "-").replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown(f'<div class="swot-card"><div class="swot-title">🔴 Ameaças</div>{swot.get("ameacas", "-").replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)

    with tab_docs:
        st.subheader("Repositório de Documentos (CDE / ISO 19650)")
        if not documentos:
            st.info("Nenhum documento disponível até o momento.")
        else:
            for idx, doc in enumerate(documentos):
                st.markdown(
                    f"""
                    <div class="doc-box">
                        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
                            <strong style="font-size:1.05rem;">📄 {doc.get('titulo', 'Documento')}</strong>
                            {get_status_badge(doc.get('status', 'Published'))}
                        </div>
                        <div style="color:#475569; font-size:0.9rem; margin-top:6px;">{doc.get('subtitulo', '')}</div>
                        <div style="color:#64748B; font-size:0.8rem; margin-top:8px;">
                            Categoria: <strong>{doc.get('categoria', 'Geral')}</strong> | Arquivo: <code>{doc.get('nome_arquivo', '')}</code> | Enviado em: {doc.get('data_envio', '-')}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                conteudo_b64 = doc.get("conteudo_b64", "")
                if conteudo_b64:
                    st.download_button(
                        label=f"⬇️ Baixar {doc.get('nome_arquivo', 'arquivo')}",
                        data=base64.b64decode(conteudo_b64),
                        file_name=doc.get("nome_arquivo", "documento.pdf"),
                        key=f"dl_doc_{idx}"
                    )

# -------------------------------------------------------------
# MÓDULO 2: TEMPLATES & BIBLIOTECAS
# -------------------------------------------------------------
elif menu == "🧱 2. Templates & Bibliotecas":
    st.title("Módulo 2 — Templates & Bibliotecas")
    st.caption(f"Ativos padronizados e modelos de referência para **{nome_empresa}**")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("""
            <div class="metric-card">
                <div class="metric-title">TEMPLATES REVIT / CAD</div>
                <div class="metric-value">Em breve</div>
                <div class="metric-sub">Arquitetura, Estrutura e MEP</div>
            </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown("""
            <div class="metric-card">
                <div class="metric-title">FAMÍLIAS PARAMÉTRICAS</div>
                <div class="metric-value">Em breve</div>
                <div class="metric-sub">Biblioteca padronizada por disciplina</div>
            </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown("""
            <div class="metric-card">
                <div class="metric-title">CHECKLISTS & PADRÕES</div>
                <div class="metric-value">Em breve</div>
                <div class="metric-sub">Nomenclatura ISO 19650 e BEP</div>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.info("Este módulo concentrará os templates homologados, famílias paramétricas, mapas de nomenclatura e checklists de qualidade da sua equipe.")

# -------------------------------------------------------------
# MÓDULO 3: TREINAMENTO & CAPACITAÇÃO
# -------------------------------------------------------------
elif menu == "🎓 3. Treinamento & Capacitação":
    st.title("Módulo 3 — Treinamento & Capacitação")
    st.caption(f"Trilhas de capacitação por perfil para **{nome_empresa}**")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("""
            <div class="metric-card">
                <div class="metric-title">GESTÃO & COORDENAÇÃO</div>
                <div class="metric-value">0%</div>
                <div class="metric-sub">Trilha para líderes e diretores</div>
            </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown("""
            <div class="metric-card">
                <div class="metric-title">PRODUÇÃO & MODELAGEM</div>
                <div class="metric-value">0%</div>
                <div class="metric-sub">Trilha prática para projetistas</div>
            </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown("""
            <div class="metric-card">
                <div class="metric-title">OBRA & SUPRIMENTOS</div>
                <div class="metric-value">0%</div>
                <div class="metric-sub">Visualização IFC e quantitativos</div>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.info("Aqui ficarão disponíveis as trilhas de aprendizagem, vídeos gravados, guias rápidos e controle de conclusão por colaborador.")

# -------------------------------------------------------------
# MÓDULO 4: PROJETO PILOTO
# -------------------------------------------------------------
elif menu == "🚀 4. Projeto Piloto":
    st.title("Módulo 4 — Projeto Piloto")
    st.caption(f"Execução assistida e validação dos fluxos BIM em **{nome_empresa}**")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("""
            <div class="metric-card">
                <div class="metric-title">STATUS DO PILOTO</div>
                <div class="metric-value" style="font-size: 1.35rem;">Planejamento</div>
                <div class="metric-sub">Definição de escopo e metas</div>
            </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown("""
            <div class="metric-card">
                <div class="metric-title">MARCOS CONCLUÍDOS</div>
                <div class="metric-value">0 / 5</div>
                <div class="metric-sub">Kickoff ao Handover</div>
            </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown("""
            <div class="metric-card">
                <div class="metric-title">PENDÊNCIAS ABERTAS</div>
                <div class="metric-value">0</div>
                <div class="metric-sub">Compatibilização & BEP</div>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.info("Este módulo permitirá acompanhar as etapas do projeto piloto (Kickoff, Modelagem, Coordenação, Compatibilização e Validação Final).")

# -------------------------------------------------------------
# MÓDULO 5: MONITORAMENTO & KPIS
# -------------------------------------------------------------
elif menu == "📈 5. Monitoramento & KPIs":
    st.title("Módulo 5 — Monitoramento & KPIs")
    st.caption(f"Acompanhamento contínuo de evolução e conformidade em **{nome_empresa}**")

    if len(avaliacoes) >= 2:
        df_av = pd.DataFrame(avaliacoes)
        fig_evo = go.Figure()
        fig_evo.add_trace(go.Scatter(
            x=df_av["ciclo"],
            y=df_av["media_global"],
            mode="lines+markers",
            name="Média Global",
            line=dict(color="#F26419", width=3),
            marker=dict(size=10)
        ))
        fig_evo.update_layout(
            title="Evolução da Maturidade BIM por Ciclo",
            yaxis=dict(range=[0, 40], title="Pontuação (0–40)"),
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            height=380
        )
        st.plotly_chart(fig_evo, use_container_width=True)
    else:
        st.info(f"Atualmente há **{len(avaliacoes)}** ciclo(s) avaliado(s). Assim que o segundo ciclo for registrado no painel Admin, o gráfico de evolução comparativa será exibido automaticamente aqui.")
