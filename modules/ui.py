from dash import dcc, html
from dash import dash_table
import dash_bootstrap_components as dbc


def build_layout():
    """Ana kullanıcı arayüzünü oluştur"""
    return dbc.Container(
        fluid=True,
        children=[
            html.Div(
                className="header",
                children=[
                    html.H1("Banka Dashboard"),
                    html.P("Excel dosya yükleyin ve finansal analiz yapın"),
                ]
            ),

            dbc.Row(
                children=[
                    dbc.Col(
                        children=[
                            html.H4("Dosya Yükleme"),
                            dcc.Upload(
                                id="dosya-yukle",
                                children=html.Div([
                                    'Excel dosyası sürükleyin veya ',
                                    html.A('tıklayın')
                                ]),
                                style={
                                    'width': '100%',
                                    'height': '60px',
                                    'lineHeight': '60px',
                                    'borderWidth': '1px',
                                    'borderStyle': 'dashed',
                                    'borderRadius': '5px',
                                    'textAlign': 'center',
                                    'margin': '10px 0'
                                },
                                multiple=False,
                                accept='.xlsx,.xls'
                            ),
                            html.Hr(),

                            html.H4("Kişi Seçimi"),
                            dcc.Dropdown(
                                id="kisi-sec",
                                placeholder="Kişi seçin...",
                                style={'marginBottom': '20px'}
                            ),
                        ],
                        width=12,
                        md=4
                    ),

                    dbc.Col(
                        children=[
                            html.H4("İhracat"),
                            dcc.Input(
                                id="export-filename",
                                type="text",
                                placeholder="Dosya adı (isteğe bağlı)",
                                style={'width': '100%', 'padding': '10px', 'marginBottom': '10px'}
                            ),
                            dbc.Button(
                                "Excel'e Dışa Aktar",
                                id="export-excel",
                                color="success",
                                style={'width': '100%', 'marginBottom': '10px'}
                            ),
                            dbc.Button(
                                "PDF'ye Dışa Aktar",
                                id="export-pdf",
                                color="danger",
                                style={'width': '100%', 'marginBottom': '10px'}
                            ),
                            html.Div(id="export-result", style={'marginTop': '10px', 'fontSize': '14px'}),
                        ],
                        width=12,
                        md=4
                    ),

                    dbc.Col(
                        children=[
                            html.H4("Yüklenmiş Dosyalar"),
                            dcc.Dropdown(
                                id="file-list-dropdown",
                                placeholder="İndirilecek dosyayı seçin...",
                                style={'marginBottom': '10px'}
                            ),
                            dbc.Button(
                                "Seçili Dosyayı İndir",
                                id="download-file-btn",
                                color="primary",
                                style={'width': '100%', 'marginBottom': '10px'}
                            ),
                            html.Div(id="download-result", style={'marginTop': '10px', 'fontSize': '14px'}),
                        ],
                        width=12,
                        md=4
                    ),
                ],
                style={'marginBottom': '30px'}
            ),

            dcc.Store(id="current-contents"),
            dcc.Download(id="download-file"),

            html.Div(id="kpi-container", style={'marginBottom': '30px'}),

            dbc.Row(
                children=[
                    dbc.Col(
                        children=[
                            html.H4("Kişi İşlemleri"),
                            dash_table.DataTable(
                                id="kisi-islem-tablo",
                                columns=[
                                    {"name": "Tarih", "id": "Tarih"},
                                    {"name": "Tutar", "id": "Tutar"},
                                    {"name": "Açıklama", "id": "Açıklama"},
                                ],
                                style_cell={'textAlign': 'left', 'padding': '10px'},
                                style_header={'backgroundColor': 'rgb(230, 230, 230)', 'fontWeight': 'bold'},
                                style_data={'backgroundColor': 'rgb(248, 248, 248)'},
                            ),
                        ],
                        width=12,
                        md=6
                    ),

                    dbc.Col(
                        children=[
                            html.H4("Giden Işlemler"),
                            dash_table.DataTable(
                                id="giden-tablo",
                                columns=[
                                    {"name": "Açıklama", "id": "Açıklama"},
                                    {"name": "Tutar", "id": "Tutar"},
                                ],
                                style_cell={'textAlign': 'left', 'padding': '10px'},
                                style_header={'backgroundColor': 'rgb(230, 230, 230)', 'fontWeight': 'bold'},
                                style_data={'backgroundColor': 'rgb(248, 248, 248)'},
                            ),
                        ],
                        width=12,
                        md=6
                    ),
                ],
                style={'marginBottom': '30px'}
            ),

            dbc.Row(
                children=[
                    dbc.Col(
                        children=[
                            html.H4("Komisyon İşlemleri"),
                            dash_table.DataTable(
                                id="komisyon-tablo",
                                columns=[
                                    {"name": "Açıklama", "id": "Açıklama"},
                                    {"name": "Tutar", "id": "Tutar"},
                                ],
                                style_cell={'textAlign': 'left', 'padding': '10px'},
                                style_header={'backgroundColor': 'rgb(230, 230, 230)', 'fontWeight': 'bold'},
                                style_data={'backgroundColor': 'rgb(248, 248, 248)'},
                            ),
                        ],
                        width=12,
                        md=6
                    ),

                    dbc.Col(
                        children=[
                            html.H4("Depozito İşlemleri"),
                            dash_table.DataTable(
                                id="depozito-tablo",
                                columns=[
                                    {"name": "Açıklama", "id": "Açıklama"},
                                    {"name": "Tutar", "id": "Tutar"},
                                ],
                                style_cell={'textAlign': 'left', 'padding': '10px'},
                                style_header={'backgroundColor': 'rgb(230, 230, 230)', 'fontWeight': 'bold'},
                                style_data={'backgroundColor': 'rgb(248, 248, 248)'},
                            ),
                        ],
                        width=12,
                        md=6
                    ),
                ],
                style={'marginBottom': '30px'}
            ),

            dbc.Row(
                children=[
                    dbc.Col(
                        children=[
                            html.H4("Kira İşlemleri"),
                            dash_table.DataTable(
                                id="gelen-ayni-tutar-tablo",
                                columns=[
                                    {"name": "Açıklama", "id": "Açıklama"},
                                    {"name": "Tutar", "id": "Tutar"},
                                ],
                                style_cell={'textAlign': 'left', 'padding': '10px'},
                                style_header={'backgroundColor': 'rgb(230, 230, 230)', 'fontWeight': 'bold'},
                                style_data={'backgroundColor': 'rgb(248, 248, 248)'},
                            ),
                        ],
                        width=12,
                        md=6
                    ),

                    dbc.Col(
                        children=[
                            html.H4("Tüketim İşlemleri"),
                            dash_table.DataTable(
                                id="gelen-farkli-tablo",
                                columns=[
                                    {"name": "Açıklama", "id": "Açıklama"},
                                    {"name": "Tutar", "id": "Tutar"},
                                ],
                                style_cell={'textAlign': 'left', 'padding': '10px'},
                                style_header={'backgroundColor': 'rgb(230, 230, 230)', 'fontWeight': 'bold'},
                                style_data={'backgroundColor': 'rgb(248, 248, 248)'},
                            ),
                        ],
                        width=12,
                        md=6
                    ),
                ],
                style={'marginBottom': '30px'}
            ),
        ],
        style={
            'fontFamily': 'Arial, sans-serif',
            'padding': '20px',
            'maxWidth': '1400px',
            'margin': '0 auto',
        }
    )
