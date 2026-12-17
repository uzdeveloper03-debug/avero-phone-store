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
    """Build an informational project profile; it is not a company registration document."""
    await _register_font()

    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=22 * mm,
        bottomMargin=20 * mm,
        title="AVERO — профиль проекта",
        author="AVERO",
        subject="Информационный профиль проекта AVERO",
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="AveroTitle",
        fontName=FONT_NAME,
        fontSize=30,
        leading=36,
        textColor=NAVY,
        alignment=TA_CENTER,
        spaceAfter=3 * mm,
    ))
    styles.add(ParagraphStyle(
        name="AveroSubtitle",
        fontName=FONT_NAME,
        fontSize=10,
        leading=15,
        textColor=MUTED,
        alignment=TA_CENTER,
        spaceAfter=7 * mm,
    ))
    styles.add(ParagraphStyle(
        name="AveroHeading",
        fontName=FONT_NAME,
        fontSize=13,
        leading=18,
        textColor=NAVY,
        spaceBefore=5 * mm,
        spaceAfter=2 * mm,
    ))
    styles.add(ParagraphStyle(
        name="AveroBody",
        fontName=FONT_NAME,
        fontSize=9,
        leading=14,
        textColor=colors.HexColor("#263244"),
        alignment=TA_LEFT,
        spaceAfter=2 * mm,
    ))
    styles.add(ParagraphStyle(
        name="AveroSmall",
        fontName=FONT_NAME,
        fontSize=7.5,
        leading=11,
        textColor=MUTED,
        spaceAfter=1 * mm,
    ))
    styles.add(ParagraphStyle(
        name="AveroStatus",
        fontName=FONT_NAME,
        fontSize=9,
        leading=14,
        textColor=colors.HexColor("#7C3E12"),
        backColor=colors.HexColor("#FFF5E7"),
        borderColor=colors.HexColor("#F2D3A6"),
        borderWidth=0.6,
        borderPadding=8,
        spaceBefore=3 * mm,
        spaceAfter=4 * mm,
    ))

    story = [
        Spacer(1, 12 * mm),
        Paragraph("AVERO", styles["AveroTitle"]),
        Paragraph("ПРОФИЛЬ ПРОЕКТА · ИНФОРМАЦИОННЫЙ ДОКУМЕНТ", styles["AveroSubtitle"]),
        HRFlowable(width="100%", thickness=1.2, color=BLUE, spaceBefore=1 * mm, spaceAfter=6 * mm),
        Paragraph(
            "<b>Статус проекта:</b> AVERO развивается как онлайн-проект по продаже смартфонов. "
            "По состоянию на 17 декабря 2026 года юридическое лицо ООО «AVERO» ещё не зарегистрировано. "
            "Деятельность проекта ведётся физическим лицом.",
            styles["AveroStatus"],
        ),
        Paragraph("1. О проекте", styles["AveroHeading"]),
        Paragraph(
            "AVERO — цифровой проект в сфере смартфонов, ориентированный на удобный выбор устройств "
            "и взаимодействие с покупателями через Telegram-бот и мини-приложение. "
            "Основной фокус проекта — понятная информация о товарах, удобное оформление обращений "
            "и развитие клиентской поддержки.",
            styles["AveroBody"],
        ),
        Paragraph("2. Направления деятельности", styles["AveroHeading"]),
        Paragraph(
            "• Онлайн-каталог смартфонов и оформление заказов через цифровые каналы.<br/>"
            "• Консультации и поддержка покупателей.<br/>"
            "• Развитие площадки для размещения смартфонов сторонними продавцами — планируемое направление.",
            styles["AveroBody"],
        ),
        Paragraph("3. Планируемая безопасная сделка", styles["AveroHeading"]),
        Paragraph(
            "AVERO рассматривает запуск механизма, при котором покупатель оплачивает устройство, "
            "продавец отправляет его, покупатель проверяет соответствие описанию, а затем продавцу "
            "перечисляется оплата за вычетом согласованной комиссии. Порядок удержания, возврата и "
            "перевода денежных средств будет запущен только после юридического оформления бизнеса "
            "и согласования законной платёжной инфраструктуры. На дату документа эта функция "
            "<b>не заявляется как действующая услуга</b>.",
            styles["AveroBody"],
        ),
        Paragraph("4. Организационный статус", styles["AveroHeading"]),
    ]

    rows = [
        [Paragraph("<b>Планируемая форма</b>", styles["AveroBody"]),
         Paragraph("Общество с ограниченной ответственностью (ООО)", styles["AveroBody"])],
        [Paragraph("<b>Планируемое название</b>", styles["AveroBody"]),
         Paragraph("AVERO", styles["AveroBody"])],
        [Paragraph("<b>Структура владения</b>", styles["AveroBody"]),
         Paragraph("Планируется один учредитель с долей 100%", styles["AveroBody"])],
        [Paragraph("<b>Директор</b>", styles["AveroBody"]),
         Paragraph("Планируется назначение единственного учредителя", styles["AveroBody"])],
        [Paragraph("<b>Уставный капитал</b>", styles["AveroBody"]),
         Paragraph("Размер пока не определён", styles["AveroBody"])],
        [Paragraph("<b>Юридический адрес</b>", styles["AveroBody"]),
         Paragraph("Не подтверждён и не указан", styles["AveroBody"])],
        [Paragraph("<b>Регистрационные реквизиты</b>", styles["AveroBody"]),
         Paragraph("Ещё не присвоены", styles["AveroBody"])],
    ]
    table = Table(rows, colWidths=[55 * mm, 105 * mm], hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PALE),
        ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#D8DFEA")),
        ("INNERGRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D8DFEA")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.extend([
        table,
        Paragraph("5. Связь с AVERO", styles["AveroHeading"]),
        Paragraph(
            "По вопросам работы проекта обращайтесь через кнопку «Поддержка» в официальном Telegram-боте AVERO."
            + (f" Дополнительный канал: {support_url}" if support_url and support_url != "https://t.me/" else ""),
            styles["AveroBody"],
        ),
        Paragraph("6. Важное юридическое уведомление", styles["AveroHeading"]),
        Paragraph(
            "Этот файл является информационным описанием проекта AVERO. Он не является свидетельством "
            "о государственной регистрации, выпиской из реестра, лицензией, публичной офертой, "
            "договором, банковской гарантией или подтверждением статуса юридического лица. "
            "Документ не подтверждает регистрацию ООО «AVERO»: на указанную дату такое ООО ещё не создано. "
            "Юридические обязательства по будущим услугам будут определяться отдельными договорами "
            "и опубликованными правилами после надлежащего оформления деятельности.",
            styles["AveroBody"],
        ),
        Spacer(1, 5 * mm),
        HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#D8DFEA")),
        Paragraph(
            "Дата подготовки: 17 декабря 2026 года · Версия 1.0<br/>"
            "Шрифт: DejaVu Sans (DejaVu Fonts, свободная лицензия).",
            styles["AveroSmall"],
        ),
    ])

    def draw_page(canvas, document):
        canvas.saveState()
        width, height = A4
        canvas.setFillColor(NAVY)
        canvas.setFont(FONT_NAME, 8)
        canvas.drawString(20 * mm, height - 12 * mm, "AVERO")
        canvas.setFillColor(MUTED)
        canvas.setFont(FONT_NAME, 7)
        canvas.drawRightString(width - 20 * mm, 10 * mm, f"Информационный профиль · {document.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=draw_page, onLaterPages=draw_page)
    return buffer.getvalue()
