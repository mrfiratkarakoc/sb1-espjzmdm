import pandas as pd
import io
from datetime import datetime
import re


def dataframe_to_excel_bytes(df):
    """DataFrame'i Excel bytes olarak dönüştür"""
    try:
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Veriler', index=False)
        output.seek(0)
        return output.getvalue()
    except Exception as e:
        print(f"Excel dışa aktarım hatası: {str(e)}")
        return None


def dataframe_to_pdf_bytes(df):
    """DataFrame'i PDF bytes olarak dönüştür"""
    try:
        output = io.BytesIO()

        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib import colors

        doc = SimpleDocTemplate(output, pagesize=letter)
        elements = []

        styles = getSampleStyleSheet()
        title = Paragraph("Banka İşlemleri Raporu", styles['Title'])
        elements.append(title)
        elements.append(Spacer(1, 12))

        data = [list(df.columns)] + df.values.tolist()
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        elements.append(table)

        doc.build(elements)
        output.seek(0)
        return output.getvalue()
    except Exception as e:
        print(f"PDF dışa aktarım hatası: {str(e)}")
        return None


def safe_filename(filename):
    """Dosya adını güvenli hale getir"""
    filename = filename or "rapor"
    filename = re.sub(r'[^\w\s-]', '', filename)
    filename = re.sub(r'[\s]+', '_', filename)
    filename = filename[:50]

    if not filename:
        filename = f"rapor_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    return filename
