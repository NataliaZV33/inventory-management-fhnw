from nicegui import ui

from app.views.auth_state import current_user
from app.data_access.db import engine, get_session
from app.data_access.dao import StockMovementDAO, UserDAO
from app.services.user_service import UserService
from app.views.dashboard import _stat_card
from .layout import render_shell


user_service = UserService(
    UserDAO(engine),
    StockMovementDAO(engine),
)


def _get_user_role():
    return current_user.get("role")


def _load_user_data() -> dict:
    with get_session() as session:
        return user_service.get_user_overview(session)


def _delete_user(user_id: int):
    with get_session() as session:
        try:
            user_service.delete_user(session, user_id)
            ui.notify("User deleted successfully", color="green")
            ui.navigate.to("/users")
        except Exception as e:
            ui.notify(str(e), color="red")


def _change_role_dialog(user_id: int):
    with ui.dialog() as dialog, ui.card().classes("p-6 w-96"):
        ui.label("Change User Role").classes("text-xl font-semibold")

        role_select = ui.select(
            ["admin", "staff"],
            value="staff",
            label="Select new role",
        ).classes("w-full")

        def save_role():
            with get_session() as session:
                try:
                    user_service.change_role(session, user_id, role_select.value)
                    ui.notify("Role updated successfully", color="green")
                    dialog.close()
                    ui.navigate.to("/users")
                except Exception as e:
                    ui.notify(str(e), color="red")

        with ui.row().classes("justify-end w-full mt-4"):
            ui.button("Cancel", on_click=dialog.close).props("flat")
            ui.button("Save", on_click=save_role).props("color=primary")

    dialog.open()


def _reset_password_dialog(user_id: int):
    with ui.dialog() as dialog, ui.card().classes("p-6 w-96"):
        ui.label("Reset Password").classes("text-xl font-semibold")

        password_input = ui.input(
            "New password",
            password=True,
            password_toggle_button=True,
        ).classes("w-full")

        def save_password():
            with get_session() as session:
                try:
                    user_service.reset_password(
                        session,
                        user_id,
                        password_input.value,
                    )
                    ui.notify("Password reset successfully", color="green")
                    dialog.close()
                    ui.navigate.to("/users")
                except Exception as e:
                    ui.notify(str(e), color="red")

        with ui.row().classes("justify-end w-full mt-4"):
            ui.button("Cancel", on_click=dialog.close).props("flat")
            ui.button("Save", on_click=save_password).props("color=primary")

    dialog.open()


def _add_user_dialog():
    with ui.dialog() as dialog, ui.card().classes("p-6 w-96"):
        ui.label("Add New User").classes("text-xl font-semibold")

        name_input = ui.input("Username").classes("w-full")

        password_input = ui.input(
            "Password",
            password=True,
            password_toggle_button=True,
        ).classes("w-full")

        role_select = ui.select(
            ["admin", "staff"],
            value="staff",
            label="Role",
        ).classes("w-full")

        def create_user():
            with get_session() as session:
                try:
                    user_service.create_user(
                        session,
                        name_input.value,
                        password_input.value,
                        role_select.value,
                    )
                    ui.notify("User created successfully", color="green")
                    dialog.close()
                    ui.navigate.to("/users")
                except Exception as e:
                    ui.notify(str(e), color="red")

        with ui.row().classes("justify-end w-full mt-4"):
            ui.button("Cancel", on_click=dialog.close).props("flat")
            ui.button("Create", on_click=create_user).props("color=primary")

    dialog.open()


@ui.page("/users")
def users_page() -> None:
    role = _get_user_role()
    is_admin = role == "admin"
    data = _load_user_data()

    ui.add_css("""
    .q-table tbody tr:hover {
        background-color: #f5f8ff;
        transition: 0.2s;
    }

    .users-table .q-table th {
        text-align: center;
    }

    .users-table .q-table td {
        text-align: center;
        vertical-align: middle;
    }
    """)

    def content() -> None:
        with ui.row().classes("w-full gap-3 flex-wrap"):
            _stat_card("Total Users", str(data["total_users"]), "group", "text-[#6fa1d8]")
            _stat_card("Active Users", str(data["active_count"]), "check_circle", "text-green-500")
            _stat_card("Inactive Users", str(data["inactive_count"]), "cancel", "text-orange-500")
            _stat_card("Admins", str(data["admin_count"]), "admin_panel_settings", "text-[#6fa1d8]")
            _stat_card("Staff", str(data["staff_count"]), "badge", "text-[#6fa1d8]")
            _stat_card("Total Movements", str(data["total_movements"]), "swap_horiz", "text-[#6fa1d8]")

        if is_admin:
            ui.button(
                "ADD USER",
                icon="add",
                on_click=_add_user_dialog,
            ).props("unelevated").classes(
                "bg-blue-500 text-white rounded-lg px-3 py-1.5 text-sm mb-4"
            )

        with ui.card().classes("w-full rounded-3xl p-6 shadow-sm mt-6"):
            ui.separator().classes("my-4")

            with ui.card().classes("w-full rounded-2xl p-4 shadow-sm mb-4"):
                with ui.row().classes("w-full items-center gap-3"):
                    search = ui.input(
                        placeholder="Search users..."
                    ).props("outlined dense clearable").classes("flex-1")

                    role_filter = ui.select(
                        ["All Roles", "admin", "staff"],
                        value="All Roles",
                    ).props("outlined dense").classes("w-48")

                    status_filter = ui.select(
                        ["All Statuses", "Active", "Inactive"],
                        value="All Statuses",
                    ).props("outlined dense").classes("w-48")

                    reset_button = ui.button(
                        "RESET",
                        icon="refresh",
                    ).props("flat").classes("text-blue-500")

            columns = [
                {"name": "user_id", "label": "ID", "field": "user_id", "align": "center"},
                {"name": "name", "label": "Name", "field": "name", "align": "center"},
                {"name": "role", "label": "Role", "field": "role", "align": "center"},
                {"name": "movements", "label": "Movements", "field": "movements", "align": "center"},
                {"name": "status", "label": "Status", "field": "status", "align": "center"},
            ]

            if is_admin:
                columns.append({
                    "name": "actions",
                    "label": "Actions",
                    "field": "actions",
                    "align": "center",
                })

            all_rows = data["rows"]

            table = ui.table(
                columns=columns,
                rows=all_rows,
                row_key="user_id",
                pagination=8,
            ).classes("w-full users-table")

            table.props("flat bordered separator=horizontal")
            search.bind_value(table, "filter")

            table.add_slot(
                "body-cell-role",
                """
                <q-td :props="props" class="text-center">
                    <q-badge
                        :color="props.row.role === 'admin' ? 'blue' : 'grey'"
                        rounded
                        class="px-3 py-1"
                    >
                        {{ props.row.role }}
                    </q-badge>
                </q-td>
                """,
            )

            table.add_slot(
                "body-cell-status",
                """
                <q-td :props="props" class="text-center">
                    <q-badge
                        :color="props.row.status === 'Active' ? 'green' : 'orange'"
                        rounded
                        class="px-3 py-1"
                    >
                        {{ props.row.status }}
                    </q-badge>
                </q-td>
                """,
            )

            table.add_slot(
                "body-cell-movements",
                """
                <q-td :props="props" class="text-center">
                    <div class="row items-center justify-center no-wrap" style="gap: 10px;">
                        <span style="width: 28px; text-align: right;">
                            {{ props.row.movements }}
                        </span>

                        <q-linear-progress
                            :value="Math.min(props.row.movements / 10, 1)"
                            size="8px"
                            rounded
                            color="primary"
                            track-color="grey-3"
                            style="width: 100px;"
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
                        <q-btn dense flat icon="edit" color="primary"
                            title="Change user role"
                            @click="$parent.$emit('change-role', props.row.user_id)" />

                        <q-btn dense flat icon="key" color="warning"
                            title="Reset password"
                            @click="$parent.$emit('reset-password', props.row.user_id)" />

                        <q-btn dense flat icon="delete" color="negative"
                            title="Delete user"
                            @click="$parent.$emit('delete-user', props.row.user_id)" />
                    </q-td>
                    """,
                )

                table.on("delete-user", lambda e: _delete_user(e.args))
                table.on("change-role", lambda e: _change_role_dialog(e.args))
                table.on("reset-password", lambda e: _reset_password_dialog(e.args))

            def apply_filters():
                filtered = all_rows.copy()

                if role_filter.value != "All Roles":
                    filtered = [
                        row for row in filtered
                        if row["role"] == role_filter.value
                    ]

                if status_filter.value != "All Statuses":
                    filtered = [
                        row for row in filtered
                        if row["status"] == status_filter.value
                    ]

                table.rows = filtered
                table.update()

            role_filter.on("update:model-value", lambda _: apply_filters())
            status_filter.on("update:model-value", lambda _: apply_filters())

            reset_button.on(
                "click",
                lambda: (
                    setattr(search, "value", ""),
                    setattr(role_filter, "value", "All Roles"),
                    setattr(status_filter, "value", "All Statuses"),
                    apply_filters(),
                ),
            )

        with ui.row().classes("w-full gap-6 flex-wrap"):
            with ui.card().classes("flex-1 min-w-[360px] rounded-3xl p-6 shadow-sm"):
                ui.label("Role Overview").classes("text-xl font-semibold text-gray-900")
                ui.label("Permission and role distribution.").classes("text-sm text-gray-500 mb-4")

                total = data["total_users"] or 1
                admin_percent = round((data["admin_count"] / total) * 100)
                staff_percent = round((data["staff_count"] / total) * 100)

                ui.label(f"Admins: {data['admin_count']} ({admin_percent}%)").classes(
                    "font-semibold text-blue-600"
                )
                ui.linear_progress(admin_percent / 100).classes("w-full mb-3")

                ui.label(f"Staff: {data['staff_count']} ({staff_percent}%)").classes(
                    "font-semibold text-gray-600"
                )
                ui.linear_progress(staff_percent / 100).classes("w-full mb-4")

            with ui.card().classes("flex-1 min-w-[360px] rounded-3xl p-6 shadow-sm"):
                ui.label("User Activity").classes("text-xl font-semibold text-gray-900")
                ui.label("Overview of user movement statistics.").classes("text-sm text-gray-500 mb-4")

                most_active = data["most_active_user"]

                if most_active:
                    ui.label("Most Active User").classes("text-sm text-gray-500")
                    ui.label(
                        f"{most_active['name']} — {most_active['movements']} movements"
                    ).classes("text-lg font-semibold text-[#0f172a] mb-4")

                with ui.row().classes("w-full justify-between mt-4"):
                    with ui.column().classes("gap-0"):
                        ui.label("Total Movements").classes("text-sm text-gray-500")
                        ui.label(str(data["total_movements"])).classes(
                            "text-2xl font-bold text-[#0f172a]"
                        )

                    with ui.column().classes("gap-0 items-end"):
                        ui.label("Users Without Movements").classes("text-sm text-gray-500")
                        ui.label(str(data["inactive_count"])).classes(
                            "text-2xl font-bold text-orange-500"
                        )

    render_shell(
        title="Users",
        subtitle="View application users and usage counts.",
        active_route="/users",
        content_builder=content,
    )