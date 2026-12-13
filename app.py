"""Dashboard interativo de estatísticas do e-commerce."""

from pathlib import Path

import os
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

# Lê o CSV que fica na mesma pasta deste arquivo, sem depender de caminho fixo do computador.
CSV_PATH = Path(__file__).resolve().parent / "ecommerce_estatistica.csv"
df = pd.read_csv(CSV_PATH)

# Remove a coluna de índice que foi salva junto com o CSV; não é uma informação do produto.
df = df.drop(columns=["Unnamed: 0"], errors="ignore")

# Agrupa os rótulos raros ou inconsistentes para evitar categorias sem significado no gráfico.
generos_principais = {"Feminino", "Masculino", "Meninas", "Meninos", "Bebês", "Unissex"}
df["Gênero_Grupo"] = df["Gênero"].where(
    df["Gênero"].isin(generos_principais), "Outros / não informado"
)

# Organiza as estações em grupos simples; valores misturados ficam em uma categoria própria.
mapa_temporada = {
    "primavera/verão": "Primavera/verão",
    "outono/inverno": "Outono/inverno",
    "não definido": "Não definida",
}
df["Temporada_Grupo"] = df["Temporada"].map(mapa_temporada).fillna("Combinações / outros")

# O número de avaliações varia muito entre produtos; log1p ajuda a comparar os tamanhos das bolhas.
df["Avaliações_Bolha"] = np.log1p(df["N_Avaliações"])

# Define a ordem natural das faixas de vendas que aparecem no CSV.
ordem_vendas = ["+5", "+25", "+50", "+100", "+1000", "+10mil", "+50mil"]

# Define as opções iniciais dos filtros usando os grupos já organizados.
opcoes_genero = sorted(df["Gênero_Grupo"].dropna().unique())
opcoes_temporada = sorted(df["Temporada_Grupo"].dropna().unique())

# Cria o aplicativo Dash.
app = Dash(__name__)
server = app.server
app.title = "Painel de E-commerce"

# Formata valores numéricos no padrão brasileiro: ponto para milhares e vírgula decimal.
def formato_br(valor, casas=0):
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")

# Prepara um gráfico vazio com uma mensagem caso os filtros não encontrem produtos.
def grafico_vazio(titulo):
    figura = go.Figure()
    figura.add_annotation(
        text="Nenhum produto corresponde aos filtros selecionados.",
        x=0.5,
        y=0.5,
        xref="paper",
        yref="paper",
        showarrow=False,
        font={"size": 15, "color": "#64748b"},
    )
    figura.update_layout(title=titulo, template="plotly_white", height=360)
    return figura

# Aplica a mesma aparência básica a todos os gráficos do painel.
def estiliza(figura):
    figura.update_layout(
        template="plotly_white",
        margin={"l": 24, "r": 24, "t": 58, "b": 30},
        font={"family": "Arial, sans-serif", "color": "#25324b"},
        title_font={"size": 18},
        height=360,
    )
    return figura

# Cria um cartão visual para mostrar um indicador resumido.
def cartao_indicador(rotulo, identificador):
    return html.Div(
        [
            html.Div(rotulo, style={"fontSize": "13px", "color": "#64748b"}),
            html.Div("—", id=identificador, style={"fontSize": "27px", "fontWeight": "700", "color": "#172554", "marginTop": "6px"}),
        ],
        style={"background": "white", "borderRadius": "14px", "padding": "18px 20px", "boxShadow": "0 4px 16px rgba(15, 23, 42, 0.06)", "flex": "1 1 180px"},
    )

# Cria um cartão com título, explicação e um gráfico interativo.
def cartao_grafico(titulo, descricao, identificador):
    return html.Div(
        [
            html.H3(titulo, style={"margin": "0 0 6px", "fontSize": "17px", "color": "#172554"}),
            html.P(descricao, style={"margin": "0 0 10px", "fontSize": "13px", "color": "#64748b"}),
            dcc.Graph(id=identificador, config={"displaylogo": False}),
        ],
        style={"background": "white", "borderRadius": "14px", "padding": "16px", "boxShadow": "0 4px 16px rgba(15, 23, 42, 0.06)", "flex": "1 1 440px", "minWidth": "320px"},
    )

# Monta a página: introdução, filtros, indicadores e cartões com os gráficos.
app.layout = html.Div(
    [
        html.Header(
            [
                html.Div("ANÁLISE DE PRODUTOS", style={"fontSize": "12px", "fontWeight": "700", "letterSpacing": "2px", "color": "#0f766e"}),
                html.H1("Painel de E-commerce", style={"margin": "8px 0", "fontSize": "32px", "color": "#172554"}),
                html.P("Explore preços, avaliações, marcas e faixas de vendas. Use os filtros para atualizar todos os gráficos.", style={"margin": "0", "color": "#64748b"}),
            ],
            style={"marginBottom": "22px"},
        ),
        html.Div(
            [
                html.Div(
                    [
                        html.Label("Gênero", style={"fontWeight": "600", "color": "#334155"}),
                        dcc.Dropdown(
                            id="filtro-genero",
                            options=[{"label": item, "value": item} for item in opcoes_genero],
                            value=opcoes_genero,
                            multi=True,
                            clearable=False,
                        ),
                    ],
                    style={"flex": "1 1 260px"},
                ),
                html.Div(
                    [
                        html.Label("Estação", style={"fontWeight": "600", "color": "#334155"}),
                        dcc.Dropdown(
                            id="filtro-temporada",
                            options=[{"label": item, "value": item} for item in opcoes_temporada],
                            value=opcoes_temporada,
                            multi=True,
                            clearable=False,
                        ),
                    ],
                    style={"flex": "1 1 260px"},
                ),
            ],
            style={"display": "flex", "flexWrap": "wrap", "gap": "16px", "background": "white", "padding": "18px", "borderRadius": "14px", "boxShadow": "0 4px 16px rgba(15, 23, 42, 0.06)", "marginBottom": "18px"},
        ),
        html.Div(
            [
                cartao_indicador("PRODUTOS NO FILTRO", "kpi-produtos"),
                cartao_indicador("PREÇO MÉDIO", "kpi-preco"),
                cartao_indicador("AVALIAÇÃO MÉDIA", "kpi-nota"),
                cartao_indicador("DESCONTO MÉDIO", "kpi-desconto"),
            ],
            style={"display": "flex", "flexWrap": "wrap", "gap": "14px", "marginBottom": "18px"},
        ),
        html.Div(
            [
                cartao_grafico("Distribuição de preços", "Histograma dos preços dos produtos selecionados.", "grafico-precos"),
                cartao_grafico("Produtos por estação", "Participação de cada grupo de estação no conjunto filtrado.", "grafico-estacoes"),
                cartao_grafico("Preço e avaliação", "Cada ponto representa um produto; tamanho indica avaliações em escala logarítmica.", "grafico-dispersao"),
                cartao_grafico("Marcas com mais produtos", "As dez marcas com maior número de produtos no filtro atual.", "grafico-marcas"),
                cartao_grafico("Produtos por faixa de vendas", "Quantidade de produtos em cada faixa informada no arquivo.", "grafico-vendas"),
            ],
            style={"display": "flex", "flexWrap": "wrap", "gap": "16px"},
        ),
        html.Footer("Fonte: ecommerce_estatistica.csv", style={"textAlign": "center", "color": "#94a3b8", "fontSize": "12px", "marginTop": "22px"}),
    ],
    style={"minHeight": "100vh", "background": "#f1f5f9", "padding": "28px", "fontFamily": "Arial, sans-serif", "maxWidth": "1500px", "margin": "0 auto"},
)

# Atualiza indicadores e gráficos sempre que o usuário muda qualquer filtro.
@app.callback(
    Output("kpi-produtos", "children"),
    Output("kpi-preco", "children"),
    Output("kpi-nota", "children"),
    Output("kpi-desconto", "children"),
    Output("grafico-precos", "figure"),
    Output("grafico-estacoes", "figure"),
    Output("grafico-dispersao", "figure"),
    Output("grafico-marcas", "figure"),
    Output("grafico-vendas", "figure"),
    Input("filtro-genero", "value"),
    Input("filtro-temporada", "value"),
)
def atualizar_painel(generos_selecionados, temporadas_selecionadas):
    # Mantém apenas os produtos que correspondem às seleções feitas pelo usuário.
    filtrado = df[
        df["Gênero_Grupo"].isin(generos_selecionados or [])
        & df["Temporada_Grupo"].isin(temporadas_selecionadas or [])
    ].copy()

    # Se não houver produtos, mostra uma mensagem nos gráficos e traços nos indicadores.
    if filtrado.empty:
        vazios = [
            grafico_vazio("Distribuição de preços"),
            grafico_vazio("Produtos por estação"),
            grafico_vazio("Preço e avaliação"),
            grafico_vazio("Marcas com mais produtos"),
            grafico_vazio("Produtos por faixa de vendas"),
        ]
        return "0", "—", "—", "—", *vazios

    # Calcula os indicadores gerais considerando somente os produtos filtrados.
    total_produtos = formato_br(len(filtrado))
    preco_medio = f"R$ {formato_br(filtrado['Preço'].mean(), 2)}"
    nota_media = formato_br(filtrado["Nota"].mean(), 2)
    desconto_medio = f"{formato_br(filtrado['Desconto'].mean(), 1)}%"

    # Cria o histograma para mostrar em quais faixas de preço os produtos se concentram.
    fig_precos = px.histogram(
        filtrado,
        x="Preço",
        nbins=24,
        labels={"Preço": "Preço (R$)", "count": "Quantidade de produtos"},
        color_discrete_sequence=["#0f766e"],
    )
    fig_precos.update_layout(xaxis_title="Preço (R$)", yaxis_title="Quantidade de produtos")

    # Cria um gráfico de rosca para comparar a quantidade de produtos por estação.
    fig_estacoes = px.pie(
        filtrado,
        names="Temporada_Grupo",
        hole=0.55,
        color_discrete_sequence=px.colors.qualitative.Set2,
        labels={"Temporada_Grupo": "Estação"},
    )
    fig_estacoes.update_traces(textposition="inside", textinfo="percent+label")

    # Cria um gráfico de dispersão: preço no eixo X, nota no Y, gênero na cor e avaliações no tamanho.
    fig_dispersao = px.scatter(
        filtrado,
        x="Preço",
        y="Nota",
        size="Avaliações_Bolha",
        color="Gênero_Grupo",
        hover_name="Título",
        hover_data={
            "Marca": True,
            "Gênero": True,
            "Temporada": True,
            "N_Avaliações": ":,.0f",
            "Desconto": ":.0f",
            "Avaliações_Bolha": False,
        },
        size_max=26,
        labels={
            "Preço": "Preço (R$)",
            "Nota": "Nota do produto",
            "Gênero_Grupo": "Grupo de gênero",
            "Avaliações_Bolha": "Avaliações (escala logarítmica)",
        },
        color_discrete_sequence=px.colors.qualitative.Bold,
    )
    fig_dispersao.update_layout(legend_title_text="Grupo de gênero")

    # Conta produtos por marca e mantém somente as dez marcas mais frequentes.
    marcas = (
        filtrado.groupby("Marca", as_index=False)
        .agg(Produtos=("Título", "count"))
        .nlargest(10, "Produtos")
        .sort_values("Produtos")
    )
    fig_marcas = px.bar(
        marcas,
        x="Produtos",
        y="Marca",
        orientation="h",
        text="Produtos",
        labels={"Produtos": "Quantidade de produtos", "Marca": "Marca"},
        color_discrete_sequence=["#2563eb"],
    )
    fig_marcas.update_traces(textposition="outside")
    fig_marcas.update_layout(xaxis_title="Quantidade de produtos", yaxis_title="")

    # Conta quantos produtos pertencem a cada faixa de vendas e mantém a ordem crescente.
    vendas = (
        filtrado["Qtd_Vendidos"]
        .value_counts()
        .reindex(ordem_vendas, fill_value=0)
        .rename_axis("Faixa de vendas")
        .reset_index(name="Produtos")
    )
    fig_vendas = px.bar(
        vendas,
        x="Faixa de vendas",
        y="Produtos",
        text="Produtos",
        category_orders={"Faixa de vendas": ordem_vendas},
        labels={"Faixa de vendas": "Faixa informada no CSV", "Produtos": "Quantidade de produtos"},
        color_discrete_sequence=["#7c3aed"],
    )
    fig_vendas.update_traces(textposition="outside")
    fig_vendas.update_layout(xaxis_title="Faixa de vendas", yaxis_title="Quantidade de produtos")

    # Aplica o estilo comum e entrega os valores para os componentes correspondentes da página.
    figuras = [fig_precos, fig_estacoes, fig_dispersao, fig_marcas, fig_vendas]
    figuras = [estiliza(figura) for figura in figuras]
    return total_produtos, preco_medio, nota_media, desconto_medio, *figuras

# Inicia o servidor local quando este arquivo é executado diretamente.
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8051)))
