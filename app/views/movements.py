from nicegui import ui

from app.data_access.db import engine, get_session
from app.data_access.dao import (
    ProductDAO,
    UserDAO,
    StockMovementDAO,
    StorageLocationDAO,
    CategoryDAO,
)
from app.services.movement_services import MovementService

from .layout import render_shell


movement_service = MovementService(
    ProductDAO(engine),
    UserDAO(engine),
    StockMovementDAO(engine),
    StorageLocationDAO(engine),
    CategoryDAO(engine),
)


def _build_rows() -> list[dict]:
    with get_session() as session:
        return movement_service.get_movement_rows(session)


def _stat_card(title: str, value: str, icon: str, icon_color: str):
    with ui.card().classes(
        "rounded-2xl shadow-sm p-3 bg-white min-w-[160px] flex-1"
    ):
        with ui.row().classes("items-center gap-2"):
            ui.icon(icon).classes(
                f"text-2xl {icon_color}"
            )

            with ui.column().classes("gap-0"):
                ui.label(value).classes(
                    "text-xl font-bold text-[#0f172a] leading-none"
                )

                ui.label(title).classes(
                    "text-xs text-[#667085]"
                )


@ui.page("/movements")
def movements_page() -> None:
    def content() -> None:
        all_rows = _build_rows()

        category_dao = CategoryDAO(engine)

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

        statistics = movement_service.get_movement_statistics(all_rows)

        total_movements = statistics["total_movements"]
        total_quantity = statistics["total_quantity"]
        product_count = statistics["product_count"]
        user_count = statistics["user_count"]

        search_value = {"value": ""}
        category_filter_value = {"value": "all"}

        table = None
        table_count_label = None

        def get_filtered_rows() -> list[dict]:
            return movement_service.filter_movement_rows(
                all_rows,
                search_value["value"],
                category_filter_value["value"],
            )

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

            with ui.row().classes("w-full gap-4 flex-wrap"):
                _stat_card(
                    "Total Movements",
                    str(total_movements),
                    "swap_horiz",
                    "text-blue-600",
                )
                _stat_card(
                    "Products Moved",
                    str(product_count),
                    "inventory_2",
                    "text-emerald-600",
                )
                _stat_card(
                    "Users",
                    str(user_count),
                    "group",
                    "text-purple-600",
                )
                _stat_card(
                    "Total Quantity",
                    str(total_quantity),
                    "numbers",
                    "text-amber-600",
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