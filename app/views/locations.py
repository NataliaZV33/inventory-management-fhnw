from nicegui import ui
from app.views.auth_state import current_user

from app.data_access.db import engine, get_session
from app.data_access.dao import (
    ProductDAO,
    StorageLocationDAO,
)

from app.services.location_services import LocationServices

from .layout import render_shell


location_service = LocationServices(
    StorageLocationDAO(engine),
    ProductDAO(engine),
)


def _get_user_role():
    return current_user.get("role")


def _load_location_data() -> dict:
    with get_session() as session:
        return location_service.get_location_overview(session)


def _add_location_dialog():
    with ui.dialog() as dialog, ui.card().classes("p-6 w-96"):
        ui.label("Add New Location").classes("text-xl font-semibold")

        name_input = ui.input("Location name").classes("w-full")
        shelf_input = ui.input("Shelf number").classes("w-full")

        def create_location():
            with get_session() as session:
                try:
                    location_service.create_location(
                        session,
                        {
                            "name": name_input.value,
                            "shelf_number": shelf_input.value,
                        },
                    )

                    ui.notify(
                        "Location created successfully",
                        color="green",
                    )

                    dialog.close()
                    ui.navigate.to("/locations")

                except Exception as e:
                    ui.notify(str(e), color="red")

        with ui.row().classes("justify-end w-full mt-4"):
            ui.button(
                "Cancel",
                on_click=dialog.close,
            ).props("flat")

            ui.button(
                "Create",
                on_click=create_location,
            ).props("color=primary")

    dialog.open()


def _edit_location_dialog(location_id: int):
    with get_session() as session:
        try:
            location = location_service.get_location(
                session,
                location_id,
            )

        except Exception as e:
            ui.notify(str(e), color="red")
            return

        current_name = location.name
        current_shelf = location.shelf_number or ""

    with ui.dialog() as dialog, ui.card().classes("p-6 w-96"):
        ui.label("Edit Location").classes("text-xl font-semibold")

        name_input = ui.input(
            "Location name",
            value=current_name,
        ).classes("w-full")

        shelf_input = ui.input(
            "Shelf number",
            value=current_shelf,
        ).classes("w-full")

        def save_location():
            with get_session() as session:
                try:
                    location_service.update_location(
                        session,
                        location_id,
                        {
                            "name": name_input.value,
                            "shelf_number": shelf_input.value,
                        },
                    )

                    ui.notify(
                        "Location updated successfully",
                        color="green",
                    )

                    dialog.close()
                    ui.navigate.to("/locations")

                except Exception as e:
                    ui.notify(str(e), color="red")

        with ui.row().classes("justify-end w-full mt-4"):
            ui.button(
                "Cancel",
                on_click=dialog.close,
            ).props("flat")

            ui.button(
                "Save",
                on_click=save_location,
            ).props("color=primary")

    dialog.open()


def _confirm_delete_location(location_id: int):
    with ui.dialog() as dialog, ui.card().classes("p-6 w-96"):
        ui.label("Delete Location").classes(
            "text-xl font-semibold text-red-600"
        )

        ui.label(
            "Are you sure you want to delete this location?"
        ).classes(
            "text-sm text-gray-600 mt-2"
        )

        ui.label(
            "Locations with assigned products cannot be deleted."
        ).classes(
            "text-xs text-gray-500 mt-1"
        )

        with ui.row().classes("justify-end w-full mt-4"):
            ui.button(
                "Cancel",
                on_click=dialog.close,
            ).props("flat")

            ui.button(
                "Delete",
                on_click=lambda: (
                    dialog.close(),
                    _delete_location(location_id),
                ),
            ).props("color=negative")

    dialog.open()


def _delete_location(location_id: int):
    with get_session() as session:
        try:
            location_service.delete_location(
                session,
                location_id,
            )

            ui.notify(
                "Location deleted successfully",
                color="green",
            )

            ui.navigate.to("/locations")

        except Exception as e:
            ui.notify(str(e), color="orange")


def _stat_card(
    title: str,
    value: str,
    icon: str,
    icon_color: str,
):
    with ui.card().classes(
        "flex-1 min-w-[180px] rounded-2xl p-4 shadow-sm"
    ):
        with ui.row().classes("items-center gap-3"):
            ui.icon(icon).classes(f"text-2xl {icon_color}")

            with ui.column().classes("gap-0"):
                ui.label(value).classes(
                    "text-2xl font-bold text-gray-900"
                )

                ui.label(title).classes(
                    "text-sm text-gray-500"
                )


@ui.page("/locations")
def locations_page() -> None:
    def content() -> None:
        data = _load_location_data()
        is_admin = _get_user_role() == "admin"

        if is_admin:
            ui.button(
                "ADD LOCATION",
                icon="add",
                on_click=_add_location_dialog,
            ).props(
                "unelevated"
            ).classes(
                "bg-blue-500 text-white rounded-lg px-3 py-1.5 text-sm mb-4"
            )
        ui.add_css("""
                   
            
        .q-table tbody tr:hover {
            background-color: #f5f8ff;
            transition: 0.2s;
        }

        .locations-table .q-table th {
            text-align: center;
        }

        .locations-table .q-table td {
            text-align: center;
            vertical-align: middle;
        }

        .locations-table .q-table td:first-child,
        .locations-table .q-table th:first-child {
            text-align: center;
        }
        """)

        with ui.row().classes("w-full gap-4 flex-wrap"):
            _stat_card(
                "Total Locations",
                str(data["total_locations"]),
                "place",
                "text-blue-500",
            )

            _stat_card(
                "Active Locations",
                str(data["active_locations"]),
                "check_circle",
                "text-green-500",
            )

            _stat_card(
                "Empty Locations",
                str(data["empty_locations"]),
                "inventory_2",
                "text-orange-500",
            )

            _stat_card(
                "Stored Products",
                str(data["stored_products"]),
                "category",
                "text-indigo-500",
            )

            _stat_card(
                "Total Units",
                str(data["total_units"]),
                "inventory",
                "text-blue-500",
            )

        with ui.card().classes(
            "w-full rounded-3xl p-6 shadow-sm mt-6"
        ):
            with ui.row().classes(
                "w-full items-center justify-between"
            ):            ui.separator().classes("my-4")

            with ui.card().classes(
                "w-full rounded-2xl p-4 shadow-sm mb-4"
            ):
                with ui.row().classes(
                    "w-full items-center gap-3"
                ):

                    search = ui.input(
                        placeholder="Search locations..."
                    ).props(
                        "outlined dense clearable"
                    ).classes(
                        "flex-1"
                    )

                    utilization_filter = ui.select(
                        ["All Utilization", "Low", "Medium", "High"],
                        value="All Utilization",
                    ).props(
                        "outlined dense"
                    ).classes(
                        "w-48"
                    )

                    products_filter = ui.select(
                        ["All Locations", "Empty", "With Products"],
                        value="All Locations",
                    ).props(
                        "outlined dense"
                    ).classes(
                        "w-48"
                    )

                    ui.button(
                        "RESET",
                        icon="refresh",
                        on_click=lambda: (
                            setattr(search, "value", ""),
                            setattr(utilization_filter, "value", "All Utilization"),
                            setattr(products_filter, "value", "All Locations"),
                        ),
                    ).props(
                        "flat"
                    ).classes(
                        "text-blue-500"
                    )

            columns = [
                {
                    "name": "id",
                    "label": "ID",
                    "field": "id",
                    "align": "center",
                },
                {
                    "name": "name",
                    "label": "Location Name",
                    "field": "name",
                    "align": "center",
                },
                {
                    "name": "products",
                    "label": "Products",
                    "field": "products",
                    "align": "center",
                },
                {
                    "name": "units",
                    "label": "Units",
                    "field": "units",
                    "align": "center",
                },
                {
                    "name": "status",
                    "label": "Status",
                    "field": "status",
                    "align": "center",
                },
                {
                    "name": "utilization",
                    "label": "Utilization",
                    "field": "utilization",
                    "align": "center",
                },
            ]

            if is_admin:
                columns.append({
                    "name": "actions",
                    "label": "Actions",
                    "field": "actions",
                    "align": "center",
                })

            table = ui.table(
                columns=columns,
                rows=data["rows"],
                row_key="id",
                pagination=8,
            ).classes("w-full locations-table")

            table.props("flat bordered separator=horizontal")
            search.bind_value(table, "filter")

            table.add_slot(
                "body-cell-status",
                """
                <q-td :props="props" class="text-center">
                    <q-badge
                        :color="props.row.status === 'Active'
                            ? 'positive'
                            : 'grey'"
                        text-color="white"
                        rounded
                    >
                        {{ props.row.status }}
                    </q-badge>
                </q-td>
                """,
            )

            table.add_slot(
                "body-cell-utilization",
                """
                <q-td :props="props" class="text-center">
                    <div class="row items-center justify-center no-wrap" style="gap: 10px;">
                        <span style="width: 42px; text-align: right;">
                            {{ props.row.utilization }}%
                        </span>

                        <q-linear-progress
                            size="10px"
                            :value="props.row.utilization / 100"
                            color="blue"
                            rounded
                            style="width: 110px;"
                        />
                    </div>
                </q-td>
                """,
            )

            if is_admin:
                table.add_slot(
                    "body-cell-actions",
                    """
                    <q-td :props="props" class="text-center">
                        <q-btn
                            dense
                            flat
                            icon="edit"
                            color="primary"
                            title="Edit location"
                            @click="$parent.$emit('edit-location', props.row.id)"
                        />

                        <q-btn
                            dense
                            flat
                            icon="delete"
                            color="negative"
                            title="Delete location"
                            @click="$parent.$emit('delete-location', props.row.id)"
                        />
                    </q-td>
                    """,
                )

                table.on(
                    "edit-location",
                    lambda e: _edit_location_dialog(e.args),
                )

                table.on(
                    "delete-location",
                    lambda e: _confirm_delete_location(e.args),
                )

    render_shell(
        "Locations",
        "Manage storage areas and shelf assignments.",
        "/locations",
        content,
    )