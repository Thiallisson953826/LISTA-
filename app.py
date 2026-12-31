import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Compras de Supermercado",
    page_icon="🛒",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Estilo responsivo: prioridade para telas de celular
st.markdown("""
<style>
    .stApp { background: #f5f7fb; }
    .block-container { max-width: 850px; padding-top: 1.2rem; padding-bottom: 2rem; }
    h1, h2, h3 { color: #172033; }
    div[data-testid="stMetric"] {
        background: #ffffff; border: 1px solid #e5e9f0;
        padding: 14px; border-radius: 14px;
    }
    div.stButton > button, div.stFormSubmitButton > button {
        min-height: 46px; border-radius: 10px; font-weight: 600; width: 100%;
    }
    div[data-testid="stNumberInput"] input, div[data-testid="stTextInput"] input {
        min-height: 44px;
    }
    @media (max-width: 600px) {
        .block-container { padding-left: 0.8rem; padding-right: 0.8rem; }
        h1 { font-size: 1.65rem; }
    }
</style>
""", unsafe_allow_html=True)

if "itens" not in st.session_state:
    st.session_state.itens = []
if "editando" not in st.session_state:
    st.session_state.editando = None

def moeda(valor):
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

st.title("🛒 Compras de Supermercado")
st.caption("Adicione os produtos e acompanhe o total da compra.")

st.subheader("Adicionar mercadoria")

with st.form("form_produto", clear_on_submit=True):
    nome = st.text_input("Nome da mercadoria", placeholder="Ex.: Leite")
    col1, col2 = st.columns(2)
    with col1:
        valor = st.number_input("Valor da unidade (R$)", min_value=0.0, value=0.0, step=0.50, format="%.2f")
    with col2:
        quantidade = st.number_input("Quantidade", min_value=1, value=1, step=1)
    adicionar = st.form_submit_button("➕ Adicionar mercadoria", type="primary", use_container_width=True)

    if adicionar:
        if not nome.strip():
            st.error("Informe o nome da mercadoria.")
        elif valor <= 0:
            st.error("Informe um valor unitário maior que zero.")
        else:
            st.session_state.itens.append({
                "nome": nome.strip(),
                "valor": float(valor),
                "quantidade": int(quantidade),
            })
            st.session_state.editando = None
            st.rerun()

st.divider()
st.subheader("Lista de compras")

if not st.session_state.itens:
    st.info("Sua lista está vazia. Adicione a primeira mercadoria acima.")
else:
    linhas = []
    total_geral = 0.0
    for item in st.session_state.itens:
        subtotal = item["valor"] * item["quantidade"]
        total_geral += subtotal
        linhas.append({
            "Mercadoria": item["nome"],
            "Valor unitário": moeda(item["valor"]),
            "Quantidade": item["quantidade"],
            "Total": moeda(subtotal),
        })

    # Tabela visual com os mesmos campos solicitados
    df = pd.DataFrame(linhas)
    st.dataframe(df, hide_index=True, use_container_width=True)

    st.markdown("### Total da compra")
    st.markdown(
        f"<div style='background:#ffffff;border:1px solid #dfe5ee;"
        f"border-radius:14px;padding:18px 20px;font-size:1.7rem;"
        f"font-weight:800;color:#16803c;text-align:right;'>{moeda(total_geral)}</div>",
        unsafe_allow_html=True,
    )

    st.divider()
    st.subheader("Gerenciar mercadorias")
    for i, item in enumerate(st.session_state.itens):
        subtotal = item["valor"] * item["quantidade"]
        with st.container(border=True):
            c1, c2 = st.columns([3, 2])
            with c1:
                st.markdown(f"**{item['nome']}**")
                st.caption(f"{moeda(item['valor'])} × {item['quantidade']} = **{moeda(subtotal)}**")
            with c2:
                b1, b2 = st.columns(2)
                with b1:
                    if st.button("✏️ Editar", key=f"editar_{i}", use_container_width=True):
                        st.session_state.editando = i
                        st.rerun()
                with b2:
                    if st.button("🗑️ Excluir", key=f"excluir_{i}", use_container_width=True):
                        st.session_state.itens.pop(i)
                        st.session_state.editando = None
                        st.rerun()

    if st.session_state.editando is not None:
        i = st.session_state.editando
        if i < len(st.session_state.itens):
            item = st.session_state.itens[i]
            st.divider()
            st.subheader("Editar mercadoria")
            with st.form("editar_produto"):
                novo_nome = st.text_input("Nome da mercadoria", value=item["nome"])
                e1, e2 = st.columns(2)
                with e1:
                    novo_valor = st.number_input("Valor da unidade (R$)", min_value=0.0, value=float(item["valor"]), step=0.50, format="%.2f")
                with e2:
                    nova_quantidade = st.number_input("Quantidade", min_value=1, value=int(item["quantidade"]), step=1)
                salvar = st.form_submit_button("Salvar alteração", type="primary", use_container_width=True)
                cancelar = st.form_submit_button("Cancelar", use_container_width=True)
                if salvar:
                    if not novo_nome.strip() or novo_valor <= 0:
                        st.error("Preencha o nome e um valor unitário maior que zero.")
                    else:
                        st.session_state.itens[i] = {
                            "nome": novo_nome.strip(),
                            "valor": float(novo_valor),
                            "quantidade": int(nova_quantidade),
                        }
                        st.session_state.editando = None
                        st.rerun()
                if cancelar:
                    st.session_state.editando = None
                    st.rerun()

    st.divider()
    if st.button("🧹 Limpar lista e começar outra compra", use_container_width=True):
        st.session_state.itens = []
        st.session_state.editando = None
        st.rerun()

st.caption("Observação: nesta versão, a lista fica apenas durante a sessão do aplicativo. Ao encerrar ou reiniciar a sessão, os itens podem ser perdidos.")
