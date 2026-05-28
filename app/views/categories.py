from nicegui import ui
from app.data_access.db import engine, get_session
from app.data_access.dao import CategoryDAO, ProductDAO
from app.services.category_services import CategoryServices
from app.views.dashboard import _stat_card
from .layout import render_shell
from app.views.auth_state import current_user

category_service = CategoryServices(
    CategoryDAO(engine),
    ProductDAO(engine),
)


def _get_user_role():
    return current_user.get("role")


def _load_category_data() -> dict:
    with get_session() as session:
        rows = category_service.get_category_rows(session)
        stats = category_service.get_category_statistics(rows)

    return {
        "rows": rows,
        "stats": stats,
    }


def _add_category_dialog():
    with ui.dialog() as dialog, ui.card().classes("rounded-2xl p-6 w-96"):
        ui.label("Add Category").classes("text-lg font-semibold")

        name_input = ui.input("Category name").classes("w-full")

        type_input = ui.select(
            ["sale", "loan"],
            label="Category type",
            value="sale",
        ).classes("w-full")

        message = ui.label("").classes("text-red-500 text-sm")

        def save_category() -> None:
            name = str(name_input.value or "").strip()
            category_type = str(type_input.value or "sale").strip()

            if not name:
                message.set_text("Category name is required.")
                return

            try:
                with get_session() as session:
                    category_service.create_category(
                        session,
                        {
                            "name": name,
                            "type": category_type,
                        },
                    )

                ui.notify(
                    "Category created successfully.",
                    color="green",
                )

                dialog.close()
                ui.navigate.to("/categories")

            except ValueError as error:
                message.set_text(str(error))

            except Exception as error:
                message.set_text(str(error))

        with ui.row().classes("w-full justify-end gap-2 mt-4"):
            ui.button(
                "Cancel",
                on_click=dialog.close,
            ).props("flat")

            ui.button(
                "Save",
                on_click=save_category,
            ).classes("bg-blue-600 text-white")

    dialog.open()


def _edit_category_dialog(row_data: dict) -> None:
    category_id = row_data["category_id"]

    with ui.dialog() as dialog, ui.card().classes("rounded-2xl p-6 w-96"):
        ui.label("Edit Category").classes("text-lg font-semibold")

        name_input = ui.input(
            "Category name",
            value=row_data["name"],
        ).classes("w-full")

        type_input = ui.select(
            ["sale", "loan"],
            label="Category type",
            value=row_data["type"],
        ).classes("w-full")

        message = ui.label("").classes("text-red-500 text-sm")

        def save_category() -> None:
            name = str(name_input.value or "").strip()
            category_type = str(type_input.value or "sale").strip()

            if not name:
                message.set_text("Category name is required.")
                return

            try:
                with get_session() as session:
                    category_service.update_category(
                        session,
                        int(category_id),
                        {
                            "name": name,
                            "type": category_type,
                        },
                    )

                ui.notify(
                    "Category updated successfully.",
                    color="green",
                )

                dialog.close()
                ui.navigate.to("/categories")

            except ValueError as error:
                message.set_text(str(error))

            except Exception as error:
                message.set_text(str(error))

        with ui.row().classes("w-full justify-end gap-2 mt-4"):
            ui.button(
                "Cancel",
                on_click=dialog.close,
            ).props("flat")

            ui.button(
                "Save",
                on_click=save_category,
            ).classes("bg-blue-600 text-white")

    dialog.open()


def _confirm_delete_category(category_id: int) -> None:
    with ui.dialog() as dialog, ui.card().classes("rounded-2xl p-6 w-96"):
        ui.label("Delete Category").classes(
            "text-lg font-semibold text-red-600"
        )

        ui.label(
            "Are you sure you want to delete this category?"
        ).classes(
            "text-sm text-gray-600 mt-2"
        )

        ui.label(
            "Categories with assigned products cannot be deleted."
        ).classes(
            "text-xs text-gray-500 mt-1"
        )

        with ui.row().classes("w-full justify-end gap-2 mt-4"):
            ui.button(
                "Cancel",
                on_click=dialog.close,
            ).props("flat")

            ui.button(
                "Delete",
                on_click=lambda: (
                    dialog.close(),
                    _delete_category(category_id),
                ),
            ).props("color=negative")

    dialog.open()


def _delete_category(category_id: int) -> None:
    try:
        with get_session() as session:
            category_service.delete_category(
                session,
                category_id,
            )

        ui.notify(
            "Category deleted successfully.",
            color="green",
        )

        ui.navigate.to("/categories")

    except ValueError as error:
        ui.notify(
            str(error),
            color="red",
        )

    except Exception as error:
        ui.notify(
            str(error),
            color="red",
        )


@ui.page("/categories")
def categories_page() -> None:

    def content() -> None:
        data = _load_category_data()
        rows = data["rows"]
        stats = data["stats"]
        is_admin = _get_user_role() == "admin"

        search_value = {"value": ""}
        type_filter_value = {"value": "all"}
        usage_filter_value = {"value": "all"}

        table = None
        table_count_label = None

        def get_filtered_rows() -> list[dict]:
            return category_service.filter_category_rows(
                rows,
                search_value["value"],
                type_filter_value["value"],
                usage_filter_value["value"],
        )



        with ui.card().classes(
            "rounded-3xl p-6 shadow-sm w-full"
        ):
            with ui.row().classes("w-full items-center justify-start"):
                if is_admin:
                    ui.button(
                        "+ ADD CATEGORY",
                        on_click=_add_category_dialog,
                    ).classes("bg-blue-600 text-white")

            
            total_categories = stats["total_categories"]
            sale_categories = stats["sale_categories"]
            loan_categories = stats["loan_categories"]
            used_categories = stats["used_categories"]
            empty_categories = stats["empty_categories"]
            total_products = stats["total_products"]

            with ui.row().classes(
                "w-full gap-4 mt-6"
            ):
                _stat_card(
                    "Total Categories",
                    str(total_categories),
                    "category",
                    "text-blue-500",
                )

                _stat_card(
                    "Sale Categories",
                    str(sale_categories),
                    "sell",
                    "text-green-500",
                )

                _stat_card(
                    "Loan Categories",
                    str(loan_categories),
                    "handshake",
                    "text-orange-500",
                )

                _stat_card(
                    "Used Categories",
                    str(used_categories),
                    "inventory_2",
                    "text-purple-500",
                )

                _stat_card(
                    "Empty Categories",
                    str(empty_categories),
                    "remove_circle",
                    "text-red-500",
                )

                _stat_card(
                    "Total Products",
                    str(total_products),
                    "widgets",
                    "text-blue-500",
                )

            ui.separator().classes("my-4")

            if not rows:

                ui.label(
                    "No categories found."
                ).classes(
                    "text-base text-gray-500"
                )

                return
            
            filtered_rows = get_filtered_rows()

            table = ui.table(
                columns=[
                    {
                        "name": "category_id",
                        "label": "ID",
                        "field": "category_id",
                        "sortable": True,
                    },
                    {
                        "name": "name",
                        "label": "Name",
                        "field": "name",
                        "sortable": True,
                    },
                    {
                        "name": "type",
                        "label": "Type",
                        "field": "type",
                        "sortable": True,
                    },
                    {
                        "name": "products",
                        "label": "Products",
                        "field": "products",
                        "sortable": True,
                    },
                    {
                        "name": "actions",
                        "label": "Actions",
                        "field": "actions",
                        "sortable": True,
                    },
                ],
                rows=filtered_rows,
                row_key="category_id",
            ).classes("w-full")

            
            if is_admin:
                table.add_slot(
                    "body-cell-actions",
                    """
                    <q-td :props="props">
                        <q-btn
                            flat
                            round
                            dense
                            color="primary"
                            icon="edit"
                            @click="$parent.$emit(
                                'edit_category',
                                props.row
                            )"
                        />
                        <q-btn
                            flat
                            round
                            dense
                            color="red"
                            icon="delete"
                            @click="$parent.$emit(
                                'delete_category',
                                props.row.category_id
                            )"
                        />
                    </q-td>
                    """
                )

                table.on(
                    "edit_category",
                    lambda event:_edit_category_dialog(
                        event.args
                    ),
                )

                table.on(
                    "delete_category",
                    lambda event: _confirm_delete_category(
                        event.args
                    ),
                )

    render_shell(
        "Categories",
        "Organize products by category and track usage.",
        "/categories",
        content,
    )
