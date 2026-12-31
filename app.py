
import streamlit as st
import pandas as pd
from decimal import Decimal, InvalidOperation

st.set_page_config(
    page_title="Compras de Supermercado",
    page_icon="🛒",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# VISUAL RESPONSIVO PARA CELULAR
st.markdown("""
<style>
.stApp {
    background: #f5f7fb;
}
.block-container {
    max-width: 850px;
    padding-top: 1.2rem;
    padding-bottom: 2rem;
}
h1, h2, h3 {
    color: #172033;
}
div.stButton > button,
div.stFormSubmitButton > button {
    min-height: 46px;
    border-radius: 10px;
    font-weight: 600;
    width: 100%;
}
div[data-testid="stTextInput"] input {
    min-height: 44px;
}
@media(max-width:600px) {
    .block-container {
        padding-left: .8rem;
        padding-right: .8rem;
    }
    h1 {
        font-size: 1.65rem;
    }
}
</style>
""", unsafe_allow_html=True)


# INICIALIZAÇÃO
if "itens" not in st.session_state:
    st.session_state.itens = []

if "editando" not in st.session_state:
    st.session_state.editando = None


# FORMATAÇÃO DE MOEDA
def moeda(valor):
    valor = Decimal(str(valor))
    return (
        f"R$ {valor:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


# CONVERTE VALOR COM VÍRGULA
def ler_valor(texto):

    texto = texto.strip().replace("R$", "").replace(" ", "")

    if not texto:
        return None

    try:
        if "," in texto:
            texto = texto.replace(".", "")
            texto = texto.replace(",", ".")

        return Decimal(texto)

    except InvalidOperation:
        return None


# CONVERTE QUANTIDADE
def ler_quantidade(texto):

    texto = texto.strip()

    if not texto:
        return None

    try:
        quantidade = int(texto)

        if quantidade > 0:
            return quantidade

        return None

    except ValueError:
        return None


# TÍTULO
st.title("🛒 Compras de Supermercado")
st.caption("Controle suas compras e acompanhe o valor total.")


# CADASTRO
st.subheader("Adicionar mercadoria")

with st.form("form_produto", clear_on_submit=True):

    nome = st.text_input(
        "Nome da mercadoria",
        placeholder="Ex.: Leite"
    )

    col1, col2 = st.columns(2)

    with col1:
        valor_texto = st.text_input(
            "Valor da unidade (R$)",
            placeholder="0,00"
        )

    with col2:
        quantidade_texto = st.text_input(
            "Quantidade",
            placeholder="Digite a quantidade"
        )

    adicionar = st.form_submit_button(
        "➕ Adicionar mercadoria",
        type="primary",
        use_container_width=True
    )

    if adicionar:

        valor = ler_valor(valor_texto)
        quantidade = ler_quantidade(quantidade_texto)

        if not nome.strip():
            st.error("Informe o nome da mercadoria.")

        elif valor is None or valor <= 0:
            st.error("Informe um valor válido. Exemplo: 2,59.")

        elif quantidade is None:
            st.error("Informe uma quantidade maior que zero.")

        else:

            st.session_state.itens.append({
                "nome": nome.strip(),
                "valor": valor,
                "quantidade": quantidade
            })

            st.session_state.editando = None
            st.rerun()


st.divider()


# LISTA DE COMPRAS
st.subheader("Lista de compras")

if not st.session_state.itens:

    st.info("Sua lista está vazia. Adicione uma mercadoria.")

else:

    linhas = []
    total_geral = Decimal("0.00")

    for item in st.session_state.itens:

        subtotal = item["valor"] * item["quantidade"]
        total_geral += subtotal

        linhas.append({
            "Mercadoria": item["nome"],
            "Valor unitário": moeda(item["valor"]),
            "Quantidade": item["quantidade"],
            "Total": moeda(subtotal)
        })

    df = pd.DataFrame(linhas)

    st.dataframe(
        df,
        hide_index=True,
        use_container_width=True
    )


    # TOTAL GERAL
    st.markdown("### Total da compra")

    st.markdown(
        f"""
        <div style="
        background:#ffffff;
        border:1px solid #dfe5ee;
        border-radius:14px;
        padding:18px 20px;
        font-size:1.8rem;
        font-weight:800;
        color:#16803c;
        text-align:right;">
        {moeda(total_geral)}
        </div>
        """,
        unsafe_allow_html=True
    )


    # GERENCIAR PRODUTOS
    st.divider()
    st.subheader("Gerenciar mercadorias")

    for i, item in enumerate(st.session_state.itens):

        subtotal = item["valor"] * item["quantidade"]

        with st.container(border=True):

            c1, c2 = st.columns([3, 2])

            with c1:

                st.markdown(f"**{item['nome']}**")

                st.caption(
                    f"{moeda(item['valor'])} × "
                    f"{item['quantidade']} = **{moeda(subtotal)}**"
                )

            with c2:

                b1, b2 = st.columns(2)

                with b1:

                    if st.button(
                        "✏️ Editar",
                        key=f"editar_{i}"
                    ):

                        st.session_state.editando = i
                        st.rerun()

                with b2:

                    if st.button(
                        "🗑️ Excluir",
                        key=f"excluir_{i}"
                    ):

                        st.session_state.itens.pop(i)
                        st.session_state.editando = None
                        st.rerun()


    # EDIÇÃO
    if st.session_state.editando is not None:

        i = st.session_state.editando

        if i < len(st.session_state.itens):

            item = st.session_state.itens[i]

            st.divider()
            st.subheader("Editar mercadoria")

            with st.form("editar_produto"):

                novo_nome = st.text_input(
                    "Nome da mercadoria",
                    value=item["nome"]
                )

                e1, e2 = st.columns(2)

                with e1:

                    novo_valor_texto = st.text_input(
                        "Valor da unidade (R$)",
                        value=f"{item['valor']:.2f}".replace(".", ","),
                        placeholder="0,00"
                    )

                with e2:

                    nova_quantidade_texto = st.text_input(
                        "Quantidade",
                        value=str(item["quantidade"]),
                        placeholder="Digite a quantidade"
                    )

                salvar = st.form_submit_button(
                    "Salvar alteração",
                    type="primary",
                    use_container_width=True
                )

                cancelar = st.form_submit_button(
                    "Cancelar",
                    use_container_width=True
                )

                if salvar:

                    novo_valor = ler_valor(novo_valor_texto)

                    nova_quantidade = ler_quantidade(
                        nova_quantidade_texto
                    )

                    if not novo_nome.strip():

                        st.error("Informe o nome da mercadoria.")

                    elif novo_valor is None or novo_valor <= 0:

                        st.error("Informe um valor válido.")

                    elif nova_quantidade is None:

                        st.error("Informe uma quantidade válida.")

                    else:

                        st.session_state.itens[i] = {
                            "nome": novo_nome.strip(),
                            "valor": novo_valor,
                            "quantidade": nova_quantidade
                        }

                        st.session_state.editando = None
                        st.rerun()

                if cancelar:

                    st.session_state.editando = None
                    st.rerun()


    # LIMPAR LISTA
    st.divider()

    if st.button("🧹 Limpar lista e começar outra compra"):

        st.session_state.itens = []
        st.session_state.editando = None
        st.rerun()


st.caption(
    "Aplicativo sem banco de dados. "
    "Os itens ficam apenas durante a sessão."
)
