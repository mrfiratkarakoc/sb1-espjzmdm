from dash import Dash, Input, Output, State, callback_context, dcc
import dash_bootstrap_components as dbc
import time

from modules.parser import parse_excel_base64
from modules.file_manager import (
    save_base64_file,
    add_file_record,
    get_last_uploaded_file,
    load_file_as_base64,
    get_all_uploaded_files,
    get_file_bytes,
)
from modules.exports import (
    dataframe_to_excel_bytes,
    dataframe_to_pdf_bytes,
    safe_filename,
)
from modules.ui import build_layout
from modules.firebase_backend import current_user, register_auth_routes
from modules.kpi import compute_kpis, build_kpi_boxes
from modules.tables import (
    build_kisi_islem_table,
    build_giden_table,
    build_komisyon_table,
    build_depozito_table,
    build_kira_table,
    build_tuketim_table,
)

app = Dash(__name__, suppress_callback_exceptions=True, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = "Banka Dashboard"
app.layout = build_layout()
register_auth_routes(app.server)


# ---------------------------------------------------------
# DOSYA YÜKLEME
# ---------------------------------------------------------
@app.callback(
    Output("current-contents", "data"),
    Output("kisi-sec", "options"),
    Output("kisi-sec", "value"),
    Input("dosya-yukle", "contents"),
    State("dosya-yukle", "filename"),
)
def upload_or_load_last(contents, filename):

    if current_user() is None:
        return None, [], None

    if contents is not None:
        try:
            df, tarih_kolon, tutar_kolon, aciklama_kolon = parse_excel_base64(contents)
        except Exception as e:
            print(f"Dosya parse hatası: {e}")
            return None, [], None

        if filename:
            ts = int(time.time())
            stored_name = f"{ts}_{filename}"
            save_base64_file(contents, stored_name)
            add_file_record(stored_name, filename)

        seri = df[aciklama_kolon].dropna().astype(str)
        unique = sorted(seri.unique())
        options = [{"label": x, "value": x} for x in unique]

        return contents, options, None

    last_file = get_last_uploaded_file()
    if last_file is None:
        return None, [], None

    contents = load_file_as_base64(last_file["stored_name"])

    if contents is None:
        return None, [], None

    try:
        df, tarih_kolon, tutar_kolon, aciklama_kolon = parse_excel_base64(contents)
    except Exception as e:
        print(f"Dosya parse hatası: {e}")
        return None, [], None

    seri = df[aciklama_kolon].dropna().astype(str)
    unique = sorted(seri.unique())
    options = [{"label": x, "value": x} for x in unique]

    return contents, options, None


# ---------------------------------------------------------
# TABLOLAR + KPI
# ---------------------------------------------------------
@app.callback(
    Output("kpi-container", "children"),
    Output("kisi-islem-tablo", "data"),
    Output("giden-tablo", "data"),
    Output("komisyon-tablo", "data"),
    Output("depozito-tablo", "data"),
    Output("gelen-ayni-tutar-tablo", "data"),
    Output("gelen-farkli-tablo", "data"),
    Input("kisi-sec", "value"),
    State("current-contents", "data"),
)
def update_tables(selected, contents):

    if current_user() is None or contents is None or selected is None:
        return [], [], [], [], [], [], []

    try:
        df, tarih_kolon, tutar_kolon, aciklama_kolon = parse_excel_base64(contents)

        kisi_df = df[df[aciklama_kolon] == selected]

        kpi_values = compute_kpis(kisi_df, tutar_kolon)
        kpi_boxes = build_kpi_boxes(kpi_values)

        kisi_islem = build_kisi_islem_table(kisi_df, tarih_kolon, tutar_kolon, aciklama_kolon)
        giden = build_giden_table(kisi_df, tutar_kolon, aciklama_kolon)
        komisyon = build_komisyon_table(kisi_df, tutar_kolon, aciklama_kolon)
        depozito = build_depozito_table(kisi_df, tutar_kolon, aciklama_kolon)
        kira = build_kira_table(kisi_df, tutar_kolon, aciklama_kolon)
        tuketim = build_tuketim_table(kisi_df, tutar_kolon, aciklama_kolon)

        return (
            kpi_boxes,
            kisi_islem,
            giden,
            komisyon,
            depozito,
            kira,
            tuketim,
        )
    except Exception as e:
        print(f"Tablo güncelleme hatası: {e}")
        return [], [], [], [], [], [], []


# ---------------------------------------------------------
# EXPORT
# ---------------------------------------------------------
@app.callback(
    Output("download-dataframe", "data"),
    Output("export-result", "children"),
    Input("export-excel", "n_clicks"),
    Input("export-pdf", "n_clicks"),
    State("export-filename", "value"),
    State("current-contents", "data"),
    prevent_initial_call=True,
)
def export_file(n_excel, n_pdf, filename, contents):

    if current_user() is None:
        return None, "Önce Google ile giriş yapın."

    if contents is None:
        return None, "Önce dosya yükleyin."

    try:
        df, tarih_kolon, tutar_kolon, aciklama_kolon = parse_excel_base64(contents)

        filename = safe_filename(filename or "rapor")

        trig = callback_context.triggered_id

        if trig == "export-excel":
            excel_bytes = dataframe_to_excel_bytes(df)
            return dcc.send_bytes(excel_bytes, f"{filename}.xlsx"), f"{filename}.xlsx indiriliyor..."

        if trig == "export-pdf":
            pdf_bytes = dataframe_to_pdf_bytes(df)
            return dcc.send_bytes(pdf_bytes, f"{filename}.pdf"), f"{filename}.pdf indiriliyor..."

        return None, ""
    except Exception as e:
        print(f"Export hatası: {e}")
        return None, f"Hata: {str(e)}"


# ---------------------------------------------------------
# DOSYA LİSTELEME
# ---------------------------------------------------------
@app.callback(
    Output("file-list-dropdown", "options"),
    Input("dosya-yukle", "contents"),
)
def update_file_list(_):
    files = get_all_uploaded_files()
    if not files:
        return []

    options = [
        {
            "label": f"{f['original_name']} ({f['uploaded_at'][:10]})",
            "value": f["stored_name"]
        }
        for f in files
    ]
    return options


# ---------------------------------------------------------
# DOSYA İNDİRME
# ---------------------------------------------------------
@app.callback(
    Output("download-file", "data"),
    Output("download-result", "children"),
    Input("download-file-btn", "n_clicks"),
    State("file-list-dropdown", "value"),
    prevent_initial_call=True,
)
def download_selected_file(n_clicks, selected_file):
    if current_user() is None:
        return None, "Önce Google ile giriş yapın."

    if not selected_file:
        return None, "Lütfen bir dosya seçin."

    try:
        file_bytes = get_file_bytes(selected_file)
        if file_bytes is None:
            return None, "Dosya bulunamadı."

        files = get_all_uploaded_files()
        original_name = next((f["original_name"] for f in files if f["stored_name"] == selected_file), "dosya.xlsx")

        return dcc.send_bytes(file_bytes, original_name), f"{original_name} indiriliyor..."
    except Exception as e:
        print(f"İndirme hatası: {e}")
        return None, f"Hata: {str(e)}"


if __name__ == "__main__":
    app.run_server(debug=True)