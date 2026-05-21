from nicegui import ui

from app.data_access.db import engine, get_session
from app.data_access.dao import ProductDAO, UserDAO, StockMovementDAO, StorageLocationDAO, CategoryDAO
from app.services.movement_services import MovementService

from .layout import render_shell


def _build_rows() -> list[dict]:
    product_dao = ProductDAO(engine)
    user_dao = UserDAO(engine)
    movement_dao = StockMovementDAO(engine)
    location_dao = StorageLocationDAO(engine)
    category_dao = CategoryDAO(engine)

    movement_service = MovementService(
        product_dao,
        user_dao,
        movement_dao,
        location_dao,
    )

    with get_session() as session:
        movements = movement_service.get_all_movements(session)

        rows: list[dict] = []

        for movement in sorted(
            movements,
            key=lambda item: item.timestamp,
            reverse=True,
        ):
            product = product_dao.get(session, movement.product_id)
            user = user_dao.get(session, movement.user_id)

            category = None
            if product:
                category = category_dao.get(session, product.category_id)

            rows.append(
                {
                    "movement_id": movement.movement_id,
                    "product_id": movement.product_id,
                    "product": product.name if product else "-",
                    "category_id": product.category_id if product else None,
                    "category": category.name if category else "-",
                    "user_id": movement.user_id,
                    "user": user.name if user else "-",
                    "quantity": movement.quantity,
                    "note": movement.note or "",
                    "timestamp": movement.timestamp.strftime("%Y-%m-%d %H:%M"),
                }
            )

    return rows


@ui.page("/movements")
def movements_page() -> None:
    def content() -> None:
        all_rows = _build_rows()

        product_dao = ProductDAO(engine)
        user_dao = UserDAO(engine)
        movement_dao = StockMovementDAO(engine)
        location_dao = StorageLocationDAO(engine)
        category_dao = CategoryDAO(engine)

        movement_service = MovementService(
            product_dao,
            user_dao,
            movement_dao,
            location_dao,
        )

        with get_session() as session:
            categories = category_dao.get_all(session)

        def show_product_history_from_row(row: dict) -> None:
            with ui.dialog() as dialog, ui.card().classes("w-[900px] max-w-full"):
                ui.label(
                    f"Movement History: {row['product']}"
                ).classes("text-xl font-semibold")

                history_container = ui.column().classes("w-full gap-2 mt-4")

                def load_history() -> None:
                    history_container.clear()

                    try:
                        with get_session() as session:
                            movements = movement_service.get_product_history(
                                session,
                                int(row["product_id"]),
                            )

                        if not movements:
                            with history_container:
                                ui.label("No movement history found.").classes(
                                    "text-gray-500"
                                )
                            return

                        with history_container:
                            for movement in sorted(
                                movements,
                                key=lambda m: m.timestamp,
                                reverse=True,
                            ):
                                with ui.card().classes(
                                    "w-full rounded-xl p-4 border border-gray-200 shadow-none"
                                ):
                                    ui.label(
                                        f"Movement #{movement.movement_id}"
                                    ).classes("text-lg font-semibold")

                                    ui.label(f"Product ID: {movement.product_id}")
                                    ui.label(f"User ID: {movement.user_id}")
                                    ui.label(f"Quantity: {movement.quantity}")
                                    ui.label(f"Type: {movement.movement_type}")
                                    ui.label(f"Note: {movement.note or '-'}")

                                    ui.label(
                                        f"Timestamp: {movement.timestamp}"
                                    ).classes("text-sm text-gray-500")

                    except ValueError as error:
                        with history_container:
                            ui.label(str(error)).classes("text-red-500")

                load_history()

                with ui.row().classes("justify-end w-full mt-4"):
                    ui.button("Close", on_click=dialog.close)

            dialog.open()

        total_movements = len(all_rows)
        total_quantity = sum(int(row["quantity"]) for row in all_rows)
        product_count = len({row["product_id"] for row in all_rows})
        user_count = len({row["user_id"] for row in all_rows})

        search_value = {"value": ""}
        category_filter_value = {"value": "all"}

        table = None
        table_count_label = None

        def get_filtered_rows() -> list[dict]:
            text = search_value["value"].strip().lower()
            selected_category = category_filter_value["value"]

            filtered: list[dict] = []

            for row in all_rows:
                if (
                    selected_category != "all"
                    and str(row["category_id"]) != str(selected_category)
                ):
                    continue

                if text:
                    haystack = " ".join(
                        [
                            str(row.get("movement_id", "")),
                            str(row.get("product", "")),
                            str(row.get("category", "")),
                            str(row.get("user", "")),
                            str(row.get("note", "")),
                            str(row.get("timestamp", "")),
                        ]
                    ).lower()

                    if text not in haystack:
                        continue

                filtered.append(row)

            return filtered

        def refresh_table() -> None:
            filtered = get_filtered_rows()

            if table is not None:
                table.rows = filtered
                table.update()

            if table_count_label is not None:
                table_count_label.set_text(
                    f"Showing {len(filtered)} of {len(all_rows)} movements"
                )

        with ui.column().classes("w-full gap-5"):
            with ui.card().classes(
                "w-full rounded-3xl p-6 shadow-sm border border-gray-100"
            ):
                with ui.row().classes("w-full items-center justify-between"):
                    with ui.row().classes("items-center gap-4"):
                        with ui.card().classes(
                            "w-14 h-14 rounded-2xl shadow-none bg-blue-50 flex items-center justify-center"
                        ):
                            ui.icon("swap_horiz").classes(
                                "text-blue-600 text-3xl"
                            )

                        with ui.column().classes("gap-0"):
                            ui.label("Movements").classes(
                                "text-3xl font-bold text-slate-900"
                            )

                            ui.label("View all stock movements.").classes(
                                "text-sm text-slate-500"
                            )

            with ui.row().classes("w-full gap-4 no-wrap"):
                stat_cards = [
                    ("swap_horiz", "Total Movements", str(total_movements), "bg-blue-50 text-blue-600"),
                    ("inventory_2", "Products Moved", str(product_count), "bg-emerald-50 text-emerald-600"),
                    ("group", "Users", str(user_count), "bg-purple-50 text-purple-600"),
                    ("numbers", "Total Quantity", str(total_quantity), "bg-amber-50 text-amber-600"),
                ]

                for icon_name, label_text, value_text, icon_style in stat_cards:
                    with ui.card().classes(
                        "w-full rounded-2xl p-4 shadow-sm border border-gray-100"
                    ):
                        with ui.row().classes("w-full items-center justify-between"):
                            with ui.row().classes("items-center gap-3"):
                                with ui.card().classes(
                                    f"w-10 h-10 rounded-xl shadow-none {icon_style} flex items-center justify-center"
                                ):
                                    ui.icon(icon_name)

                                with ui.column().classes("gap-0"):
                                    ui.label(value_text).classes(
                                        "text-2xl font-bold text-slate-900"
                                    )

                                    ui.label(label_text).classes(
                                        "text-xs text-slate-500"
                                    )

                            ui.icon("north_east").classes(
                                "text-slate-400 text-sm"
                            )

            with ui.card().classes(
                "w-full rounded-2xl p-4 shadow-sm border border-gray-100"
            ):
                with ui.row().classes("w-full items-center gap-3 no-wrap"):
                    search_input = ui.input(
                        placeholder="Search movements..."
                    ).props(
                        "outlined dense clearable"
                    ).classes(
                        "flex-1"
                    )

                    category_options = {
                        "all": "All Categories",
                        **{str(c.category_id): c.name for c in categories},
                    }

                    category_select = ui.select(
                        options=category_options,
                        value="all",
                    ).props(
                        "outlined dense"
                    ).classes(
                        "flex-1"
                    )

                    def reset_filters() -> None:
                        search_input.value = ""
                        category_select.value = "all"

                        search_value["value"] = ""
                        category_filter_value["value"] = "all"

                        refresh_table()

                    ui.button(
                        "Reset",
                        icon="refresh",
                        on_click=reset_filters,
                    ).props("flat")

                    search_input.on_value_change(
                        lambda e: (
                            search_value.__setitem__("value", e.value or ""),
                            refresh_table(),
                        )
                    )

                    category_select.on_value_change(
                        lambda e: (
                            category_filter_value.__setitem__(
                                "value",
                                e.value or "all",
                            ),
                            refresh_table(),
                        )
                    )

            with ui.card().classes(
                "w-full rounded-2xl p-0 shadow-sm border border-gray-100 overflow-hidden"
            ):
                filtered_rows = get_filtered_rows()

                table = ui.table(
                    columns=[
                        {
                            "name": "movement_id",
                            "label": "ID",
                            "field": "movement_id",
                            "sortable": True,
                        },
                        {
                            "name": "product",
                            "label": "Product",
                            "field": "product",
                            "sortable": True,
                        },
                        {
                            "name": "category",
                            "label": "Category",
                            "field": "category",
                            "sortable": True,
                        },
                        {
                            "name": "user",
                            "label": "User",
                            "field": "user",
                            "sortable": True,
                        },
                        {
                            "name": "quantity",
                            "label": "Quantity",
                            "field": "quantity",
                            "sortable": True,
                        },
                        {
                            "name": "note",
                            "label": "Note",
                            "field": "note",
                            "sortable": True,
                        },
                        {
                            "name": "timestamp",
                            "label": "Timestamp",
                            "field": "timestamp",
                            "sortable": True,
                        },
                        {
                            "name": "actions",
                            "label": "History",
                            "field": "actions",
                        },
                    ],
                    rows=filtered_rows,
                    row_key="movement_id",
                    pagination={
                        "rowsPerPage": 8,
                        "sortBy": "movement_id",
                        "descending": True,
                    },
                ).props(
                    'flat bordered separator="horizontal"'
                ).classes("w-full")

                table.add_slot(
                    "body-cell-category",
                    """
<q-td :props="props">
  <q-badge rounded color="blue-1" text-color="primary">
    {{ props.value }}
  </q-badge>
</q-td>
""",
                )

                table.add_slot(
                    "body-cell-note",
                    """
<q-td :props="props">
  {{ props.value || '-' }}
</q-td>
""",
                )

                table.add_slot(
                    "body-cell-actions",
                    """
<q-td :props="props">
  <div class="row items-center q-gutter-xs no-wrap justify-end">
    <q-btn round dense flat color="primary" icon="history"
           @click="$parent.$emit('history', props.row)">
      <q-tooltip>Show Product History</q-tooltip>
    </q-btn>
  </div>
</q-td>
""",
                )

                table.on(
                    "history",
                    lambda e: show_product_history_from_row(e.args),
                )

                with ui.row().classes(
                    "w-full justify-between items-center px-4 py-3 text-sm text-slate-500"
                ):
                    table_count_label = ui.label(
                        f"Showing {len(filtered_rows)} of {len(all_rows)} movements"
                    )

                    ui.label(
                        "Use the history icon to show product movement history."
                    )

            if not all_rows:
                ui.notify("No movements found.", type="warning")

    render_shell(
        "Movements",
        "Stock movement history.",
        "/movements",
        content,
    )