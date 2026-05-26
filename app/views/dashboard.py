from nicegui import ui

from app.data_access.db import engine, get_session
from app.data_access.dao import *
from app.services import *
from app.services.dashboard_services import DashboardService

from .layout import render_shell


dashboard_service = DashboardService(
    ProductServices(
        ProductDAO(engine),
        CategoryDAO(engine),
        StorageLocationDAO(engine),
    ),
    CategoryServices(
        CategoryDAO(engine),
        ProductDAO(engine),
    ),
    LocationServices(
        StorageLocationDAO(engine),
    ),
    UserService(
        UserDAO(engine),
    ),
    MovementService(
        ProductDAO(engine),
        UserDAO(engine),
        StockMovementDAO(engine),
        StorageLocationDAO(engine),
    ),
)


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


@ui.page("/dashboard")
def dashboard_page() -> None:
    with get_session() as session:
        data = dashboard_service.get_dashboard_data(session)

    def content() -> None:
        with ui.row().classes("w-full gap-4 flex-wrap"):
            _stat_card(
                "Total Products",
                str(data["total_products"]),
                "inventory_2",
                "text-[#6fa1d8]",
            )

            _stat_card(
                "Total Units",
                str(data["total_quantity"]),
                "stacked_line_chart",
                "text-[#6fa1d8]",
            )

            _stat_card(
                "Low Stock",
                str(data["low_stock"]),
                "warning",
                "text-amber-500",
            )

            _stat_card(
                "Movements",
                str(data["total_movements"]),
                "swap_horiz",
                "text-[#6fa1d8]",
            )

            _stat_card(
                "Categories",
                str(data["categories"]),
                "category",
                "text-[#6fa1d8]",
            )

            _stat_card(
                "Locations",
                str(data["locations"]),
                "location_on",
                "text-[#6fa1d8]",
            )

            _stat_card(
                "Users",
                str(data["users"]),
                "group",
                "text-[#6fa1d8]",
            )

        with ui.row().classes("w-full gap-6 flex-wrap items-start"):
            with ui.card().classes(
                "flex-1 min-w-[320px] rounded-2xl p-3 shadow-sm "
                "max-h-[320px] min-h-[320px] overflow-y-auto"
            ):
                with ui.column().classes("gap-0 mb-1"):
                    ui.label("Low stock").classes(
                        "text-xl font-semibold text-gray-900 leading-tight"
                    )

                    ui.label("Showing 5 most critical items").classes(
                        "text-sm text-gray-500 leading-tight"
                    )

                ui.separator().classes("my-1")

                if not data["low_stock_products"]:
                    ui.label("No low stock items right now.").classes(
                        "text-base text-gray-500"
                    )
                else:
                    for product in data["low_stock_products"]:
                        with ui.card().classes(
                            "mb-2 w-full rounded-xl bg-[#fff7e8] "
                            "p-3 shadow-none"
                        ):
                            with ui.row().classes("items-center justify-between"):
                                with ui.column().classes("gap-0"):
                                    ui.label(product.name).classes(
                                        "text-base font-semibold "
                                        "text-gray-900 leading-tight"
                                    )

                                    ui.label(
                                        f"Minimum: {product.minimum_stock}"
                                    ).classes("text-xs text-gray-500")

                                ui.label(str(product.quantity)).classes(
                                    "text-xl font-bold text-amber-600"
                                )

            with ui.card().classes(
                "flex-1 min-w-[320px] rounded-2xl p-3 shadow-sm "
                "max-h-[320px] min-h-[320px] overflow-y-auto"
            ):
                with ui.column().classes("gap-0 mb-1"):
                    ui.label("Recent movements").classes(
                        "text-xl font-semibold text-gray-900 leading-tight"
                    )

                    ui.label("Latest inventory activity.").classes(
                        "text-sm text-gray-500 leading-tight"
                    )

                ui.separator().classes("my-1")

                if not data["recent_movements"]:
                    ui.label("No movements yet.").classes(
                        "text-base text-gray-500"
                    )
                else:
                    for movement in data["recent_movements"]:
                        with ui.card().classes(
                            "mb-2 w-full rounded-2xl bg-[#fff7e8] "
                            "p-3 shadow-none ring-1 ring-gray-100"
                        ):
                            with ui.row().classes("items-center justify-between"):
                                with ui.column().classes("gap-0"):
                                    ui.label(movement["product"]).classes(
                                        "text-base font-semibold text-gray-900"
                                    )

                                    ui.label(
                                        f"{movement['user']} • "
                                        f"{movement['timestamp']}"
                                    ).classes("text-xs text-gray-500")

                                ui.label(
                                    f"{movement['movement_type']} · "
                                    f"{movement['quantity']}"
                                ).classes(
                                    "text-sm font-semibold text-[#2f6fb1]"
                                )

        with ui.row().classes("w-full gap-6 flex-wrap items-start"):
            with ui.card().classes(
                "flex-1 min-w-[420px] h-[430px] rounded-3xl p-6 shadow-sm"
            ):
                ui.label("Products by Category").classes(
                    "text-xl font-semibold text-gray-900 mb-4"
                )

                if not data["category_chart_data"]:
                    ui.label("No products available for chart.").classes(
                        "text-gray-500"
                    )
                else:
                    ui.echart({
                        "tooltip": {
                            "trigger": "item",
                            "formatter": "{b}: {c} products ({d}%)",
                        },
                        "legend": {
                            "orient": "vertical",
                            "right": "5%",
                            "top": "center",
                        },
                        "series": [
                            {
                                "name": "Products by Category",
                                "type": "pie",
                                "radius": ["50%", "72%"],
                                "center": ["35%", "50%"],
                                "data": data["category_chart_data"],
                                "label": {
                                    "show": True,
                                    "position": "outside",
                                    "formatter": "{d}%",
                                    "fontSize": 14,
                                    "fontWeight": "bold",
                                    "color": "#374151",
                                },
                                "labelLine": {
                                    "show": True,
                                },
                                "emphasis": {
                                    "itemStyle": {
                                        "shadowBlur": 10,
                                        "shadowOffsetX": 0,
                                        "shadowColor": "rgba(0, 0, 0, 0.3)",
                                    }
                                },
                            }
                        ],
                    }).classes("w-full h-80")

            with ui.card().classes(
                "flex-1 min-w-[420px] h-[430px] rounded-3xl p-6 shadow-sm"
            ):
                ui.label("Stock by Location").classes(
                    "text-xl font-semibold text-gray-900 mb-4"
                )

                if not data["location_units"]:
                    ui.label("No location data available.").classes(
                        "text-gray-500"
                    )
                else:
                    ui.echart({
                        "tooltip": {
                            "trigger": "axis",
                        },
                        "xAxis": {
                            "type": "value",
                            "name": "Units",
                            "nameLocation": "middle",
                            "nameGap": 30,
                            
                        },
                        "yAxis": {
                            "type": "category",
                            "data": data["location_names"],
                        },
                        "series": [
                            {
                                "name": "Units",
                                "type": "bar",
                                "data": data["location_units"],
                                "itemStyle": {
                                    "color": "#4f73df",
                                },
                            }
                        ],
                    }).classes("w-full h-80")

    render_shell(
        title="Dashboard",
        subtitle="Overview of inventory",
        active_route="/dashboard",
        content_builder=content,
    )