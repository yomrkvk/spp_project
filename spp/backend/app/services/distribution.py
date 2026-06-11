"""
Алгоритм каскадного распределения суммы по дереву СПП.

Логика:
1. Берём выбранные пользователем узлы.
2. Определяем для каждого выбранного узла его "ветку" — поддерево вниз.
3. Делим общую сумму поровну между выбранными ветками.
4. Каждая ветка рекурсивно делит свою долю между листьями поровну.
5. Родительские узлы агрегируют суммы потомков снизу вверх.
6. Всё округляется до двух знаков; копейки от округления добавляются
   к первому элементу списка (banker-safe распределение остатка).
"""
from decimal import Decimal, ROUND_HALF_UP
from typing import Any


ZERO = Decimal("0.00")
TWO = Decimal("0.01")


def _round2(value: Decimal) -> Decimal:
    return value.quantize(TWO, rounding=ROUND_HALF_UP)


def _get_leaves(node: dict[str, Any]) -> list[dict[str, Any]]:
    """Рекурсивно возвращает листья поддерева."""
    if not node.get("children"):
        return [node]
    leaves = []
    for child in node["children"]:
        leaves.extend(_get_leaves(child))
    return leaves


def _distribute_to_leaves(node: dict[str, Any], amount: Decimal) -> None:
    """
    Раздаёт amount равномерно листьям поддерева node.
    Остаток от деления отдаётся первому листу.
    """
    leaves = _get_leaves(node)
    if not leaves:
        return

    per_leaf = _round2(amount / Decimal(len(leaves)))
    distributed = per_leaf * len(leaves)
    remainder = _round2(amount - distributed)

    for i, leaf in enumerate(leaves):
        leaf_amount = per_leaf + (remainder if i == 0 else ZERO)
        leaf["amount"] = str(_round2(leaf_amount))


def _aggregate_up(node: dict[str, Any]) -> Decimal:
    """
    Снизу вверх: родительские узлы получают сумму потомков.
    Возвращает итоговую сумму узла.
    """
    if not node.get("children"):
        return Decimal(node.get("amount") or "0")

    total = ZERO
    for child in node["children"]:
        total += _aggregate_up(child)

    node["amount"] = str(_round2(total))
    return _round2(total)


def distribute(
    tree: list[dict[str, Any]],
    selected_ids: list[int],
    total_amount: Decimal,
) -> list[dict[str, Any]]:
    """
    Основная точка входа.

    tree          — плоский список узлов, собранный в дерево (см. build_tree).
    selected_ids  — ID выбранных пользователем узлов.
    total_amount  — общая сумма для распределения.

    Возвращает модифицированное дерево с заполненными полями amount.
    """
    import copy
    tree = copy.deepcopy(tree)

    selected_set = set(selected_ids)

    # Находим узлы верхнего уровня среди выбранных —
    # те, чьи предки не входят в selected_set (чтобы не считать дважды)
    def find_selected_roots(nodes: list[dict], parent_selected: bool = False) -> list[dict]:
        roots = []
        for node in nodes:
            is_sel = node["id"] in selected_set
            if is_sel and not parent_selected:
                roots.append(node)
            roots.extend(find_selected_roots(node.get("children", []), is_sel or parent_selected))
        return roots

    selected_roots = find_selected_roots(tree)

    if not selected_roots:
        return tree

    per_branch = _round2(total_amount / Decimal(len(selected_roots)))
    distributed_total = per_branch * len(selected_roots)
    remainder = _round2(total_amount - distributed_total)

    for i, branch in enumerate(selected_roots):
        branch_amount = per_branch + (remainder if i == 0 else ZERO)
        _distribute_to_leaves(branch, branch_amount)
        _aggregate_up(branch)

    # Агрегируем неотмеченные родители
    for node in tree:
        _aggregate_up(node)

    return tree


def build_tree(flat_nodes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Строит дерево из плоского списка узлов.
    Каждый узел имеет поля: id, business_key, parent_business_key, ...
    """
    node_map: dict[str, dict] = {}
    for node in flat_nodes:
        node["children"] = []
        node["amount"] = None
        node_map[node["business_key"]] = node

    roots = []
    for node in flat_nodes:
        pbk = node.get("parent_business_key")
        if pbk and pbk in node_map:
            node_map[pbk]["children"].append(node)
        else:
            roots.append(node)

    return roots
