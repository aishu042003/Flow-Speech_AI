from pathlib import Path
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors


def create_report(data):

    output_dir = Path("reports")

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    filename = (
        f"Flow_Speech_Report_"
        f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    )

    output_path = output_dir / filename

    document = SimpleDocTemplate(
        str(output_path),
        pagesize=A4
    )

    styles = getSampleStyleSheet()

    story = []

    story.append(
        Paragraph(
            "Flow Speech AI - Analysis Report",
            styles["Title"]
        )
    )

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            f"Filename: {data.get('filename', 'Unknown')}",
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 10))

    story.append(
        Paragraph(
            f"Language: {data.get('language', 'Unknown')}",
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "Conversation Summary",
            styles["Heading2"]
        )
    )

    story.append(
        Paragraph(
            str(data.get("summary", "Not available")),
            styles["BodyText"]
        )
    )

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "Full Transcript",
            styles["Heading2"]
        )
    )

    transcript = data.get("transcript", "")

    for line in transcript.splitlines():

        story.append(
            Paragraph(
                line.replace("&", "&amp;")
                    .replace("<", "&lt;")
                    .replace(">", "&gt;"),
                styles["BodyText"]
            )
        )

        story.append(Spacer(1, 5))

    story.append(Spacer(1, 15))

    story.append(
        Paragraph(
            "Conversation Analytics",
            styles["Heading2"]
        )
    )

    insights = data.get("conversation", {})

    if isinstance(insights, dict):

        table_data = [["Metric", "Value"]]

        for key, value in insights.items():

            table_data.append([
                str(key),
                str(value)
            ])

        table = Table(
            table_data,
            colWidths=[180, 260]
        )

        table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 7),
                ("VALIGN", (0, 0), (-1, -1), "TOP")
            ])
        )

        story.append(table)

    document.build(story)

    return str(output_path)