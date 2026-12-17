from __future__ import annotations

from io import BytesIO
from pathlib import Path

import httpx
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

FONT_URL = (
    "https://cdn.jsdelivr.net/gh/senotrusov/dejavu-fonts-ttf@2.37.3/"
    "ttf/DejaVuSans.ttf"
)
FONT_NAME = "AVERO-DejaVu"
NAVY = colors.HexColor("#111827")
BLUE = colors.HexColor("#5267D8")
MUTED = colors.HexColor("#64748B")
PALE = colors.HexColor("#F1F4FA")


async def _register_font() -> None:
    if FONT_NAME in pdfmetrics.getRegisteredFontNames():
        return

    candidates = (
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        Path("/usr/share/fonts/dejavu/DejaVuSans.ttf"),
    )
    font_path = next((path for path in candidates if path.exists()), None)

    if font_path is None:
        async with httpx.AsyncClient(timeout=20, follow_redirects=True) as client:
            response = await client.get(FONT_URL)
            response.raise_for_status()
            font_bytes = response.content
        font_path = Path("/tmp/avero-dejavu-sans.ttf")
        font_path.write_bytes(font_bytes)

    pdfmetrics.registerFont(TTFont(FONT_NAME, str(font_path)))


async def build_project_profile_pdf(support_url: str = "") -> bytes:
    """Create a customer-facing AVERO store brochure."""
    await _register_font()

    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4, rightMargin=21 * mm, leftMargin=21 * mm,
        topMargin=23 * mm, bottomMargin=20 * mm,
        title="AVERO — магазин смартфонов", author="AVERO",
        subject="Информация для покупателей AVERO",
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="AveroHero", fontName=FONT_NAME, fontSize=34, leading=40,
        textColor=NAVY, alignment=TA_CENTER, spaceAfter=2 * mm,
    ))
    styles.add(ParagraphStyle(
        name="AveroTag", fontName=FONT_NAME, fontSize=10, leading=15,
        textColor=BLUE, alignment=TA_CENTER, spaceAfter=8 * mm,
    ))
    styles.add(ParagraphStyle(
        name="AveroH", fontName=FONT_NAME, fontSize=14, leading=19,
        textColor=NAVY, spaceBefore=5 * mm, spaceAfter=2 * mm,
    ))
    styles.add(ParagraphStyle(
        name="AveroP", fontName=FONT_NAME, fontSize=9.2, leading=15,
        textColor=colors.HexColor("#263244"), spaceAfter=2.5 * mm,
    ))
    styles.add(ParagraphStyle(
        name="AveroCallout", fontName=FONT_NAME, fontSize=9.2, leading=15,
        textColor=colors.HexColor("#23345A"),
        backColor=colors.HexColor("#EEF2FF"), borderColor=colors.HexColor("#D9E0FF"),
        borderWidth=.7, borderPadding=10, spaceBefore=3 * mm, spaceAfter=4 * mm,
    ))
    styles.add(ParagraphStyle(
        name="AveroTiny", fontName=FONT_NAME, fontSize=7.5, leading=11,
        textColor=MUTED,
    ))

    story = [
        Spacer(1, 13 * mm),
        Paragraph("AVERO", styles["AveroHero"]),
        Paragraph("СМАРТФОНЫ · ВЫБОР · ПОКУПКА · ПОДДЕРЖКА", styles["AveroTag"]),
        HRFlowable(width="100%", thickness=1.5, color=BLUE, spaceAfter=7 * mm),
        Paragraph(
            "<b>Добро пожаловать в AVERO.</b><br/>"
            "Мы развиваем удобное пространство для выбора смартфонов: "
            "с понятным каталогом, вариантами моделей и конфигураций, "
            "оформлением заказа через Telegram и поддержкой на каждом этапе.",
            styles["AveroCallout"],
        ),
        Paragraph("Наш подход", styles["AveroH"]),
        Paragraph(
            "Мы стремимся сделать покупку смартфона понятной: показать доступные модели, "
            "память, цвет и цену, помочь разобраться с выбором и ответить на вопросы до оформления заказа. "
            "Актуальные сведения о конкретном устройстве отображаются в его карточке или уточняются "
            "у поддержки перед оплатой.",
            styles["AveroP"],
        ),
        Paragraph("Как оформить покупку", styles["AveroH"]),
        Paragraph(
            "<b>01 · Выберите смартфон.</b> Откройте каталог AVERO и найдите подходящую модель.<br/>"
            "<b>02 · Уточните детали.</b> Проверьте конфигурацию, состояние устройства, комплектацию, "
            "наличие и условия доставки.<br/>"
            "<b>03 · Подтвердите заказ.</b> Перед оплатой ознакомьтесь с итоговой стоимостью "
            "и согласованными условиями покупки.<br/>"
            "<b>04 · Получите поддержку.</b> Если возник вопрос по заказу, обратитесь через кнопку "
            "«Поддержка» в боте.",
            styles["AveroP"],
        ),
        Paragraph("Покупка б/у смартфона", styles["AveroH"]),
        Paragraph(
            "Для устройств с пробегом особенно важно заранее уточнить фактическое состояние экрана и корпуса, "
            "работу Face ID или биометрии, камер, динамиков и кнопок, состояние аккумулятора, "
            "историю ремонта, IMEI и комплект поставки. Не полагайтесь только на название модели "
            "или фотографии — запросите подтверждение состояния конкретного экземпляра до оплаты.",
            styles["AveroP"],
        ),
        Paragraph("Связь и помощь", styles["AveroH"]),
        Paragraph(
            "Команда AVERO принимает обращения по вопросам ассортимента, оформления заказа "
            "и работы магазина через кнопку «Поддержка» в Telegram-боте."
            + (f"<br/>Канал поддержки: {support_url}" if support_url and support_url != "https://t.me/" else ""),
            styles["AveroP"],
        ),
        Paragraph("Наши принципы", styles["AveroH"]),
        Paragraph(
            "• Понятная информация о товаре до оплаты.<br/>"
            "• Возможность задать вопросы перед оформлением заказа.<br/>"
            "• Прозрачное согласование цены, доставки и условий покупки.<br/>"
            "• Внимательное отношение к обращениям покупателей.",
            styles["AveroP"],
        ),
        Spacer(1, 5 * mm),
        HRFlowable(width="100%", thickness=.6, color=colors.HexColor("#D8DFEA")),
        Spacer(1, 3 * mm),
        Paragraph(
            "AVERO · Информация для покупателей<br/>"
            "Порядок оплаты, доставки, возврата и иные условия конкретной покупки "
            "сообщаются покупателю до подтверждения заказа. Эта презентация не заменяет "
            "условия конкретного заказа или обязательные документы продавца.",
            styles["AveroTiny"],
        ),
    ]

    def draw_page(canvas, document):
        canvas.saveState()
        width, height = A4
        canvas.setFillColor(NAVY)
        canvas.setFont(FONT_NAME, 8)
        canvas.drawString(21 * mm, height - 12 * mm, "AVERO")
        canvas.setFillColor(MUTED)
        canvas.setFont(FONT_NAME, 7)
        canvas.drawRightString(width - 21 * mm, 10 * mm, f"AVERO · {document.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=draw_page, onLaterPages=draw_page)
    return buffer.getvalue()
