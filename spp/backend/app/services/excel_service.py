from io import BytesIO
from decimal import Decimal
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


def _flatten_tree(
    nodes: list[dict[str, Any]],
    prefix: str = "",
    depth: int = 0,
    result: list | None = None,
) -> list[dict[str, Any]]:
    if result is None:
        result = []
    for i, node in enumerate(nodes, start=1):
        num = f"{prefix}{i}" if prefix else str(i)
        departments = ", ".join(d["name"] for d in node.get("departments", []))
        result.append({
            "num": num,
            "code": node.get("code", ""),
            "name": node.get("name", ""),
            "level": node.get("level", depth),
            "is_active": "Действующий" if node.get("is_active") else "Недействующий",
            "amount": Decimal(node["amount"]) if node.get("amount") else Decimal("0.00"),
            "departments": departments,
        })
        if node.get("children"):
            _flatten_tree(node["children"], f"{num}.", depth + 1, result)
    return result


def _thin_border() -> Border:
    thin = Side(style="thin", color="BDBDBD")
    return Border(left=thin, right=thin, top=thin, bottom=thin)


def generate_excel(snapshot: dict[str, Any]) -> bytes:
    nodes = snapshot.get("nodes", [])
    total_amount = snapshot.get("total_amount", "0")
    spp_date = snapshot.get("spp_date", "")
    session_id = snapshot.get("session_id", "")

    flat = _flatten_tree(nodes)

    wb = Workbook()
    ws = wb.active
    ws.title = "Распределение СПП"

    # Заголовок
    ws.merge_cells("A1:G1")
    ws["A1"] = f"Распределение суммы {total_amount} по структуре СПП на {spp_date}"
    ws["A1"].font = Font(bold=True, size=13)
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 28

    ws["A2"] = f"Сессия: {session_id}"
    ws["A2"].font = Font(italic=True, size=9, color="757575")
    ws.merge_cells("A2:G2")

    # Шапка таблицы
    header_row = 4
    headers = ["N", "Код", "Наименование СПП", "Уровень", "Статус", "Сумма, руб.", "Отделы"]
    col_widths = [8, 14, 48, 10, 18, 18, 32]

    header_fill = PatternFill(fill_type="solid", fgColor="3F51B5")
    header_font = Font(bold=True, color="FFFFFF", size=10)

    for col_idx, (header, width) in enumerate(zip(headers, col_widths), start=1):
        cell = ws.cell(row=header_row, column=col_idx, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = _thin_border()
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    ws.row_dimensions[header_row].height = 20

    # Данные
    level_fills = {
        0: "E8EAF6",
        1: "F3F4FB",
        2: "FAFAFA",
    }

    for row_offset, row_data in enumerate(flat):
        row_num = header_row + 1 + row_offset
        level = row_data["level"]
        fill_color = level_fills.get(level, "FFFFFF")
        row_fill = PatternFill(fill_type="solid", fgColor=fill_color)

        values = [
            row_data["num"],
            row_data["code"],
            row_data["name"],
            row_data["level"],
            row_data["is_active"],
            row_data["amount"],
            row_data["departments"],
        ]

        for col_idx, value in enumerate(values, start=1):
            cell = ws.cell(row=row_num, column=col_idx, value=value)
            cell.fill = row_fill
            cell.border = _thin_border()
            cell.alignment = Alignment(vertical="center", wrap_text=(col_idx in (3, 7)))
            if col_idx == 6:
                cell.number_format = "#,##0.00"
                cell.alignment = Alignment(horizontal="right", vertical="center")
            if level == 0:
                cell.font = Font(bold=True, size=10)

        ws.row_dimensions[row_num].height = 18

    # Итого
    total_row = header_row + len(flat) + 2
    ws.cell(row=total_row, column=5, value="ИТОГО:").font = Font(bold=True)
    total_cell = ws.cell(row=total_row, column=6, value=Decimal(total_amount))
    total_cell.font = Font(bold=True)
    total_cell.number_format = "#,##0.00"
    total_cell.alignment = Alignment(horizontal="right")

    # Фиксируем шапку
    ws.freeze_panes = ws.cell(row=header_row + 1, column=1)

    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()
