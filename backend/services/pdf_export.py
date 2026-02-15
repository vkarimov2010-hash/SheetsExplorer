"""
Экспорт таблицы, анализа и диаграмм в PDF с поддержкой кириллицы.
"""
import os
import io
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# Регистрация шрифта с кириллицей
_CYRILLIC_FONT = "CyrillicFont"
_registered = False


def _register_cyrillic_font():
    global _registered
    if _registered:
        return
    candidates = [
        os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts", "arial.ttf"),
        os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts", "times.ttf"),
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if os.path.isfile(path):
            try:
                pdfmetrics.registerFont(TTFont(_CYRILLIC_FONT, path))
                _registered = True
                return
            except Exception:
                continue
    # Fallback: ReportLab's Helvetica (кириллица не отобразится, но PDF создастся)
    _registered = True


def _format_analysis(analysis_dict: dict) -> str:
    """Форматирует результат анализа в текст для PDF."""
    lines = []
    if analysis_dict.get("dtypes"):
        lines.append("Типы колонок и пропуски:")
        for col, info in analysis_dict["dtypes"].items():
            lines.append(f"  {col}: тип {info.get('dtype', '')}, заполнено {info.get('count', 0)}, пропусков {info.get('missing', 0)}")
    if analysis_dict.get("describe"):
        lines.append("")
        lines.append("Статистика по числовым колонкам (count, mean, min, max):")
        for col, stats in analysis_dict["describe"].items():
            lines.append(f"  {col}: count={stats.get('count')}, mean={stats.get('mean')}, min={stats.get('min')}, max={stats.get('max')}")
    if analysis_dict.get("pivot") and analysis_dict["pivot"].get("rows"):
        p = analysis_dict["pivot"]
        lines.append("")
        lines.append(f"Сводка по {p.get('group_column', '')} и {p.get('agg_column', '')}.")
    return "\n".join(lines) or "Нет данных для анализа."


def build_pdf(
    df: pd.DataFrame,
    analysis_dict: dict,
    chart_images: list[bytes],
    table_rows: int = 100,
    ai_answer: str = "",
    ai_provider: str = "",
) -> bytes:
    """
    Собирает PDF: таблица, анализ, ответ нейросети (если передан), диаграммы.
    chart_images — список байтов PNG.
    """
    analysis_text = _format_analysis(analysis_dict)
    _register_cyrillic_font()
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        rightMargin=1.5 * cm,
        leftMargin=1.5 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
    )
    custom = ParagraphStyle(
        name="CyrillicBody",
        fontName=_CYRILLIC_FONT,
        fontSize=10,
        leading=12,
    )
    title_style = ParagraphStyle(
        name="CyrillicTitle",
        fontName=_CYRILLIC_FONT,
        fontSize=14,
        leading=16,
    )
    story = []

    # Заголовок
    story.append(Paragraph("SheetsExplorer — экспорт", title_style))
    story.append(Spacer(1, 12))

    # Таблица (если table_rows > 0)
    if table_rows > 0 and df is not None and not df.empty:
        story.append(Paragraph("Таблица данных", title_style))
        story.append(Spacer(1, 6))
        slice_df = df.head(table_rows)
        cols = list(slice_df.columns)
        data = [cols] + slice_df.fillna("").values.tolist()
        for i, row in enumerate(data):
            data[i] = [str(cell)[:50] for cell in row]
        t = Table(data, repeatRows=1)
        t.setStyle(
            TableStyle(
                [
                    ("FONTNAME", (0, 0), (-1, -1), _CYRILLIC_FONT),
                    ("FONTSIZE", (0, 0), (-1, -1), 8),
                    ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ]
            )
        )
        story.append(t)
        story.append(Spacer(1, 16))

    # Анализ
    story.append(Paragraph("Анализ", title_style))
    story.append(Spacer(1, 6))
    for line in analysis_text.split("\n"):
        if line.strip():
            story.append(Paragraph(line.replace("<", "&lt;").replace(">", "&gt;"), custom))
    story.append(Spacer(1, 16))

    # Ответ нейросети
    if ai_answer and ai_answer.strip():
        story.append(Paragraph("Ответ нейросети" + (f" ({ai_provider})" if ai_provider else ""), title_style))
        story.append(Spacer(1, 6))
        safe_text = ai_answer.strip().replace("<", "&lt;").replace(">", "&gt;")
        for line in safe_text.split("\n"):
            if line.strip():
                story.append(Paragraph(line, custom))
        story.append(Spacer(1, 16))

    # Диаграммы
    for i, img_bytes in enumerate(chart_images):
        if not img_bytes:
            continue
        story.append(Paragraph(f"Диаграмма {i + 1}", title_style))
        story.append(Spacer(1, 6))
        img = Image(io.BytesIO(img_bytes), width=14 * cm, height=10 * cm)
        story.append(img)
        story.append(Spacer(1, 12))

    doc.build(story)
    buf.seek(0)
    return buf.read()
