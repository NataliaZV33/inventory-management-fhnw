from nicegui import ui
import json

from app.data_access.db import engine, get_session
from app.data_access.dao import ProductDAO, CategoryDAO, StorageLocationDAO
from app.services.product_services import ProductServices
from app.services.category_services import CategoryServices
from app.services.location_services import LocationServices
from app.views.auth_state import current_user
from app.views.dashboard import _stat_card

from .layout import render_shell

product_service = ProductServices(
    ProductDAO(engine),
    CategoryDAO(engine),
    StorageLocationDAO(engine),
)

category_service = CategoryServices(
    CategoryDAO(engine),
    ProductDAO(engine),
)

location_service = LocationServices(
    StorageLocationDAO(engine),
)

def _load_product_page_data() -> dict:
    with get_session() as session:
        return {
            "rows": product_service.build_product_rows(session),
            "categories": category_service.get_all_categories(session),
            "locations": location_service.get_all_storage_locations(session),
        }


def _get_product_statistics(rows: list[dict]) -> dict:
    return product_service.get_product_statistics(rows)


def _delete_product(row: dict) -> None:
    try:
        with get_session() as session:
            product_service.delete_product(
                session,
                row["product_id"],
            )

        ui.notify(
            "Product deleted successfully",
            type="positive",
        )

        ui.navigate.reload()

    except ValueError as error:
        ui.notify(
            str(error),
            type="negative",
        )


def _add_product_dialog() -> None:
    try:
        with get_session() as session:
            categories = category_service.get_all_categories(session)
            locations = location_service.get_all_storage_locations(session)

        if not categories or not locations:
            ui.notify(
                "Please add categories and locations first",
                type="warning",
            )
            return

        options_cat = {
            category.category_id: category.name
            for category in categories
        }

        options_loc = {
            location.storage_location_id: location.name
            for location in locations
        }

        with ui.dialog() as dialog, ui.card().classes("w-96"):
            ui.label("Add Product").classes("text-lg font-semibold")

            name = ui.input("Name").classes("w-full")

            category = ui.select(
                options=options_cat,
                label="Category",
                value=next(iter(options_cat)),
            ).classes("w-full")

            location = ui.select(
                options=options_loc,
                label="Storage Location",
                value=next(iter(options_loc)),
            ).classes("w-full")

            quantity = ui.number(
                "Quantity",
                value=0,
            ).classes("w-full")

            minimum_stock = ui.number(
                "Min stock",
                value=0,
            ).classes("w-full")

            status = ui.select(
                options={
                    "active": "Active",
                    "inactive": "Inactive",
                },
                label="Status",
                value="active",
            ).classes("w-full")

            def save_new() -> None:
                try:
                    quantity_value = int(quantity.value)
                    minimum_stock_value = int(minimum_stock.value)

                except (TypeError, ValueError):
                    ui.notify(
                        "Quantity and minimum stock must contain only numbers",
                        type="negative",
                    )
                    return

                data = {
                    "name": name.value,
                    "category_id": category.value,
                    "storage_location_id": location.value,
                    "quantity": quantity_value,
                    "minimum_stock": minimum_stock_value,
                    "status": status.value,
                }

                try:
                    with get_session() as session:
                        product_service.create_product(
                            session,
                            data,
                            user_id=current_user["user_id"],
                        )

                    ui.notify(
                        "Product created",
                        type="positive",
                    )

                    dialog.close()
                    ui.navigate.reload()

                except ValueError as error:
                    ui.notify(
                        str(error),
                        type="negative",
                    )

            with ui.row().classes("justify-end w-full"):
                ui.button(
                    "Cancel",
                    on_click=dialog.close,
                )

                ui.button(
                    "Create",
                    color="primary",
                    on_click=save_new,
                )

        dialog.open()

    except Exception as error:
        ui.notify(
            f"Error: {str(error)}",
            type="negative",
        )


def _handle_product_save(event_args) -> None:
    payload = event_args

    if isinstance(payload, list):
        payload = payload[0]

    if not isinstance(payload, dict):
        return

    row = payload.get("row")
    field = payload.get("field")

    if not row or not field:
        return

    data = {}

    if field == "category":
        data["category_id"] = int(row.get("category_id", 0))

    elif field == "storage_location":
        data["storage_location_id"] = int(
            row.get("storage_location_id", 0)
        )

    else:
        data[field] = row[field]

    try:
        with get_session() as session:
            product_service.update_product(
                session,
                row["product_id"],
                data,
                user_id=current_user["user_id"],
            )

        ui.notify(
            "Product updated",
            type="positive",
        )

        ui.navigate.reload()

    except ValueError as error:
        ui.notify(
            str(error),
            type="negative",
        )

@ui.page("/products")
def products_page() -> None:
    def content() -> None:
        data = _load_product_page_data()
        all_rows = data["rows"]
        categories = data["categories"]
        locations = data["locations"]

        stats = _get_product_statistics(all_rows)

        total_products = stats["total_products"]
        low_stock = stats["low_stock"]
        category_count = stats["category_count"]
        total_units = stats["total_units"]
        status_values = stats["status_values"]
        search_value = {"value": ""}
        category_filter_value = {"value": "all"}
        status_filter_value = {"value": "all"}
        

        table = None
        table_count_label = None

        def get_filtered_rows() -> list[dict]:
            text = search_value["value"].strip().lower()
            selected_category = category_filter_value["value"]
            selected_status = status_filter_value["value"]
            

            filtered: list[dict] = []
            for row in all_rows:
                if selected_category != "all" and str(row.get("category_id")) != str(selected_category):
                    continue
                if selected_status != "all" and str(row.get("status", "")).lower() != str(selected_status).lower():
                    continue
                

                if text:
                    haystack = " ".join(
                        [
                            str(row.get("name", "")),
                            str(row.get("category", "")),
                            str(row.get("storage_location", "")),
                            str(row.get("status", "")),
                            str(row.get("product_id", "")),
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
                table_count_label.set_text(f"Showing {len(filtered)} of {len(all_rows)} products")

        with ui.column().classes("w-full gap-5"):
            with ui.row().classes("w-full justify-start"):
             ui.button("Add Product", icon="add", color="primary", on_click=_add_product_dialog) \
        .props("unelevated") \
        .classes("rounded-xl px-4")

            with ui.row().classes("w-full gap-4 flex-wrap"):
                stat_cards = [
                    ("inventory_2", "Total Products", str(total_products), "text-[#6fa1d8]"),
                    ("warning", "Low Stock", str(low_stock), "text-amber-500"),
                    ("category", "Categories", str(category_count), "text-[#6fa1d8]"),
                    ("widgets", "Total Units", str(total_units), "text-purple-500"),
                ]
                for icon_name, label_text, value_text, icon_style in stat_cards:
                    _stat_card(
                        label_text,
                        value_text,
                        icon_name,
                        icon_style,
                    )

            with ui.card().classes("w-full rounded-2xl p-4 shadow-sm border border-gray-100"):
                with ui.row().classes("w-full items-center gap-3"):
                    search_input = ui.input(placeholder="Search products...").props("outlined dense clearable")
                    search_input.classes("w-[35%]")

                    category_options = {"all": "All Categories", **{str(c.category_id): c.name for c in categories}}
                    category_select = ui.select(
                        options=category_options,
                        value="all",
                    ).props("outlined dense")
                    category_select.classes("w-[23%]")

                    status_options = {"all": "All Statuses", **{s: s.capitalize() for s in status_values}}
                    status_select = ui.select(
                        options=status_options,
                        value="all",
                    ).props("outlined dense")
                    status_select.classes("w-[23%]")

                    def reset_filters() -> None:
                        search_input.value = ""
                        category_select.value = "all"
                        status_select.value = "all"
                        search_value["value"] = ""
                        category_filter_value["value"] = "all"
                        status_filter_value["value"] = "all"
                        refresh_table()

                    ui.space()
                   
                    ui.button("Reset", icon="refresh", on_click=reset_filters).props("flat")

                    search_input.on_value_change(lambda e: (search_value.__setitem__("value", e.value or ""), refresh_table()))
                    category_select.on_value_change(lambda e: (category_filter_value.__setitem__("value", e.value or "all"), refresh_table()))
                    status_select.on_value_change(lambda e: (status_filter_value.__setitem__("value", e.value or "all"), refresh_table()))

            with ui.card().classes("w-full rounded-2xl p-0 shadow-sm border border-gray-100 overflow-hidden"):
                filtered_rows = get_filtered_rows()
                table = ui.table(
                    columns=[
                        {"name": "product_id", "label": "ID", "field": "product_id", "sortable": True},
                        {"name": "name", "label": "Product Name", "field": "name", "sortable": True},
                        {"name": "category", "label": "Category", "field": "category", "sortable": True},
                        {"name": "storage_location", "label": "Location", "field": "storage_location", "sortable": True},
                        {"name": "quantity", "label": "Quantity", "field": "quantity", "sortable": True, "align": "center"},
                        {"name": "minimum_stock", "label": "Min. Stock", "field": "minimum_stock", "sortable": True, "align": "center"},
                        {"name": "status", "label": "Status", "field": "status", "sortable": True},
                        {"name": "actions", "label": "Actions", "field": "actions"},
                    ],
                    rows=filtered_rows,
                    row_key="product_id",
                    pagination={"rowsPerPage": 8, "sortBy": "product_id", "descending": False},
                ).props(
                    'flat bordered separator="horizontal" row-class="(row) => row._editing_row ? \'bg-blue-1\' : \'\'"'
                ).classes("w-full")

                table.add_slot(
                    "body-cell-name",
                    """
<q-td :props="props" :class="props.row._editing_row ? 'bg-blue-1' : ''">
  <div v-if="!props.row._editing_field || props.row._editing_field !== 'name'"
       @click="props.row._editing_row ? props.row._editing_field = 'name' : null">
       {{ props.value || '(Unnamed Product)' }}
  </div>
  <q-input v-else dense v-model="props.row.name"
           @blur="$parent.$emit('save', {row: props.row, field: 'name'})"
           @keyup.enter="$parent.$emit('save', {row: props.row, field: 'name'})" />
</q-td>
""",
                )

                table.add_slot(
    "body-cell-quantity",
    """
<q-td :props="props" :class="props.row._editing_row ? 'bg-blue-1' : ''">
  <div v-if="!props.row._editing_field || props.row._editing_field !== 'quantity'"
       @click="props.row._editing_row ? props.row._editing_field = 'quantity' : null">

    <div class="row items-center justify-center q-gutter-xs">
      <span>{{ props.value }}</span>

      <q-icon
        v-if="Number(props.row.quantity) <= Number(props.row.minimum_stock)"
        name="warning"
        color="amber"
        size="16px">
        <q-tooltip>Low stock: below minimum level</q-tooltip>
      </q-icon>
    </div>

  </div>

  <q-input v-else dense type="number" v-model="props.row.quantity"
           @blur="$parent.$emit('save', {row: props.row, field: 'quantity'})"
           @keyup.enter="$parent.$emit('save', {row: props.row, field: 'quantity'})" />
</q-td>
""",
)
                table.add_slot(
                    "body-cell-minimum_stock",
                    """
<q-td :props="props" :class="props.row._editing_row ? 'bg-blue-1' : ''">
  <div v-if="!props.row._editing_field || props.row._editing_field !== 'minimum_stock'"
       @click="props.row._editing_row ? props.row._editing_field = 'minimum_stock' : null">
       {{ props.value }}
  </div>
  <q-input v-else dense type="number" v-model="props.row.minimum_stock"
           @blur="$parent.$emit('save', {row: props.row, field: 'minimum_stock'})"
           @keyup.enter="$parent.$emit('save', {row: props.row, field: 'minimum_stock'})" />
</q-td>
""",
                )

                cat_options_list = [{"label": c.name, "value": c.category_id} for c in categories]
                cat_options_json = json.dumps(cat_options_list)
                table.add_slot(
                    "body-cell-category",
                    f"""
<q-td :props="props" :class="props.row._editing_row ? 'bg-blue-1' : ''">
  <div v-if="props.row._editing_field !== 'category'"
       @click="props.row._editing_row ? props.row._editing_field = 'category' : null">
    <span class="text-slate-700 font-medium">{{{{ props.value }}}}</span>
  </div>
  <q-select v-else dense emit-value map-options v-model="props.row.category_id"
            :options='{cat_options_json}'
            @update:model-value="$parent.$emit('save', {{row: props.row, field: 'category'}})" />
""",
                )

                loc_options_list = [{"label": l.name, "value": l.storage_location_id} for l in locations]
                loc_options_json = json.dumps(loc_options_list)
                table.add_slot(
                    "body-cell-storage_location",
                    f"""
<q-td :props="props" :class="props.row._editing_row ? 'bg-blue-1' : ''">
  <div v-if="props.row._editing_field !== 'storage_location'"
       @click="props.row._editing_row ? props.row._editing_field = 'storage_location' : null">
    {{{{ props.value }}}}
  </div>
  <q-select v-else dense emit-value map-options v-model="props.row.storage_location_id"
            :options='{loc_options_json}'
            @update:model-value="$parent.$emit('save', {{row: props.row, field: 'storage_location'}})" />
</q-td>
""",
                )

                table.add_slot(
                    "body-cell-status",
                    """
<q-td :props="props" :class="props.row._editing_row ? 'bg-blue-1' : ''">
  <div v-if="!props.row._editing_field || props.row._editing_field !== 'status'"
       @click="props.row._editing_row ? props.row._editing_field = 'status' : null">
    <q-badge rounded
             :color="String(props.row.status || '').toLowerCase() === 'active' ? 'green-1' : 'grey-3'"
             :text-color="String(props.row.status || '').toLowerCase() === 'active' ? 'positive' : 'dark'">
      {{ props.value }}
    </q-badge>
  </div>
  <q-select
  v-else
  dense
  emit-value
  map-options
  v-model="props.row.status"
  :options="[
    {label: 'Active', value: 'active'},
    {label: 'Inactive', value: 'inactive'}
  ]"
  @update:model-value="$parent.$emit('save', {row: props.row, field: 'status'})"
/>
</q-td>
""",
                )

                table.add_slot(
                    "body-cell-actions",
                    """
<q-td :props="props">
  <div class="row items-center q-gutter-xs no-wrap justify-end">
    <q-btn round dense flat :color="props.row._editing_row ? 'primary' : 'grey-7'"
           :icon="props.row._editing_row ? 'check_circle' : 'edit'"
           @click="props.row._editing_row = !props.row._editing_row; if (!props.row._editing_row) props.row._editing_field = null">
      <q-tooltip>{{ props.row._editing_row ? 'Finish Inline Edit' : 'Inline Edit' }}</q-tooltip>
    </q-btn>
    <q-btn round dense flat color="negative" icon="delete"
           @click="$parent.$emit('delete', props.row)">
      <q-tooltip>Delete Product</q-tooltip>
    </q-btn>
  </div>
</q-td>
""",
                )

                table.on("delete", lambda e: _delete_product(e.args))
                table.on("save", lambda e: _handle_product_save(e.args))

                with ui.row().classes("w-full justify-between items-center px-4 py-3 text-sm text-slate-500"):
                    table_count_label = ui.label(f"Showing {len(filtered_rows)} of {len(all_rows)} products")
                    ui.label("Tip: Click edit, then click a cell to update inline.")

            if not all_rows:
                ui.notify("No products found.", type="warning")

    render_shell("Products", "Inventory items and their details.", "/products", content)
