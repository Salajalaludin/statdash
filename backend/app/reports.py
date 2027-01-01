import base64
from io import BytesIO
from xml.sax.saxutils import escape

from docx import Document
from docx.shared import Inches, Pt
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Image as ReportImage, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from .config import settings
from .schemas import ReportConfig


_TABLE_CELL_STYLE = ParagraphStyle("TableCell", fontSize=7, leading=8, splitLongWords=True)
_TABLE_HEADER_STYLE = ParagraphStyle("TableHeader", parent=_TABLE_CELL_STYLE, textColor=colors.white)


def _fmt(value):
    if value is None:
        return "—"
    if isinstance(value, float):
        return f"{value:,.4g}"
    return f"{value:,}" if isinstance(value, int) else str(value)


_FILTER_WORDS = {
    "eq": "is", "neq": "is not", "in": "is one of", "not_in": "is not one of", "gt": ">", "gte": "≥",
    "lt": "<", "lte": "≤", "between": "between", "is_missing": "is missing", "not_missing": "is not missing",
}


def describe_filter(spec: dict) -> str:
    word = _FILTER_WORDS[spec["operator"]]
    if spec["operator"] in {"is_missing", "not_missing"}:
        return f"{spec['column']} {word}"
    if spec["operator"] == "between":
        low, high = (spec.get("values") or [None, None])[:2]
        return f"{spec['column']} between {low} and {high}"
    if spec["operator"] in {"in", "not_in"}:
        return f"{spec['column']} {word} {', '.join(str(v) for v in spec.get('values') or [])}"
    return f"{spec['column']} {word} {spec.get('value')}"


def _filter_rows(analysis: dict) -> list[list]:
    summary = analysis.get("filter")
    if not summary:
        return []
    rows = [["Rows analysed", f"{summary['rowsAfter']:,} of {summary['rowsBefore']:,} (filtered)"]]
    rows += [[f"Filter {index}", describe_filter(spec)] for index, spec in enumerate(summary["conditions"], 1)]
    return rows


def _p(value, sign: bool = False) -> str:
    """Return "0.031" or "< 0.001"; with sign, "= 0.031" or "< 0.001" for use after "p"."""
    if value is None:
        return "—"
    return "< 0.001" if value < 0.001 else f"{'= ' if sign else ''}{value:.3f}"


def _normality_rows(analysis: dict) -> list[list]:
    rows = [["Column", "Tested n", "W", "p-value", "α", "Decision"]]
    return rows + [
        [item["column"], item.get("tested_n", "—"), _fmt(item.get("statistic")), _p(item.get("p_value")),
         _fmt(item.get("alpha")), item.get("decision", "Not eligible")]
        for item in analysis["normality"]
    ]


def _correlation_rows(analysis: dict) -> list[list]:
    rows = [["Variable pair", "Coefficient", "p-value", "Pairwise n"]]
    return rows + [
        [f"{item['left']} / {item['right']}", _fmt(item["coefficient"]), _p(item["p_value"]), item["n"]]
        for item in analysis["correlation"]["relationships"]
    ]


def comparison_summary(item: dict) -> str:
    """One sentence a reader can quote: test, statistic, p, effect, n."""
    df = item.get("df") or []
    df_text = "(" + ", ".join(f"{d:.3g}" for d in df) + ")" if df else ""
    text = f"{item['methodLabel']}: {item['statisticLabel']}{df_text} = {item['statistic']:.3f}, p {_p(item['pValue'], sign=True)}"
    if item.get("pAdjusted") is not None:
        text += f" (adjusted p {_p(item['pAdjusted'], sign=True)})"
    effect = item.get("effect")
    if effect:
        text += f"; {effect['name']} = {effect['value']:.2f}"
        if effect.get("lower") is not None:
            text += f" [{effect['lower']:.2f}, {effect['upper']:.2f}]"
        if effect.get("magnitude"):
            text += f" ({effect['magnitude']})"
    return text + f"; n = {item['n']:,}."


def difference_text(item: dict) -> str | None:
    d = item.get("difference")
    if not d:
        return None
    text = f"{d['label']}: {_fmt(d['estimate'])}"
    return text + (f", CI {_interval(d['lower'], d['upper'])}" if d.get("lower") is not None else "")


def testing_note(analysis: dict) -> str | None:
    testing = analysis.get("multipleTesting") or {}
    if testing.get("tests", 0) > 1 and testing.get("method") != "none":
        name = "Holm" if testing["method"] == "holm" else "Benjamini–Hochberg"
        return f"p-values are adjusted across {testing['tests']} tests ({name})."
    return None


def _comparison_tables(item: dict) -> tuple[list[list], list[list]]:
    level = f"{item['level'] * 100:g}%"
    groups = [["Group", "n", "Mean", f"Mean {level} CI", "SD", "Median", "Q1–Q3"]] + [
        [g["label"], g["n"], _fmt(g["mean"]), _interval(g.get("meanLower"), g.get("meanUpper")),
         _fmt(g["sd"]), _fmt(g["median"]), f"{_fmt(g['q1'])}–{_fmt(g['q3'])}"]
        for g in item["groups"]
    ]
    posthoc = []
    if item.get("posthoc"):
        posthoc = [["Pair", item["posthoc"][0]["statisticLabel"], "p", "Holm p", "Estimate"]] + [
            [f"{p['a']} vs {p['b']}", _fmt(p["statistic"]), _p(p["pValue"]), _p(p.get("pAdjusted")), _fmt(p.get("estimate"))]
            for p in item["posthoc"]
        ]
    return groups, posthoc


def crosstab_summary(item: dict) -> str:
    if item["method"] == "fisher":
        text = f"{item['methodLabel']}: p {_p(item['pValue'], sign=True)}"
    else:
        text = f"{item['methodLabel']}: χ²({item['df'][0]:g}) = {item['statistic']:.3f}, p {_p(item['pValue'], sign=True)}"
    if item.get("pAdjusted") is not None:
        text += f" (adjusted p {_p(item['pAdjusted'], sign=True)})"
    effect = item["effect"]
    text += f"; {effect['name']} = {effect['value']:.2f} ({effect['magnitude']})"
    odds = item.get("oddsRatio")
    if odds:
        text += f"; odds ratio = {_fmt(odds['estimate'])} [{_fmt(odds['lower'])}, {_fmt(odds['upper'])}]"
    return text + f"; n = {item['n']:,}."


def _crosstab_rows(item: dict) -> list[list]:
    header = [f"{item['row']} \\ {item['column']}"] + item["columnLevels"] + ["Total"]
    rows = [header]
    for label, counts, total in zip(item["rowLevels"], item["counts"], item["rowTotals"]):
        rows.append([label] + [f"{c:,} ({c / total:.0%})" if total else f"{c:,}" for c in counts] + [f"{total:,}"])
    rows.append(["Total"] + [f"{t:,}" for t in item["columnTotals"]] + [f"{item['n']:,}"])
    return rows


def regression_summary(item: dict) -> str:
    text = f"Linear regression of {item['outcome']}: R² = {item['rSquared']:.3f}, adjusted R² = {item['adjRSquared']:.3f}"
    if item.get("fStatistic") is not None:
        df1, df2 = item["df"]
        text += f", F({df1:g}, {df2:g}) = {item['fStatistic']:.3f}, p {_p(item['pValue'], sign=True)}"
    return text + f"; residual SE = {_fmt(item['residualSE'])}; n = {item['n']:,}."


def _regression_rows(item: dict) -> list[list]:
    level = f"{item['level'] * 100:g}%"
    rows = [["Term", "Estimate", f"{level} CI", "SE", "t", "p", "Std. β", "VIF"]]
    for term in item["terms"]:
        rows.append([term["term"], _fmt(term["estimate"]), _interval(term["lower"], term["upper"]), _fmt(term["se"]),
                     _fmt(term.get("t")), _p(term.get("pValue")), _fmt(term.get("standardized")), _fmt(term.get("vif"))])
    return rows


def regression_notes(item: dict) -> list[str]:
    notes = []
    if item.get("references"):
        notes.append("Reference levels: " + "; ".join(f"{k} = {v}" for k, v in item["references"].items()) + ".")
    if item.get("residualShapiroP") is not None:
        notes.append(f"Shapiro–Wilk on residuals: p {_p(item['residualShapiroP'], sign=True)}.")
    notes.append("Coefficient p-values are not adjusted for multiple testing.")
    return notes + list(item.get("warnings") or [])


def _interval(low, high):
    return "—" if low is None or high is None else f"{_fmt(low)} to {_fmt(high)}"


def _interval_rows(analysis: dict) -> tuple[str, list[list]]:
    intervals = analysis.get("intervals") or []
    level = f"{intervals[0]['level'] * 100:g}%" if intervals else ""
    rows = [[
        item["column"], item["n"], _fmt(item["mean"]), _interval(item.get("meanLower"), item.get("meanUpper")),
        _fmt(item["median"]), _interval(item.get("medianLower"), item.get("medianUpper")),
    ] for item in intervals]
    return level, rows


def _pdf_cell_text(value):
    text = _fmt(value)
    return f"{text[:10]}<br/>{text[11:]}" if len(text) >= 19 and text[4:5] == "-" and text[7:8] == "-" and text[10:11] == "T" else text


def _table(rows, widths=None, repeat=1):
    wrapped_rows = [
        [Paragraph(_pdf_cell_text(value), _TABLE_HEADER_STYLE if index < repeat else _TABLE_CELL_STYLE) for value in row]
        for index, row in enumerate(rows)
    ]
    table = Table(wrapped_rows, repeatRows=repeat, colWidths=widths)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#173D35")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), .35, colors.HexColor("#D8E0DC")),
        ("FONTSIZE", (0, 0), (-1, -1), 7), ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F6F8F6")]),
        ("PADDING", (0, 0), (-1, -1), 4),
    ]))
    return table


def _histogram_png(histogram: list[dict], label: str) -> BytesIO:
    image = Image.new("RGB", (1200, 520), "white")
    draw = ImageDraw.Draw(image)
    draw.text((65, 28), label, fill="#173D35", font=ImageFont.load_default(size=24))
    left, top, right, bottom = 65, 85, 1140, 440
    draw.line((left, bottom, right, bottom), fill="#83918D", width=2)
    maximum = max((item["count"] for item in histogram), default=1)
    width = (right - left) / max(1, len(histogram))
    for index, item in enumerate(histogram):
        height = (bottom - top) * item["count"] / maximum
        x0 = left + index * width
        draw.rectangle((x0, bottom - height, x0 + max(2, width - 3), bottom), fill="#219B80")
    if histogram:
        axis_font = ImageFont.load_default(size=18)
        draw.text((left, bottom + 20), _fmt(histogram[0]["start"]), fill="#667873", font=axis_font)
        draw.text((right - 90, bottom + 20), _fmt(histogram[-1]["end"]), fill="#667873", font=axis_font)
    output = BytesIO()
    image.save(output, format="PNG", optimize=True)
    output.seek(0)
    return output


def _logo_bytes(data_url: str | None) -> BytesIO | None:
    if not data_url:
        return None
    try:
        content = base64.b64decode(data_url.split(",", 1)[1], validate=True)
    except (ValueError, TypeError):
        return None
    if len(content) > 1_000_000 or not content.startswith((b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff")):
        return None
    return BytesIO(content)


def render_pdf(analysis: dict, report: ReportConfig) -> bytes:
    profile = analysis["profile"]; sections = set(report.includedSections); output = BytesIO()
    doc = SimpleDocTemplate(output, pagesize=A4, rightMargin=16*mm, leftMargin=16*mm, topMargin=17*mm, bottomMargin=17*mm)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], fontSize=27, leading=33, textColor=colors.HexColor("#173D35"), alignment=TA_CENTER, spaceAfter=10))
    styles.add(ParagraphStyle(name="Muted", parent=styles["BodyText"], fontSize=8.5, textColor=colors.HexColor("#667873"), leading=13))
    organization = escape(report.organization or "StatDash")
    story = [Spacer(1, 25*mm)]
    logo = _logo_bytes(report.logoDataUrl)
    if logo:
        story += [ReportImage(logo, width=38*mm, height=38*mm, kind="proportional"), Spacer(1, 5*mm)]
    story += [Paragraph(organization.upper(), styles["Heading3"]), Paragraph(escape(report.title), styles["CoverTitle"]), Paragraph(escape(report.subtitle), styles["Heading2"]), Spacer(1, 10*mm)]
    story += [Paragraph(f"Generated {escape(profile['analyzedAt'])} · StatDash v{settings.app_version}", styles["Muted"]), PageBreak()]
    if "metadata" in sections:
        story += [Paragraph("Dataset metadata", styles["Heading1"]), Paragraph("Automated exploratory analysis. Findings require contextual review and do not replace expert judgment.", styles["Muted"]), Spacer(1, 4*mm)]
        meta = [["Rows", f"{profile['rows']:,}"], ["Columns", profile["columns"]], ["Missing cells", f"{profile['missingCells']:,}"], ["Duplicate rows", f"{profile['duplicates']:,}"], ["Memory estimate", profile["memory"]], ["Source", escape(profile["filename"])] ]
        meta += [[label, escape(value)] for label, value in _filter_rows(analysis)]
        story += [_table([["Field", "Value"]] + meta, [48*mm, 112*mm]), Spacer(1, 7*mm), Paragraph("Analysis configuration", styles["Heading2"])]
        config_rows = [["Setting", "Value"]] + [[escape(str(key)), escape(str(value))] for key, value in analysis["config"].items() if key != "filters"]
        story += [_table(config_rows, [55*mm, 105*mm]), Spacer(1, 7*mm)]
    if "quality" in sections:
        story.append(Paragraph("Data-quality summary", styles["Heading1"]))
        quality_rows = [["Severity", "Finding", "Detail"]] + [[item["severity"], escape(item["title"]), escape(item["detail"])] for item in profile["warnings"]]
        story += [_table(quality_rows, [20*mm, 43*mm, 97*mm]), Spacer(1, 7*mm)]
    if "types" in sections:
        story.append(Paragraph("Column-type summary", styles["Heading1"]))
        counts: dict[str, int] = {}
        for column in profile["columnsProfile"]:
            counts[column["type"]] = counts.get(column["type"], 0) + 1
        story += [_table([["Semantic type", "Columns"]] + [[escape(key), value] for key, value in sorted(counts.items())], [110*mm, 50*mm]), Spacer(1, 7*mm)]
    if "descriptive" in sections:
        story.append(Paragraph("Descriptive statistics", styles["Heading1"]))
        rows = [["Variable", "Type", "Valid n", "Missing", "Mean", "Median", "Std. dev.", "Min", "Max"]]
        rows += [[escape(c["name"]), c["type"], c["valid"], c["missing"], _fmt(c.get("mean")), _fmt(c.get("median")), _fmt(c.get("std")), _fmt(c.get("min")), _fmt(c.get("max"))] for c in profile["columnsProfile"]]
        story += [_table(rows, [27*mm,26*mm,15*mm,15*mm,17*mm,17*mm,17*mm,16*mm,16*mm]), Spacer(1, 4*mm)]
        level, interval_rows = _interval_rows(analysis)
        if interval_rows:
            story.append(Paragraph(f"Confidence intervals ({level})", styles["Heading2"]))
            header = ["Variable", "n", "Mean", f"Mean {level} CI", "Median", f"Median {level} CI"]
            story += [_table([header] + [[escape(str(r[0]))] + r[1:] for r in interval_rows], [36*mm, 14*mm, 20*mm, 35*mm, 20*mm, 35*mm]),
                      Paragraph("Mean intervals use the t distribution; median intervals use order statistics and cover at least the stated level.", styles["Muted"])]
        story.append(Spacer(1, 7*mm))
    if "missingness" in sections:
        story.append(Paragraph("Missing-value report", styles["Heading1"]))
        rows = [["Column", "Valid", "Missing", "Missing %", "Strategy"]] + [[escape(c["name"]), c["valid"], c["missing"], _fmt(c["missingPct"]), analysis["config"]["missingStrategy"]] for c in profile["columnsProfile"]]
        story += [_table(rows, [50*mm,24*mm,24*mm,24*mm,38*mm]), Spacer(1, 7*mm)]
    if "outliers" in sections:
        eligible = [c for c in profile["columnsProfile"] if c.get("outliers") is not None]
        story.append(Paragraph("Outlier diagnostics", styles["Heading1"]))
        rows = [["Column", "IQR", "Lower fence", "Upper fence", "Outliers", "%"]] + [[escape(c["name"]), _fmt(c.get("iqr")), _fmt(c.get("lowerFence")), _fmt(c.get("upperFence")), _fmt(c.get("outliers")), _fmt(c.get("outlierPct"))] for c in eligible]
        story += [_table(rows, [45*mm,24*mm,29*mm,29*mm,20*mm,13*mm]), Paragraph("The IQR rule is exploratory and does not prove that a value is invalid.", styles["Muted"]), Spacer(1, 7*mm)]
    if "normality" in sections:
        story.append(Paragraph("Normality results", styles["Heading1"]))
        rows = [[escape(_fmt(value)) for value in row] for row in _normality_rows(analysis)]
        story += [_table(rows, [48*mm,23*mm,22*mm,25*mm,17*mm,25*mm]), Paragraph("Tests are interpreted alongside visual diagnostics; failure to reject does not prove normality.", styles["Muted"]), Spacer(1, 6*mm)]
    if "correlation" in sections:
        corr = analysis["correlation"]; story.append(Paragraph(f"Correlation results — {corr['method'].title()}", styles["Heading1"]))
        rows = [[escape(_fmt(value)) for value in row] for row in _correlation_rows(analysis)]
        story += [_table(rows, [82*mm,27*mm,25*mm,26*mm]), Paragraph("Correlation is exploratory and does not establish causation.", styles["Muted"]), Spacer(1, 6*mm)]
    if "comparisons" in sections and analysis.get("comparisons"):
        story.append(Paragraph("Group comparisons", styles["Heading1"]))
        note = testing_note(analysis)
        if note:
            story.append(Paragraph(note, styles["Muted"]))
        for item in analysis["comparisons"]:
            story.append(Paragraph(f"{escape(item['outcome'])} by {escape(item['group'])}", styles["Heading2"]))
            if item["status"] != "ok":
                story += [Paragraph(f"Not run: {escape(item['message'])}", styles["Muted"]), Spacer(1, 4*mm)]
                continue
            groups, posthoc = _comparison_tables(item)
            story += [Paragraph(escape(comparison_summary(item)), styles["BodyText"]), Paragraph(escape(item["selectionReason"]), styles["Muted"]), Spacer(1, 2*mm)]
            story.append(_table([[escape(str(v)) for v in row] for row in groups], [34*mm, 12*mm, 20*mm, 36*mm, 18*mm, 20*mm, 26*mm]))
            difference = difference_text(item)
            if difference:
                story.append(Paragraph(escape(difference), styles["Muted"]))
            if posthoc:
                story += [Spacer(1, 2*mm), _table([[escape(str(v)) for v in row] for row in posthoc], [52*mm, 22*mm, 24*mm, 24*mm, 26*mm])]
            for warning in item.get("warnings") or []:
                story.append(Paragraph(escape(warning), styles["Muted"]))
            story.append(Spacer(1, 5*mm))
    if "crosstabs" in sections and analysis.get("crosstabs"):
        story.append(Paragraph("Cross-tabulations", styles["Heading1"]))
        note = testing_note(analysis)
        if note:
            story.append(Paragraph(note, styles["Muted"]))
        for item in analysis["crosstabs"]:
            story.append(Paragraph(f"{escape(item['row'])} × {escape(item['column'])}", styles["Heading2"]))
            if item["status"] != "ok":
                story += [Paragraph(f"Not run: {escape(item['message'])}", styles["Muted"]), Spacer(1, 4*mm)]
                continue
            rows = _crosstab_rows(item)
            width = 160 / len(rows[0])
            story += [Paragraph(escape(crosstab_summary(item)), styles["BodyText"]), Paragraph(escape(item["selectionReason"]) + " Cells show counts and row percentages.", styles["Muted"]), Spacer(1, 2*mm),
                      _table([[escape(str(v)) for v in row] for row in rows], [width*mm] * len(rows[0]))]
            for warning in item.get("warnings") or []:
                story.append(Paragraph(escape(warning), styles["Muted"]))
            story.append(Spacer(1, 5*mm))
    if "regressions" in sections and analysis.get("regressions"):
        story.append(Paragraph("Linear regression", styles["Heading1"]))
        for item in analysis["regressions"]:
            story.append(Paragraph(f"{escape(item['outcome'])} ~ {escape(' + '.join(item['predictors']))}", styles["Heading2"]))
            if item["status"] != "ok":
                story += [Paragraph(f"Not run: {escape(item['message'])}", styles["Muted"]), Spacer(1, 4*mm)]
                continue
            story += [Paragraph(escape(regression_summary(item)), styles["BodyText"]), Spacer(1, 2*mm),
                      _table([[escape(str(v)) for v in row] for row in _regression_rows(item)], [40*mm, 18*mm, 34*mm, 16*mm, 14*mm, 14*mm, 14*mm, 12*mm])]
            for note in regression_notes(item):
                story.append(Paragraph(escape(note), styles["Muted"]))
            story.append(Spacer(1, 5*mm))
    if "charts" in sections and analysis["distributions"]:
        story.append(Paragraph("Selected charts", styles["Heading1"]))
        for item in analysis["distributions"][:5]:
            story += [ReportImage(_histogram_png(item["histogram"], f"{item['column']} distribution · n={item['valid_n']}"), width=165*mm, height=71.5*mm), Spacer(1, 3*mm)]
    if "limitations" in sections:
        story += [Paragraph("Warnings, limitations, and statistical disclaimer", styles["Heading1"]), Paragraph("This report provides automated exploratory summaries. Results depend on assumptions, data quality, configuration, and missing-data handling. Correlation does not establish causation, normality tests do not prove a distribution, and IQR outliers are not necessarily invalid values.", styles["Muted"])]
    doc.build(story); return output.getvalue()


def render_docx(analysis: dict, report: ReportConfig) -> bytes:
    profile = analysis["profile"]; sections = set(report.includedSections); output = BytesIO(); document = Document()
    section = document.sections[0]; section.top_margin = Inches(.7); section.bottom_margin = Inches(.7)
    logo = _logo_bytes(report.logoDataUrl)
    if logo: document.add_picture(logo, width=Inches(1.25))
    document.add_heading(report.title, 0); document.add_paragraph(report.subtitle, style="Subtitle")
    if report.organization: document.add_paragraph(report.organization)
    document.add_paragraph(f"Generated {profile['analyzedAt']} · StatDash v{settings.app_version}")
    def add_table(headers, rows):
        table = document.add_table(rows=1, cols=len(headers)); table.style = "Light Shading Accent 1"
        for cell, value in zip(table.rows[0].cells, headers): cell.text = str(value)
        for row in rows:
            for cell, value in zip(table.add_row().cells, row): cell.text = _fmt(value)
    if "metadata" in sections:
        document.add_heading("Dataset metadata", 1); add_table(["Field", "Value"], [["Rows", profile["rows"]], ["Columns", profile["columns"]], ["Missing cells", profile["missingCells"]], ["Duplicate rows", profile["duplicates"]], ["Source", profile["filename"]]] + _filter_rows(analysis))
        document.add_heading("Analysis configuration", 2); add_table(["Setting", "Value"], [(key, value) for key, value in analysis["config"].items() if key != "filters"])
    if "quality" in sections:
        document.add_heading("Data-quality summary", 1); add_table(["Severity", "Finding", "Detail"], [[w["severity"], w["title"], w["detail"]] for w in profile["warnings"]])
    if "types" in sections:
        counts: dict[str, int] = {}
        for column in profile["columnsProfile"]: counts[column["type"]] = counts.get(column["type"], 0) + 1
        document.add_heading("Column-type summary", 1); add_table(["Semantic type", "Columns"], sorted(counts.items()))
    if "descriptive" in sections:
        document.add_heading("Descriptive statistics", 1); add_table(["Variable", "Type", "Valid n", "Missing", "Mean", "Median", "Std. dev.", "Min", "Max"], [[c["name"], c["type"], c["valid"], c["missing"], c.get("mean"), c.get("median"), c.get("std"), c.get("min"), c.get("max")] for c in profile["columnsProfile"]])
        level, interval_rows = _interval_rows(analysis)
        if interval_rows:
            document.add_heading(f"Confidence intervals ({level})", 2)
            add_table(["Variable", "n", "Mean", f"Mean {level} CI", "Median", f"Median {level} CI"], interval_rows)
            document.add_paragraph("Mean intervals use the t distribution; median intervals use order statistics and cover at least the stated level.")
    if "missingness" in sections:
        document.add_heading("Missing-value report", 1); add_table(["Column", "Valid", "Missing", "Missing %"], [[c["name"], c["valid"], c["missing"], c["missingPct"]] for c in profile["columnsProfile"]])
    if "outliers" in sections:
        document.add_heading("Outlier diagnostics", 1); add_table(["Column", "IQR", "Lower fence", "Upper fence", "Outliers", "%"], [[c["name"], c.get("iqr"), c.get("lowerFence"), c.get("upperFence"), c.get("outliers"), c.get("outlierPct")] for c in profile["columnsProfile"] if c.get("outliers") is not None])
    if "normality" in sections:
        document.add_heading("Normality results", 1); rows = _normality_rows(analysis); add_table(rows[0], rows[1:])
    if "correlation" in sections:
        document.add_heading("Correlation results", 1); rows = _correlation_rows(analysis); add_table(rows[0], rows[1:])
    if "comparisons" in sections and analysis.get("comparisons"):
        document.add_heading("Group comparisons", 1)
        note = testing_note(analysis)
        if note:
            document.add_paragraph(note)
        for item in analysis["comparisons"]:
            document.add_heading(f"{item['outcome']} by {item['group']}", 2)
            if item["status"] != "ok":
                document.add_paragraph(f"Not run: {item['message']}")
                continue
            groups, posthoc = _comparison_tables(item)
            document.add_paragraph(comparison_summary(item))
            document.add_paragraph(item["selectionReason"])
            add_table(groups[0], groups[1:])
            difference = difference_text(item)
            if difference:
                document.add_paragraph(difference)
            if posthoc:
                add_table(posthoc[0], posthoc[1:])
            for warning in item.get("warnings") or []:
                document.add_paragraph(warning)
    if "crosstabs" in sections and analysis.get("crosstabs"):
        document.add_heading("Cross-tabulations", 1)
        note = testing_note(analysis)
        if note:
            document.add_paragraph(note)
        for item in analysis["crosstabs"]:
            document.add_heading(f"{item['row']} × {item['column']}", 2)
            if item["status"] != "ok":
                document.add_paragraph(f"Not run: {item['message']}")
                continue
            rows = _crosstab_rows(item)
            document.add_paragraph(crosstab_summary(item))
            document.add_paragraph(item["selectionReason"] + " Cells show counts and row percentages.")
            add_table(rows[0], rows[1:])
            for warning in item.get("warnings") or []:
                document.add_paragraph(warning)
    if "regressions" in sections and analysis.get("regressions"):
        document.add_heading("Linear regression", 1)
        for item in analysis["regressions"]:
            document.add_heading(f"{item['outcome']} ~ {' + '.join(item['predictors'])}", 2)
            if item["status"] != "ok":
                document.add_paragraph(f"Not run: {item['message']}")
                continue
            rows = _regression_rows(item)
            document.add_paragraph(regression_summary(item))
            add_table(rows[0], rows[1:])
            for note in regression_notes(item):
                document.add_paragraph(note)
    if "charts" in sections and analysis["distributions"]:
        document.add_heading("Selected charts", 1)
        for item in analysis["distributions"][:5]:
            label = f"{item['column']} distribution · n={item['valid_n']}"
            document.add_picture(_histogram_png(item["histogram"], label), width=Inches(6.5))
            document.add_paragraph(label)
    if "limitations" in sections:
        document.add_heading("Warnings, limitations, and disclaimer", 1); p = document.add_paragraph("Automated exploratory output does not replace expert judgment. Correlation does not establish causation; normality tests do not prove a distribution; IQR outliers are not necessarily invalid values.")
        for run in p.runs: run.font.size = Pt(9)
    document.save(output); return output.getvalue()
