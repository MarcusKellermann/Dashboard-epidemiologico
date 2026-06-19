from dash import (
    Dash,
    html,
    dcc,
    Input,
    Output,
    State,
    no_update
)

import dash_bootstrap_components as dbc

from auth import (
    autenticar,
    obter_usuario
)

from dashboard import (
    dashboard_layout,
    register_callbacks
)

# =====================================================
# CRIAÇÃO DA APLICAÇÃO
# =====================================================

app = Dash(
    __name__,
    external_stylesheets=[dbc.themes.DARKLY],
    suppress_callback_exceptions=True
)

server = app.server

# Registra todos os callbacks do dashboard
register_callbacks(app)

# =====================================================
# LAYOUT PRINCIPAL
# =====================================================

app.layout = html.Div(

    [

        # Guarda a sessão do usuário
        dcc.Store(
            id="session-store",
            storage_type="session",
            data=None
        ),

        # Aqui será renderizado o Login ou o Dashboard
        html.Div(
            id="page-content"
        )

    ]

)
# =====================================================
# TELA DE LOGIN
# =====================================================

login_layout = dbc.Container(

    dbc.Row(

        dbc.Col(

            dbc.Card(

                dbc.CardBody(

                    [

                        html.H2(
                            "Dashboard ",
                            className="text-center"
                        ),

                        html.Hr(),

                        html.P(
                            "Faça login para acessar o sistema.",
                            className="text-center"
                        ),

                        dbc.Input(
                            id="login-user",
                            placeholder="Usuário",
                            type="text"
                        ),

                        html.Br(),

                        dbc.Input(
                            id="login-password",
                            placeholder="Senha",
                            type="password"
                        ),

                        html.Br(),

                        dbc.Button(
                            "Entrar",
                            id="login-button",
                            color="primary",
                            className="w-100",
                            n_clicks=0
                        ),

                        html.Br(),
                        html.Br(),

                        html.Div(
                            id="login-message",
                            style={
                                "color": "red",
                                "textAlign": "center",
                                "fontWeight": "bold"
                            }
                        )

                    ]

                )

            ),

            width=4

        ),

        justify="center",
        align="center",
        style={
            "height": "100vh"
        }

    ),

    fluid=True

)


# =====================================================
# NAVBAR DO DASHBOARD
# =====================================================

def navbar(usuario):

    return dbc.Navbar(

        dbc.Container(

            [

                dbc.NavbarBrand(
                    f"Dashboard  - {usuario}"
                ),

                dbc.Button(
                    "Logout",
                    id="logout-button",
                    color="danger",
                    n_clicks=0
                )

            ]

        ),

        dark=True,
        color="dark"

    )

# =====================================================
# CALLBACK DE LOGIN
# =====================================================

@app.callback(
    Output("session-store", "data"),
    Output("login-message", "children"),
    Input("login-button", "n_clicks"),
    State("login-user", "value"),
    State("login-password", "value"),
    prevent_initial_call=True
)
def realizar_login(n_clicks, usuario, senha):

    if n_clicks == 0:
        return no_update, ""

    if usuario is None or senha is None:
        return no_update, "Informe usuário e senha."

    usuario = usuario.strip()

    if usuario == "" or senha == "":
        return no_update, "Informe usuário e senha."

    # Verifica usuário no banco
    if not autenticar(usuario, senha):
        return no_update, "Usuário ou senha inválidos."

    # Busca informações do usuário
    dados = obter_usuario(usuario)

    if dados is None:
        return no_update, "Erro ao carregar usuário."

    # Salva a sessão
    return (
        {
            "logado": True,
            "usuario": dados["usuario"],
            "nome": dados["nome"]
        },
        ""
    )


# =====================================================
# ALTERA ENTRE LOGIN E DASHBOARD
# =====================================================

@app.callback(
    Output("page-content", "children"),
    Input("session-store", "data")
)
def carregar_pagina(session):

    # Primeira execução
    if session is None:
        return login_layout

    # Segurança
    if not isinstance(session, dict):
        return login_layout

    # Usuário não autenticado
    if not session.get("logado", False):
        return login_layout

    # Usuário autenticado
    return html.Div(

        [

            navbar(
                session["nome"]
            ),

            dashboard_layout

        ]

    )

# =====================================================
# CALLBACK DE LOGOUT
# =====================================================

@app.callback(
    Output("session-store", "data", allow_duplicate=True),
    Input("logout-button", "n_clicks"),
    prevent_initial_call=True
)
def realizar_logout(n_clicks):

    if n_clicks is None or n_clicks == 0:
        return no_update

    # Limpa a sessão
    return None


# =====================================================
# EXECUÇÃO DA APLICAÇÃO
# =====================================================

if __name__ == "__main__":

    app.run(
        debug=True,
        host="127.0.0.1",
        port=8050
    )
