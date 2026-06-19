
import base64
import io
import json
import redis
import numpy as np
import pandas as pd

from sqlalchemy import create_engine

from dash import (
    dcc,
    html,
    Input,
    Output,
    State
)

import dash_bootstrap_components as dbc

import plotly.express as px
import plotly.graph_objects as go


# =====================================
# CONEXÃO COM O BANCO
# =====================================

engine = create_engine(
    "postgresql://postgres:marvin412@localhost/covid_db"
)


# =====================================
# CONSTANTES
# =====================================

CENTER_LAT = -14.272572694355336
CENTER_LON = -51.25567404158474


# =====================================
# GEOJSON
# =====================================

brazil_states = json.load(
    open(
        "Dashboard/geojson/brazil_geo.json",
        "r"
    )
)


# =====================================
# CARREGA DADOS
# =====================================

def load_data():

    query = """
    SELECT *
    FROM covid
    """

    df = pd.read_sql(
        query,
        engine
    )

    df.rename(
        columns={
            "casosacumulado": "casosAcumulado",
            "casosnovos": "casosNovos",
            "obitosacumulado": "obitosAcumulado",
            "obitosnovos": "obitosNovos"
        },
        inplace=True
    )

    if "data" in df.columns:
        df["data"] = pd.to_datetime(df["data"])

    return df


# =====================================
# CAMPOS DO DROPDOWN
# =====================================

select_columns = {

    "casosAcumulado": "Casos Acumulados",

    "casosNovos": "Novos Casos",

    "obitosAcumulado": "Óbitos Totais",

    "obitosNovos": "Óbitos por Dia"

}


# =====================================
# FIGURAS INICIAIS
# =====================================

fig = go.Figure()

fig2 = go.Figure(
    layout={
        "template": "plotly_dark"
    }
)

# =====================================
# LAYOUT DO DASHBOARD
# =====================================

dashboard_layout = dbc.Container(

    dbc.Row([

        dbc.Col([

            html.Div([

                html.H5("Casos Covid"),

                dbc.Button(
                    "BRASIL",
                    color="primary",
                    id="location-button",
                    size="lg"
                )

            ]),

            html.P(
                "Informe a data que deseja obter informações:",
                style={
                    "margin-top": "40px"
                }
            ),

            dcc.Upload(

                id="upload-data",

                children=html.Div(
                    [
                        "Upload Excel"
                    ]
                ),

                style={
                    "margin-top": "15px",
                    "padding": "5px",
                    "border": "1px solid gray",
                    "textAlign": "center",
                    "cursor": "pointer"
                },

                multiple=False

            ),

            html.Div(
                id="upload-status"
            ),

            dcc.DatePickerSingle(

                id="date-picker",

                min_date_allowed="2020-01-01",

                max_date_allowed="2030-01-01",

                date="2020-05-13",

                display_format="YYYY-MM-DD"

            ),

            dbc.Row([

                dbc.Col([

                    dbc.Card([

                        dbc.CardBody([

                            html.Span(
                                "Casos confirmados totais"
                            ),

                            html.H3(
                                id="casos-confirmados-text",
                                style={
                                    "color": "#389fd6"
                                }
                            ),

                            html.Span(
                                "Novos Casos na data"
                            ),

                            html.H5(
                                id="novos-casos-text"
                            )

                        ])

                    ])

                ], md=4),

                dbc.Col([

                    dbc.Card([

                        dbc.CardBody([

                            html.Span(
                                "Óbitos confirmados"
                            ),

                            html.H3(
                                id="obitos-text",
                                style={
                                    "color": "#DF2935"
                                }
                            ),

                            html.Span(
                                "Óbitos na data"
                            ),

                            html.H5(
                                id="obitos-na-data-text"
                            )

                        ])

                    ])

                ], md=4)

            ]),

            html.Div([

                dcc.Dropdown(

                    id="location-dropdown",

                    options=[
                        {
                            "label": j,
                            "value": i
                        }
                        for i, j in select_columns.items()
                    ],

                    value="casosNovos",

                    style={
                        "margin-top": "10px"
                    }

                ),

                dcc.Graph(
                    id="line-graph",
                    figure=fig2
                )

            ])

        ],

        md=5,

        style={
            "padding": "25px",
            "background-color": "#242424"
        }),

        dbc.Col([

            dcc.Graph(

                id="choropleth-map",

                figure=fig,

                style={
                    "height": "100vh"
                }

            )

        ], md=7)

    ],

    className="g-0"),

    fluid=True

)


# =====================================
# REGISTRO DOS CALLBACKS
# =====================================

def register_callbacks(app):

    # =====================================
    # STATUS
    # =====================================

    @app.callback(
        [
            Output("casos-confirmados-text", "children"),
            Output("novos-casos-text", "children"),
            Output("obitos-text", "children"),
            Output("obitos-na-data-text", "children"),
        ],
        [
            Input("date-picker", "date"),
            Input("location-button", "children")
        ]
    )
    def display_status(date, location):

        date = pd.to_datetime(date)

        df_s = load_data()

        df_b = (
            df_s
            .groupby("data")
            .sum(numeric_only=True)
            .reset_index()
        )

        if location == "BRASIL":
            df_data_on_date = df_b[df_b["data"] == date]
        else:
            df_data_on_date = df_s[
                (df_s["estado"] == location)
                &
                (df_s["data"] == date)
            ]

        if df_data_on_date.empty:
            return "-", "-", "-", "-"

        row = df_data_on_date.iloc[0]

        return (
            row.get("casosAcumulado", "-"),
            row.get("casosNovos", "-"),
            row.get("obitosAcumulado", "-"),
            row.get("obitosNovos", "-"),
        )

    # =====================================
    # GRÁFICO DE LINHA
    # =====================================

    @app.callback(
        Output("line-graph", "figure"),
        [
            Input("location-dropdown", "value"),
            Input("location-button", "children")
        ]
    )
    def plot_line_graph(plotly_type, location):

        df_s = load_data()

        df_b = (
            df_s
            .groupby("data")
            .sum(numeric_only=True)
            .reset_index()
        )

        if location == "BRASIL":
            df_data = df_b.copy()
        else:
            df_data = df_s[
                df_s["estado"] == location
            ]

        fig2 = go.Figure(
            layout={
                "template": "plotly_dark"
            }
        )

        if plotly_type in [
            "casosNovos",
            "obitosNovos"
        ]:

            fig2.add_bar(
                x=df_data["data"],
                y=df_data[plotly_type]
            )

        else:

            fig2.add_scatter(
                x=df_data["data"],
                y=df_data[plotly_type]
            )

        return fig2

    # =====================================
    # MAPA
    # =====================================

    @app.callback(
        Output("choropleth-map", "figure"),
        Input("date-picker", "date")
    )
    def update_map(date):

        date = pd.to_datetime(date)

        df_s = load_data()

        df_data = df_s[
            df_s["data"] == date
        ]

        if df_data.empty:
            return go.Figure()

        fig = px.choropleth_mapbox(
            df_data,
            locations="estado",
            geojson=brazil_states,
            center={
                "lat": CENTER_LAT,
                "lon": CENTER_LON
            },
            zoom=4,
            color="casosAcumulado",
            color_continuous_scale="Reds",
            opacity=0.55
        )

        fig.update_layout(
            mapbox_style="carto-darkmatter",
            margin=dict(
                l=0,
                r=0,
                t=0,
                b=0
            )
        )

        return fig

    # =====================================
    # LOCALIZAÇÃO
    # =====================================

    @app.callback(
        Output("location-button", "children"),
        Input("choropleth-map", "clickData")
    )
    def update_location(click_data):

        if click_data:
            state = click_data["points"][0]["location"]
            return state

        return "BRASIL"

    # =====================================
    # UPLOAD
    # =====================================

    @app.callback(
        Output("upload-status", "children"),
        Input("upload-data", "contents"),
        State("upload-data", "filename")
    )
    def upload_excel(contents, filename):

        if contents is None:
            return ""

        try:

            content_type, content_string = contents.split(",")

            decoded = base64.b64decode(content_string)

            if filename.endswith(".xlsx"):

                df = pd.read_excel(
                    io.BytesIO(decoded)
                )

            elif filename.endswith(".csv"):

                df = pd.read_csv(
                    io.BytesIO(decoded)
                )

            else:
                return "Formato inválido"

            payload = df.to_dict(
                orient="records"
            )

            r = redis.Redis(
                host="localhost",
                port=6379,
                db=0,
                decode_responses=True
            )

            r.publish(
                "covid_data",
                json.dumps(payload)
            )

            return f"{filename} enviado com sucesso!"

        except Exception as e:

            return f"Erro: {e}"

