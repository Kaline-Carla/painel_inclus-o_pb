
import streamlit as st
import pandas as pd
import geopandas as gpd
import plotly.express as px
import folium
from streamlit_folium import st_folium

# =====================================================
# 1. CONFIGURAÇÃO
# =====================================================

st.set_page_config(
    page_title="Inclusão Escolar da Paraíba",
    page_icon="🗺️",
    layout="wide"
)

st.title("🗺️ Painel de Inclusão Escolar da Paraíba")

st.markdown("""
**Censo Escolar 2025**

Análise das condições de acessibilidade das escolas, formação
docente em Educação Especial e presença de profissionais de apoio
nos municípios paraibanos.
""")

# =====================================================
# 2. CARREGAMENTO DOS DADOS
# =====================================================

@st.cache_data
def carregar_dados():

    base = pd.read_csv(
        "base_municipal.csv",
        encoding="utf-8-sig"
    )

    mapa = gpd.read_file(
        "mapa_municipal_pb.geojson"
    )

    colunas_numericas = [
        "N_ESCOLAS_ATIVAS",
        "QT_PROFISSIONAIS_APOIO",
        "PRESENCA_APOIO",
        "IN_BANHEIRO_PNE_PERCENTUAL",
        "IN_ACESSIBILIDADE_CORRIMAO_PERCENTUAL",
        "IN_ACESSIBILIDADE_PISOS_TATEIS_PERCENTUAL",
        "IN_ACESSIBILIDADE_RAMPAS_PERCENTUAL",
        "IN_ACESSIBILIDADE_SINAL_VISUAL_PERCENTUAL",
        "PERCENTUAL_DOCENTES_FORMACAO_ED_ESP"
    ]

    for coluna in colunas_numericas:
        if coluna in base.columns:
            base[coluna] = pd.to_numeric(
                base[coluna], errors="coerce"
            )

        if coluna in mapa.columns:
            mapa[coluna] = pd.to_numeric(
                mapa[coluna], errors="coerce"
            )

    return base, mapa


base, mapa_pb = carregar_dados()

colunas_obrigatorias = [
    "CO_MUNICIPIO",
    "NO_MUNICIPIO",
    "N_ESCOLAS_ATIVAS",
    "QT_PROFISSIONAIS_APOIO",
    "PRESENCA_APOIO",
    "IN_BANHEIRO_PNE_PERCENTUAL",
    "IN_ACESSIBILIDADE_CORRIMAO_PERCENTUAL",
    "IN_ACESSIBILIDADE_PISOS_TATEIS_PERCENTUAL",
    "IN_ACESSIBILIDADE_RAMPAS_PERCENTUAL",
    "IN_ACESSIBILIDADE_SINAL_VISUAL_PERCENTUAL",
    "PERCENTUAL_DOCENTES_FORMACAO_ED_ESP"
]

faltantes = [
    coluna for coluna in colunas_obrigatorias
    if coluna not in base.columns
]

if faltantes:
    st.error(
        "Não foi possível localizar estas colunas na base: "
        + ", ".join(faltantes)
    )
    st.stop()

# =====================================================
# 3. INDICADORES GERAIS
# =====================================================

total_municipios = base["CO_MUNICIPIO"].nunique()

total_escolas = int(
    base["N_ESCOLAS_ATIVAS"].fillna(0).sum()
)

total_apoio = int(
    base["QT_PROFISSIONAIS_APOIO"].fillna(0).sum()
)

municipios_com_apoio = int(
    base.loc[
        base["PRESENCA_APOIO"] == 1,
        "CO_MUNICIPIO"
    ].nunique()
)

municipios_sem_apoio = (
    total_municipios - municipios_com_apoio
)

st.subheader("Indicadores gerais")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Municípios analisados", total_municipios)
c2.metric(
    "Escolas ativas",
    f"{total_escolas:,}".replace(",", ".")
)
c3.metric(
    "Profissionais de apoio",
    f"{total_apoio:,}".replace(",", ".")
)
c4.metric(
    "Municípios com presença registrada",
    municipios_com_apoio
)

st.divider()

# =====================================================
# 4. GRÁFICO DE PRESENÇA DE APOIO
# =====================================================

st.subheader("Presença de profissionais de apoio")

distribuicao = pd.DataFrame({
    "Situação": [
        "Com presença registrada",
        "Sem presença registrada"
    ],
    "Municípios": [
        municipios_com_apoio,
        municipios_sem_apoio
    ]
})

fig_presenca = px.pie(
    distribuicao,
    names="Situação",
    values="Municípios",
    hole=0.55,
    color="Situação",
    color_discrete_map={
        "Com presença registrada": "#238b45",
        "Sem presença registrada": "#de2d26"
    }
)

fig_presenca.update_traces(
    textposition="inside",
    textinfo="percent+value"
)

st.plotly_chart(
    fig_presenca,
    use_container_width=True
)

st.caption(
    "A presença registrada indica a existência de profissionais "
    "de apoio na base municipal. Não representa, isoladamente, "
    "uma medida de qualidade da inclusão."
)

st.divider()

# =====================================================
# 5. GRÁFICO DE ACESSIBILIDADE
# =====================================================

st.subheader("Condições de acessibilidade das escolas")

colunas_acessibilidade = {
    "Banheiros acessíveis": "IN_BANHEIRO_PNE_PERCENTUAL",
    "Corrimãos": "IN_ACESSIBILIDADE_CORRIMAO_PERCENTUAL",
    "Pisos táteis": "IN_ACESSIBILIDADE_PISOS_TATEIS_PERCENTUAL",
    "Rampas": "IN_ACESSIBILIDADE_RAMPAS_PERCENTUAL",
    "Sinalização visual": "IN_ACESSIBILIDADE_SINAL_VISUAL_PERCENTUAL"
}

dados_acessibilidade = pd.DataFrame({
    "Indicador": list(colunas_acessibilidade.keys()),
    "Percentual médio": [
        base[coluna].mean()
        for coluna in colunas_acessibilidade.values()
    ]
})

fig_acessibilidade = px.bar(
    dados_acessibilidade,
    x="Indicador",
    y="Percentual médio",
    text_auto=".1f",
    color="Indicador",
    title="Média dos percentuais municipais de acessibilidade"
)

fig_acessibilidade.update_layout(
    showlegend=False,
    xaxis_title="Indicadores",
    yaxis_title="Percentual médio (%)"
)

st.plotly_chart(
    fig_acessibilidade,
    use_container_width=True
)

st.caption(
    "Média aritmética dos percentuais municipais. "
    "Cada município possui o mesmo peso neste cálculo."
)

st.divider()

# =====================================================
# 6. FORMAÇÃO DOCENTE
# =====================================================

st.subheader("Formação docente em Educação Especial")

media_formacao = base[
    "PERCENTUAL_DOCENTES_FORMACAO_ED_ESP"
].mean()

st.metric(
    "Média municipal de docentes com formação em Educação Especial",
    f"{media_formacao:.2f}%"
)

fig_formacao = px.histogram(
    base,
    x="PERCENTUAL_DOCENTES_FORMACAO_ED_ESP",
    nbins=20,
    labels={
        "PERCENTUAL_DOCENTES_FORMACAO_ED_ESP":
        "Percentual de docentes (%)",
        "count": "Número de municípios"
    },
    title="Distribuição da formação docente entre municípios"
)

st.plotly_chart(
    fig_formacao,
    use_container_width=True
)

st.divider()

# =====================================================
# 7. FILTRO E CONSULTA POR MUNICÍPIO
# =====================================================

st.subheader("Consulta individual por município")

municipios = sorted(
    base["NO_MUNICIPIO"].dropna().unique()
)

municipio_selecionado = st.selectbox(
    "Selecione um município:",
    municipios,
    key="municipio_individual"
)

dados_municipio = base[
    base["NO_MUNICIPIO"] == municipio_selecionado
].iloc[0]

st.markdown(f"### {municipio_selecionado}")

a, b, c = st.columns(3)

a.metric(
    "Escolas ativas",
    int(dados_municipio["N_ESCOLAS_ATIVAS"])
)

b.metric(
    "Profissionais de apoio",
    int(dados_municipio["QT_PROFISSIONAIS_APOIO"])
)

c.metric(
    "Presença registrada",
    "Sim" if dados_municipio["PRESENCA_APOIO"] == 1 else "Não"
)

indicadores_municipio = pd.DataFrame({
    "Indicador": list(colunas_acessibilidade.keys()) + [
        "Formação docente em Educação Especial"
    ],
    "Percentual (%)": [
        dados_municipio[coluna]
        for coluna in colunas_acessibilidade.values()
    ] + [
        dados_municipio[
            "PERCENTUAL_DOCENTES_FORMACAO_ED_ESP"
        ]
    ]
})

fig_municipio = px.bar(
    indicadores_municipio,
    x="Indicador",
    y="Percentual (%)",
    text_auto=".1f",
    title=f"Indicadores de {municipio_selecionado}",
    color="Indicador"
)

fig_municipio.update_layout(
    showlegend=False,
    xaxis_title="",
    yaxis_title="Percentual (%)"
)

st.plotly_chart(
    fig_municipio,
    use_container_width=True
)

st.divider()

# =====================================================
# 8. COMPARAÇÃO ENTRE MUNICÍPIOS
# =====================================================

st.subheader("Comparação entre municípios")

municipios_comparacao = st.multiselect(
    "Escolha os municípios que deseja comparar:",
    municipios,
    default=municipios[:2] if len(municipios) >= 2 else municipios,
    max_selections=10
)

colunas_comparacao = {
    "Banheiros acessíveis": "IN_BANHEIRO_PNE_PERCENTUAL",
    "Corrimãos": "IN_ACESSIBILIDADE_CORRIMAO_PERCENTUAL",
    "Pisos táteis": "IN_ACESSIBILIDADE_PISOS_TATEIS_PERCENTUAL",
    "Rampas": "IN_ACESSIBILIDADE_RAMPAS_PERCENTUAL",
    "Sinalização visual": "IN_ACESSIBILIDADE_SINAL_VISUAL_PERCENTUAL",
    "Formação docente": "PERCENTUAL_DOCENTES_FORMACAO_ED_ESP"
}

if municipios_comparacao:

    dados_comparacao = base[
        base["NO_MUNICIPIO"].isin(municipios_comparacao)
    ].copy()

    dados_longos = dados_comparacao.melt(
        id_vars=["NO_MUNICIPIO"],
        value_vars=list(colunas_comparacao.values()),
        var_name="Indicador",
        value_name="Percentual"
    )

    nomes_indicadores = {
        valor: chave
        for chave, valor in colunas_comparacao.items()
    }

    dados_longos["Indicador"] = (
        dados_longos["Indicador"].map(nomes_indicadores)
    )

    fig_comparacao = px.bar(
        dados_longos,
        x="Indicador",
        y="Percentual",
        color="NO_MUNICIPIO",
        barmode="group",
        title="Comparação dos indicadores municipais",
        labels={
            "Indicador": "Indicador",
            "Percentual": "Percentual (%)",
            "NO_MUNICIPIO": "Município"
        }
    )

    st.plotly_chart(
        fig_comparacao,
        use_container_width=True
    )

    colunas_tabela = [
        "NO_MUNICIPIO",
        "N_ESCOLAS_ATIVAS",
        "QT_PROFISSIONAIS_APOIO",
        "PRESENCA_APOIO"
    ] + list(colunas_comparacao.values())

    tabela = dados_comparacao[colunas_tabela].rename(
        columns={
            "NO_MUNICIPIO": "Município",
            "N_ESCOLAS_ATIVAS": "Escolas ativas",
            "QT_PROFISSIONAIS_APOIO": "Profissionais de apoio",
            "PRESENCA_APOIO": "Presença de apoio",
            **nomes_indicadores
        }
    )

    st.markdown("#### Tabela comparativa")
    st.dataframe(
        tabela,
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("Selecione pelo menos um município para comparar.")

st.divider()

# =====================================================
# 9. MAPA INTERATIVO
# =====================================================

st.subheader("Mapa interativo dos municípios paraibanos")

st.markdown("""
**Legenda:** verde = presença registrada de profissionais de apoio;
vermelho = ausência de registro.
Passe o mouse sobre os municípios para consultar os dados.
""")

mapa = folium.Map(
    location=[-7.2, -36.7],
    zoom_start=7,
    tiles="CartoDB positron"
)

def estilo_municipio(feature):

    presenca = feature["properties"].get("PRESENCA_APOIO")

    cor = (
        "#238b45"
        if presenca is not None and presenca == 1
        else "#de2d26"
    )

    return {
        "fillColor": cor,
        "color": "#333333",
        "weight": 0.6,
        "fillOpacity": 0.65
    }

folium.GeoJson(
    mapa_pb.to_json(),
    name="Municípios da Paraíba",
    style_function=estilo_municipio,
    tooltip=folium.GeoJsonTooltip(
        fields=[
            "NO_MUNICIPIO",
            "PRESENCA_APOIO",
            "N_ESCOLAS_ATIVAS",
            "QT_PROFISSIONAIS_APOIO"
        ],
        aliases=[
            "Município",
            "Presença de apoio (1=Sim; 0=Não)",
            "Escolas ativas",
            "Profissionais de apoio"
        ],
        localize=True,
        sticky=True
    )
).add_to(mapa)

folium.LayerControl().add_to(mapa)

st_folium(
    mapa,
    use_container_width=True,
    height=600
)

# =====================================================
# 10. FONTE E LIMITAÇÕES
# =====================================================

st.divider()

st.markdown("""
### Fonte dos dados

- Censo Escolar da Educação Básica 2025.
- Malha territorial dos municípios do IBGE.

### Observações metodológicas

Os indicadores apresentados descrevem condições registradas na base
municipal. A presença de profissionais de apoio não deve ser interpretada,
isoladamente, como garantia de inclusão escolar.

Os dados de acessibilidade e formação docente referem-se à Educação
Especial em geral e não identificam exclusivamente estudantes com TEA.

As médias municipais atribuem o mesmo peso a cada município, não
representando necessariamente a proporção estadual ponderada pelo
número de escolas ou docentes.
""")

st.caption(
    "Painel desenvolvido para fins acadêmicos — Projeto Integrador "
    "| Ciência de Dados | Censo Escolar 2025"
)
