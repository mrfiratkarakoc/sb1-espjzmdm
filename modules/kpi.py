from dash import html
import pandas as pd


def compute_kpis(df, tutar_kolon):
    """KPI değerlerini hesapla"""
    kpis = {}

    try:
        df[tutar_kolon] = pd.to_numeric(df[tutar_kolon], errors='coerce')

        kpis['toplam_tutar'] = df[tutar_kolon].sum()
        kpis['ortalama_tutar'] = df[tutar_kolon].mean()
        kpis['maksimum_tutar'] = df[tutar_kolon].max()
        kpis['islem_sayisi'] = len(df)
        kpis['pozitif_islem'] = len(df[df[tutar_kolon] > 0])
        kpis['negatif_islem'] = len(df[df[tutar_kolon] < 0])

    except Exception as e:
        print(f"KPI hesaplaması hatası: {str(e)}")
        kpis = {
            'toplam_tutar': 0,
            'ortalama_tutar': 0,
            'maksimum_tutar': 0,
            'islem_sayisi': 0,
            'pozitif_islem': 0,
            'negatif_islem': 0,
        }

    return kpis


def build_kpi_boxes(kpi_values):
    """KPI kutularını oluştur"""
    return html.Div(
        className="kpi-container",
        children=[
            html.Div(
                className="kpi-box",
                children=[
                    html.H4("Toplam Tutar"),
                    html.P(f"₺{kpi_values.get('toplam_tutar', 0):,.2f}")
                ]
            ),
            html.Div(
                className="kpi-box",
                children=[
                    html.H4("Ortalama"),
                    html.P(f"₺{kpi_values.get('ortalama_tutar', 0):,.2f}")
                ]
            ),
            html.Div(
                className="kpi-box",
                children=[
                    html.H4("Maksimum"),
                    html.P(f"₺{kpi_values.get('maksimum_tutar', 0):,.2f}")
                ]
            ),
            html.Div(
                className="kpi-box",
                children=[
                    html.H4("İşlem Sayısı"),
                    html.P(f"{kpi_values.get('islem_sayisi', 0)}")
                ]
            ),
            html.Div(
                className="kpi-box",
                children=[
                    html.H4("Gelen"),
                    html.P(f"{kpi_values.get('pozitif_islem', 0)}")
                ]
            ),
            html.Div(
                className="kpi-box",
                children=[
                    html.H4("Giden"),
                    html.P(f"{kpi_values.get('negatif_islem', 0)}")
                ]
            ),
        ]
    )
