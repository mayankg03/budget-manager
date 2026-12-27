from datetime import date
import importlib
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
_app_dir = os.path.dirname(os.path.abspath(__file__))
if _app_dir not in sys.path:
    sys.path.insert(0, _app_dir)

import flet as ft

# Universal dropdown import resolution across all Flet versions
try:
    from flet import dropdown
except Exception:
    try:
        dropdown = importlib.import_module("flet.dropdown")
    except Exception:
        dropdown = getattr(ft, "dropdown", None)

if not hasattr(ft, "dropdown") and dropdown is not None:
    ft.dropdown = dropdown

# Universal cross-version Enum resolution for Icons and Colors
Icons = getattr(ft, "Icons", getattr(ft, "icons", None))
Colors = getattr(ft, "Colors", getattr(ft, "colors", None))

try:
    from app.analytics import AnalyticsEngine
    from app.config import config
    from app.database import DatabaseManager
    from app.models import PaymentMode, TransactionCreate, TransactionType
    from app.sync_service import SyncEngine
except ModuleNotFoundError:
    from analytics import AnalyticsEngine
    from config import config
    from database import DatabaseManager
    from models import PaymentMode, TransactionCreate, TransactionType
    from sync_service import SyncEngine

EXPENSE_TAXONOMY = {
    "Living & Rent": [
        "PG / Hostel Rent",
        "Flat Rent",
        "Maintenance & Society",
        "Tiffin & Meal Plan",
        "Laundry & Dry Clean",
        "Room Furnishing & Repairs",
    ],
    "Food & Dining": [
        "Daily Groceries & Kirana",
        "Dairy & Milk",
        "Fresh Fruits & Vegetables",
        "Campus Canteen & Tea",
        "Dine Out & Restaurants",
        "Food Delivery (Swiggy/Zomato)",
    ],
    "Travel & Commute": [
        "Metro & Subways",
        "City Bus",
        "Local Train",
        "Auto Rickshaw & E-Rickshaw",
        "Cabs & Bike Taxis (Ola/Uber/Rapido)",
        "Long-Distance Bus/Train/Flight",
        "Personal Vehicle",
        "Parking, Tolls & FASTag",
        "Vehicle Service & Repairs",
    ],
    "Academics & Career": [
        "Semester Tuition Fee",
        "Hostel & Campus Dues",
        "Examination & Registration Fee",
        "Textbooks & Reading Material",
        "Photocopy, Xerox & Printouts",
        "Notebooks, Pens & Desk Supplies",
        "Fine Art Supplies (Sheets/Inks/Paints)",
        "Digital Art (Stylus Nibs/Tools)",
        "Certifications & Upskilling",
    ],
    "Health & Medical": [
        "Doctor & Clinic Consultation",
        "Dentist & Orthodontics",
        "Prescription Medicines",
        "OTC Medicines & First Aid",
        "Diagnostic Lab Tests & Scans",
        "Eye Care & Spectacles",
        "Gym Membership & Sports Fees",
        "Protein & Health Supplements",
    ],
    "Bills & Utilities": [
        "Mobile Prepaid/Postpaid Recharge",
        "Wi-Fi & Fiber Broadband",
        "Electricity Bill",
        "Water Bill",
        "Digital Subscriptions (OTT/Cloud/Music)",
    ],
    "Shopping & Personal": [
        "Clothing & Apparel",
        "Footwear & Shoes",
        "Toiletries & Personal Care",
        "Salon, Haircut & Grooming",
        "Electronics & Accessories",
        "Household Essentials",
    ],
    "Leisure & Social": [
        "Cinema & Movie Tickets",
        "Concerts & Campus Events",
        "Parties & Social Gatherings",
        "Gifts & Celebrations",
    ],
    "Other": [],
}

INCOME_TAXONOMY = {
    "Pocket Money / Allowance": [
        "Monthly Family Support",
        "Emergency Home Transfer",
    ],
    "Salary / Stipend": [
        "Corporate Internship Stipend",
        "Full-time Monthly Salary",
        "Academic Assistantship",
    ],
    "Freelance & Projects": [
        "Technical / Coding Task",
        "Analytics Consulting",
        "Design Commission",
    ],
    "Scholarships & Awards": ["Merit Scholarship", "Competition Prize Money"],
    "Reimbursements & Refunds": [
        "Splitwise Group Refund",
        "Order Return Refund",
    ],
    "Investment & Interest": ["Savings Bank Interest", "FD Interest / Dividend"],
    "Gift & Cash Received": ["Birthday Gift Shagun", "Festival Cash"],
    "Other Income": [],
}

DEBT_TAXONOMY = {
    "Lent (Given to Others)": [
        "Group Food Bill Paid",
        "Shared Cab Split",
        "Cash Lent to Friend",
    ],
    "Borrowed (Taken from Others)": [
        "Emergency Cash from Peer",
        "Temporary Bill Split Advance",
    ],
}

VEHICLE_FUEL_OPTIONS = [
    "Fuel: Petrol",
    "Fuel: Diesel",
    "Fuel: CNG",
    "Maintenance / Mechanic",
    "Parking / Toll",
]

CATEGORY_ICONS = {
    "Living & Rent": getattr(Icons, "HOME", "home"),
    "Food & Dining": getattr(Icons, "FASTFOOD_OUTLINED", "fastfood"),
    "Travel & Commute": getattr(
        Icons, "DIRECTIONS_TRANSIT_OUTLINED", "directions_transit"
    ),
    "Academics & Career": getattr(Icons, "SCHOOL_OUTLINED", "school"),
    "Health & Medical": getattr(Icons, "LOCAL_HOSPITAL_OUTLINED", "local_hospital"),
    "Bills & Utilities": getattr(Icons, "RECEIPT_LONG_OUTLINED", "receipt_long"),
    "Shopping & Personal": getattr(Icons, "SHOPPING_BAG_OUTLINED", "shopping_bag"),
    "Leisure & Social": getattr(Icons, "THEATERS_OUTLINED", "theaters"),
    "Other": getattr(Icons, "MORE_HORIZ_OUTLINED", "more_horiz"),
    "Pocket Money / Allowance": getattr(
        Icons, "ACCOUNT_BALANCE_WALLET_OUTLINED", "account_balance_wallet"
    ),
    "Salary / Stipend": getattr(Icons, "WORK_OUTLINED", "work"),
    "Freelance & Projects": getattr(Icons, "LAPTOP_MAC_OUTLINED", "laptop_mac"),
    "Scholarships & Awards": getattr(Icons, "EMOJI_EVENTS_OUTLINED", "emoji_events"),
    "Reimbursements & Refunds": getattr(
        Icons, "ASSIGNMENT_RETURN_OUTLINED", "assignment_return"
    ),
    "Investment & Interest": getattr(Icons, "TRENDING_UP_OUTLINED", "trending_up"),
    "Gift & Cash Received": getattr(Icons, "CARD_GIFTCARD", "card_giftcard"),
    "Other Income": getattr(Icons, "SAVINGS_OUTLINED", "savings"),
    "Lent (Given to Others)": getattr(Icons, "CALL_MADE_OUTLINED", "call_made"),
    "Borrowed (Taken from Others)": getattr(
        Icons, "CALL_RECEIVED_OUTLINED", "call_received"
    ),
}


def main(page: ft.Page):
    try:
        _run_app(page)
    except Exception as ex:
        import traceback
        err = traceback.format_exc()
        page.clean()
        page.add(
            ft.Container(
                padding=20,
                expand=True,
                bgcolor="#121212",
                content=ft.Column([
                    ft.Text("Budget Manager Startup Diagnostics", color=getattr(Colors, "RED_400", "red"), size=20, weight=ft.FontWeight.BOLD),
                    ft.Text(f"Error: {ex}", color=getattr(Colors, "WHITE", "white"), size=14, weight=ft.FontWeight.BOLD),
                    ft.Divider(color=getattr(Colors, "RED_400", "red")),
                    ft.Text(err, color=getattr(Colors, "YELLOW_300", "yellow"), size=11, selectable=True)
                ], scroll=ft.ScrollMode.AUTO)
            )
        )
        page.update()

def _run_app(page: ft.Page):
    db = DatabaseManager()
    analytics = AnalyticsEngine(db)
    sync_engine = SyncEngine(db)

    # 1. Dark Theme Persistence
    saved_theme = db.get_preference("theme_mode", "LIGHT")
    page.theme_mode = ft.ThemeMode.DARK if saved_theme == "DARK" else ft.ThemeMode.LIGHT

    # 2. Adaptive Viewport Optimization (Multi-Platform Safe)
    page.title = "Budget Manager"
    page.padding = 0

    if str(getattr(page, "platform", "")).lower() in [
        "windows",
        "macos",
        "linux",
        "pageplatform.windows",
        "pageplatform.macos",
        "pageplatform.linux",
    ]:
        try:
            if hasattr(page, "window") and hasattr(page.window, "width"):
                page.window.width = 480
                page.window.height = 880
                page.window.min_width = 380
                page.window.min_height = 640
            else:
                page.window_width = 480
                page.window_height = 880
                page.window_min_width = 380
                page.window_min_height = 640
        except Exception:
            pass

    sync_engine.sync()

    current_selected_date = date.today().isoformat()
    current_month = date.today().strftime("%Y-%m")
    is_balance_masked = False

    COLOR_INCOME_TEXT = getattr(Colors, "GREEN_800", "green")
    COLOR_INCOME_BADGE = getattr(Colors, "GREEN_100", "#d4edda")
    COLOR_EXPENSE_TEXT = getattr(Colors, "RED_800", "red")
    COLOR_EXPENSE_BADGE = getattr(Colors, "RED_100", "#f8d7da")
    COLOR_DEBT_TEXT = getattr(Colors, "ORANGE_900", "orange")
    COLOR_DEBT_BADGE = getattr(Colors, "ORANGE_100", "#fff3cd")

    def get_cat_icon(cat: str):
        return CATEGORY_ICONS.get(cat, getattr(Icons, "LABEL_OUTLINE", "label"))

    balance_text = ft.Text(
        "₹0.00",
        size=28,
        weight=ft.FontWeight.BOLD,
        color=getattr(Colors, "GREEN_700", "green"),
    )

    def refresh_balance():
        bal = db.get_current_balance()
        if is_balance_masked:
            balance_text.value = "₹ ••••••••"
            balance_text.color = getattr(Colors, "GREY_600", "grey")
        else:
            balance_text.value = f"₹{bal:,.2f}"
            balance_text.color = (
                getattr(Colors, "GREEN_700", "green")
                if bal >= 0
                else getattr(Colors, "RED_700", "red")
            )
        page.update()

    def toggle_balance_mask(e):
        nonlocal is_balance_masked
        is_balance_masked = not is_balance_masked
        balance_mask_icon.icon = (
            getattr(Icons, "VISIBILITY_OFF", "visibility_off")
            if is_balance_masked
            else getattr(Icons, "VISIBILITY", "visibility")
        )
        refresh_balance()

    balance_mask_icon = ft.IconButton(
        icon=getattr(Icons, "VISIBILITY", "visibility"),
        tooltip="Mask/Reveal Net Balance",
        on_click=toggle_balance_mask,
    )

    # ----------------------------------------------------
    # TRANSACTION MODAL
    # ----------------------------------------------------
    type_toggle = ft.SegmentedButton(
        segments=[
            ft.Segment(value="EXPENSE", label=ft.Text("Spent")),
            ft.Segment(value="INCOME", label=ft.Text("Got")),
            ft.Segment(value="LENT", label=ft.Text("Lent")),
            ft.Segment(value="BORROWED", label=ft.Text("Borrowed")),
        ],
        selected={"EXPENSE"},
    )

    amount_field = ft.TextField(
        label="Amount (₹)",
        keyboard_type=ft.KeyboardType.NUMBER,
        prefix_text="₹ ",
        hint_text="e.g. 150",
        autofocus=True,
    )

    main_category_dropdown = ft.Dropdown(label="Category")
    sub_category_dropdown = ft.Dropdown(label="Sub-Category", visible=False)
    sub_detail_dropdown = ft.Dropdown(label="Vehicle Fuel / Upkeep", visible=False)

    other_reason_field = ft.TextField(
        label="Note / Specific Detail (Optional)",
        hint_text="e.g., Canteen Samosa, Drawing Sheets, Petrol",
    )

    counterparty_field = ft.TextField(
        label="To Whom Given",
        hint_text="e.g., Roommate, Petrol Pump, Kirana Store",
    )

    location_field = ft.TextField(
        label="Place / Channel",
        hint_text="e.g., Campus Bunk, Swiggy, UPI Merchant",
    )

    payment_mode_dropdown = ft.Dropdown(
        label="Payment Channel",
        options=[
            ft.dropdown.Option("UPI"),
            ft.dropdown.Option("Cash"),
            ft.dropdown.Option("Card/Bank"),
        ],
        value="UPI",
    )

    def on_sub_category_changed(e):
        sub_val = sub_category_dropdown.value or ""
        if sub_val == "Personal Vehicle":
            sub_detail_dropdown.options = [
                ft.dropdown.Option(opt) for opt in VEHICLE_FUEL_OPTIONS
            ]
            sub_detail_dropdown.value = VEHICLE_FUEL_OPTIONS[0]
            sub_detail_dropdown.visible = True
        else:
            sub_detail_dropdown.visible = False
            sub_detail_dropdown.value = None
        page.update()

    sub_category_dropdown.on_change = on_sub_category_changed

    def on_main_category_changed(e):
        selected_main = main_category_dropdown.value or ""
        selected_type = list(type_toggle.selected or {"EXPENSE"})[0]

        if selected_main in ["Other", "Other Income"]:
            sub_category_dropdown.visible = False
            sub_category_dropdown.value = None
            sub_detail_dropdown.visible = False
            sub_detail_dropdown.value = None
            other_reason_field.label = "Description / Item (Required)"
            other_reason_field.focus()
            page.update()
            return

        other_reason_field.label = "Note / Specific Detail (Optional)"
        other_reason_field.error_text = None

        subs = []
        if selected_type == "INCOME":
            subs = INCOME_TAXONOMY.get(selected_main, [])
        elif selected_type in ["LENT", "BORROWED"]:
            subs = DEBT_TAXONOMY.get(selected_main, [])
        else:
            subs = EXPENSE_TAXONOMY.get(selected_main, [])

        if subs:
            sub_category_dropdown.options = [ft.dropdown.Option(s) for s in subs]
            sub_category_dropdown.value = subs[0]
            sub_category_dropdown.visible = True
            on_sub_category_changed(None)
        else:
            sub_category_dropdown.visible = False
            sub_category_dropdown.value = None
            sub_detail_dropdown.visible = False
            sub_detail_dropdown.value = None

        page.update()

    main_category_dropdown.on_change = on_main_category_changed

    def reload_categories():
        selected_type = list(type_toggle.selected or {"EXPENSE"})[0]
        if selected_type == "INCOME":
            cats = list(INCOME_TAXONOMY.keys())
        elif selected_type in ["LENT", "BORROWED"]:
            cats = list(DEBT_TAXONOMY.keys())
        else:
            cats = list(EXPENSE_TAXONOMY.keys())

        main_category_dropdown.options = [ft.dropdown.Option(c) for c in cats]
        if cats:
            main_category_dropdown.value = cats[0]
        on_main_category_changed(None)

    def on_type_changed(e):
        selected_type = list(type_toggle.selected or {"EXPENSE"})[0]
        if selected_type == "INCOME":
            counterparty_field.label = "From Whom Received"
            location_field.label = "Source / Account"
        elif selected_type == "LENT":
            counterparty_field.label = "To Whom Lent (Person Name)"
            location_field.label = "Purpose / Bill Split Reference"
        elif selected_type == "BORROWED":
            counterparty_field.label = "From Whom Borrowed (Lender)"
            location_field.label = "Repayment Note / Channel"
        else:
            counterparty_field.label = "To Whom Given"
            location_field.label = "Place / Channel"

        reload_categories()
        page.update()

    type_toggle.on_change = on_type_changed

    def close_tx_dialog(e=None):
        tx_dialog.open = False
        page.update()

    def save_transaction(e=None):
        if not amount_field.value:
            amount_field.error_text = "Please enter an amount"
            amount_field.focus()
            page.update()
            return

        try:
            val = float(amount_field.value)
            if val <= 0:
                amount_field.error_text = "Must be greater than 0"
                amount_field.focus()
                page.update()
                return
        except ValueError:
            amount_field.error_text = "Invalid number"
            amount_field.focus()
            page.update()
            return

        selected_cat = main_category_dropdown.value or "Other"
        note_text = other_reason_field.value.strip() if other_reason_field.value else ""

        if selected_cat in ["Other", "Other Income"] and not note_text:
            other_reason_field.error_text = "Required for 'Other' category"
            other_reason_field.focus()
            page.update()
            return

        selected_type_str = list(type_toggle.selected or {"EXPENSE"})[0]
        tx_type = TransactionType(selected_type_str)
        mode = PaymentMode(payment_mode_dropdown.value or "UPI")

        tx = TransactionCreate(
            amount=val,
            type=tx_type,
            category=selected_cat,
            sub_category=(
                sub_category_dropdown.value if sub_category_dropdown.visible else None
            ),
            sub_detail=(
                sub_detail_dropdown.value if sub_detail_dropdown.visible else None
            ),
            custom_reason=note_text if note_text else None,
            counterparty=counterparty_field.value,
            location=location_field.value,
            payment_mode=mode,
            date=current_selected_date,
        )

        db.add_transaction(tx)
        sync_engine.sync()

        amount_field.value = ""
        amount_field.error_text = None
        other_reason_field.value = ""
        other_reason_field.error_text = None
        counterparty_field.value = ""
        location_field.value = ""

        close_tx_dialog()
        refresh_balance()
        load_calendar_records()
        load_monthly_report()

    amount_field.on_submit = save_transaction
    other_reason_field.on_submit = save_transaction
    counterparty_field.on_submit = save_transaction
    location_field.on_submit = save_transaction

    dialog_container = ft.Container(
        width=min((page.width or 420) - 32, 420),
        content=ft.Column(
            tight=True,
            spacing=12,
            scroll=ft.ScrollMode.AUTO,
            controls=[
                type_toggle,
                amount_field,
                main_category_dropdown,
                sub_category_dropdown,
                sub_detail_dropdown,
                other_reason_field,
                counterparty_field,
                location_field,
                payment_mode_dropdown,
            ],
        ),
    )

    tx_dialog = ft.AlertDialog(
        modal=False,
        title=ft.Text("Record Transaction", weight=ft.FontWeight.BOLD),
        content=dialog_container,
        actions=[
            ft.TextButton("Cancel", on_click=close_tx_dialog),
            ft.ElevatedButton("Save to Ledger", on_click=save_transaction),
        ],
    )
    page.overlay.append(tx_dialog)

    def open_tx_modal(e=None):
        dialog_container.width = min((page.width or 420) - 32, 420)
        reload_categories()
        tx_dialog.open = True
        page.update()
        amount_field.focus()

    # ----------------------------------------------------
    # TAB 1: CALENDAR & LIVE SEARCHABLE LEDGER
    # ----------------------------------------------------
    search_field = ft.TextField(
        hint_text="Search note, person, place, category...",
        prefix_icon=getattr(Icons, "SEARCH", "search"),
        dense=True,
        expand=True,
    )

    date_display = ft.Text(
        f"Date: {current_selected_date}", size=14, weight=ft.FontWeight.W_600
    )
    ledger_list = ft.ListView(expand=True, spacing=8)

    def on_search_changed(e):
        load_calendar_records()

    search_field.on_change = on_search_changed

    def on_date_selected(e):
        nonlocal current_selected_date
        if date_picker.value:
            current_selected_date = date_picker.value.strftime("%Y-%m-%d")
            date_display.value = f"Date: {current_selected_date}"
            load_calendar_records()
            page.update()

    date_picker = ft.DatePicker(on_change=on_date_selected)
    page.overlay.append(date_picker)

    def delete_tx_action(tx_id: str):
        db.delete_transaction(tx_id)
        sync_engine.sync()
        refresh_balance()
        load_calendar_records()
        load_monthly_report()
        page.snack_bar = ft.SnackBar(ft.Text("Transaction deleted."))
        page.snack_bar.open = True
        page.update()

    def load_calendar_records():
        ledger_list.controls.clear()
        query_text = search_field.value
        filter_date = (
            None if (query_text and query_text.strip()) else current_selected_date
        )
        records = db.get_ledger_records(
            selected_date=filter_date, search_query=query_text
        )

        if not records:
            ledger_list.controls.append(
                ft.Container(
                    content=ft.Text(
                        "No entries found.",
                        italic=True,
                        color=getattr(Colors, "GREY_600", "grey"),
                    ),
                    alignment=ft.alignment.center,
                    padding=24,
                )
            )
        else:
            for r in records:
                if r.type == TransactionType.INCOME:
                    badge_bg, badge_text_color, prefix = (
                        COLOR_INCOME_BADGE,
                        COLOR_INCOME_TEXT,
                        "+",
                    )
                elif r.type == TransactionType.EXPENSE:
                    badge_bg, badge_text_color, prefix = (
                        COLOR_EXPENSE_BADGE,
                        COLOR_EXPENSE_TEXT,
                        "-",
                    )
                elif r.type == TransactionType.LENT:
                    badge_bg, badge_text_color, prefix = (
                        COLOR_DEBT_BADGE,
                        COLOR_DEBT_TEXT,
                        "LENT -",
                    )
                else:
                    badge_bg, badge_text_color, prefix = (
                        COLOR_DEBT_BADGE,
                        COLOR_DEBT_TEXT,
                        "BORROWED +",
                    )

                title = r.category
                if r.sub_category:
                    title += f" • {r.sub_category}"
                if r.sub_detail:
                    title += f" ({r.sub_detail})"

                sub_parts = [r.payment_mode.value]
                if r.custom_reason:
                    sub_parts.append(f"Note: {r.custom_reason}")
                if r.counterparty:
                    sub_parts.append(f"Entity: {r.counterparty}")
                if r.location:
                    sub_parts.append(f"At: {r.location}")

                card = ft.Card(
                    content=ft.Container(
                        padding=12,
                        content=ft.Column(
                            controls=[
                                ft.Row(
                                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                    controls=[
                                        ft.Row(
                                            expand=True,
                                            controls=[
                                                ft.Icon(
                                                    get_cat_icon(r.category),
                                                    size=20,
                                                    color=getattr(
                                                        Colors,
                                                        "BLUE_GREY_700",
                                                        "blueGrey",
                                                    ),
                                                ),
                                                ft.Text(
                                                    title,
                                                    weight=ft.FontWeight.BOLD,
                                                    size=13,
                                                ),
                                            ],
                                        ),
                                        ft.Row(
                                            controls=[
                                                ft.Container(
                                                    content=ft.Text(
                                                        f"{prefix}₹{r.amount:,.2f}",
                                                        color=badge_text_color,
                                                        weight=ft.FontWeight.BOLD,
                                                    ),
                                                    bgcolor=badge_bg,
                                                    border_radius=6,
                                                    padding=ft.padding.symmetric(
                                                        horizontal=8, vertical=4
                                                    ),
                                                ),
                                                ft.IconButton(
                                                    icon=getattr(
                                                        Icons,
                                                        "DELETE_OUTLINE",
                                                        "delete_outline",
                                                    ),
                                                    icon_size=18,
                                                    tooltip="Delete Entry",
                                                    on_click=lambda _, tid=r.id: (
                                                        delete_tx_action(tid)
                                                    ),
                                                ),
                                            ]
                                        ),
                                    ],
                                ),
                                ft.Text(
                                    " | ".join(sub_parts),
                                    size=12,
                                    color=getattr(Colors, "GREY_700", "grey"),
                                ),
                                ft.Divider(height=1),
                                ft.Row(
                                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                    controls=[
                                        ft.Text(
                                            f"Recorded on: {r.date}",
                                            size=11,
                                            color=getattr(Colors, "GREY_600", "grey"),
                                        ),
                                        ft.Text(
                                            f"Balance Left: ₹{r.running_balance:,.2f}",
                                            size=11,
                                            weight=ft.FontWeight.W_500,
                                            color=getattr(
                                                Colors, "BLUE_GREY_800", "blueGrey"
                                            ),
                                        ),
                                    ],
                                ),
                            ],
                        ),
                    )
                )
                ledger_list.controls.append(card)
        page.update()

    calendar_tab_view = ft.Column(
        expand=True,
        controls=[
            ft.Card(
                content=ft.Container(
                    padding=14,
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Column(
                                [
                                    ft.Text(
                                        "Net Available Balance",
                                        size=12,
                                        color=getattr(Colors, "GREY_600", "grey"),
                                    ),
                                    balance_text,
                                ]
                            ),
                            balance_mask_icon,
                        ],
                    ),
                )
            ),
            ft.Row(
                controls=[
                    search_field,
                    ft.IconButton(
                        icon=getattr(Icons, "CALENDAR_MONTH", "calendar_month"),
                        tooltip="Pick Date",
                        on_click=lambda _: date_picker.pick_date(),
                    ),
                ]
            ),
            date_display,
            ft.Divider(),
            ledger_list,
        ],
    )

    # ----------------------------------------------------
    # TAB 2: MULTI-TIER SAVINGS & REPORT
    # ----------------------------------------------------
    report_title = ft.Text(
        f"Health Summary: {current_month}", size=17, weight=ft.FontWeight.BOLD
    )
    income_metric = ft.Text(
        "₹0.00", size=14, weight=ft.FontWeight.BOLD, color=COLOR_INCOME_TEXT
    )
    expense_metric = ft.Text(
        "₹0.00", size=14, weight=ft.FontWeight.BOLD, color=COLOR_EXPENSE_TEXT
    )
    monthly_savings_metric = ft.Text(
        "₹0.00",
        size=14,
        weight=ft.FontWeight.BOLD,
        color=getattr(Colors, "BLUE_700", "blue"),
    )
    quarterly_savings_metric = ft.Text(
        "₹0.00",
        size=14,
        weight=ft.FontWeight.BOLD,
        color=getattr(Colors, "INDIGO_700", "indigo"),
    )
    overall_savings_metric = ft.Text(
        "₹0.00",
        size=14,
        weight=ft.FontWeight.BOLD,
        color=getattr(Colors, "PURPLE_800", "purple"),
    )

    budget_progress = ft.ProgressBar(
        value=0.0,
        color=getattr(Colors, "BLUE_600", "blue"),
        bgcolor=getattr(Colors, "GREY_200", "grey"),
    )
    budget_label = ft.Text("Initializing...", size=12)
    safe_spend_badge = ft.Text(
        "Safe daily spend: ₹0.00", size=13, weight=ft.FontWeight.W_600
    )

    budget_input = ft.TextField(
        label="Base Cap (₹)", value="10000", width=140, dense=True
    )
    category_metrics_col = ft.Column(spacing=4)
    payment_metrics_col = ft.Column(spacing=4)

    def on_budget_save(e=None):
        try:
            val = float(budget_input.value or "0")
            db.set_budget_cap(current_month, val)
            load_monthly_report()
        except ValueError:
            pass

    budget_input.on_submit = on_budget_save

    # Export Dialog
    def on_save_export_result(e: ft.FilePickerResultEvent):
        if e.path:
            csv_data = analytics.export_csv(
                start_date=export_start_field.value, end_date=export_end_field.value
            )
            with open(e.path, "w", encoding="utf-8") as f:
                f.write(csv_data)
            page.snack_bar = ft.SnackBar(
                ft.Text(f"Export saved successfully to {e.path}")
            )
            page.snack_bar.open = True
            page.update()

    export_file_picker = ft.FilePicker(on_result=on_save_export_result)
    page.overlay.append(export_file_picker)

    export_preset_dropdown = ft.Dropdown(
        label="Export Time Horizon",
        options=[
            ft.dropdown.Option("Current Month"),
            ft.dropdown.Option("Last Month"),
            ft.dropdown.Option("Current Quarter"),
            ft.dropdown.Option("Current Financial Year (FY Apr-Mar)"),
            ft.dropdown.Option("Full Year / All Time"),
            ft.dropdown.Option("Custom Date Range"),
        ],
        value="Current Month",
    )

    today_iso = date.today().isoformat()
    export_start_field = ft.TextField(
        label="From Date (YYYY-MM-DD)",
        value=f"{current_month}-01",
        dense=True,
        visible=False,
    )
    export_end_field = ft.TextField(
        label="To Date (YYYY-MM-DD)", value=today_iso, dense=True, visible=False
    )

    def on_export_preset_changed(e):
        val = export_preset_dropdown.value
        now = date.today()
        if val == "Current Month":
            export_start_field.value = f"{now.strftime('%Y-%m')}-01"
            export_end_field.value = now.isoformat()
            export_start_field.visible = False
            export_end_field.visible = False
        elif val == "Last Month":
            lm = now.month - 1 if now.month > 1 else 12
            ly = now.year if now.month > 1 else now.year - 1
            export_start_field.value = f"{ly}-{lm:02d}-01"
            export_end_field.value = f"{ly}-{lm:02d}-28"
            export_start_field.visible = False
            export_end_field.visible = False
        elif val == "Current Quarter":
            q_start_m = 1 + 3 * ((now.month - 1) // 3)
            export_start_field.value = f"{now.year}-{q_start_m:02d}-01"
            export_end_field.value = now.isoformat()
            export_start_field.visible = False
            export_end_field.visible = False
        elif val == "Current Financial Year (FY Apr-Mar)":
            fy_start_y = now.year if now.month >= 4 else now.year - 1
            export_start_field.value = f"{fy_start_y}-04-01"
            export_end_field.value = f"{fy_start_y + 1}-03-31"
            export_start_field.visible = False
            export_end_field.visible = False
        elif val == "Full Year / All Time":
            export_start_field.value = "2020-01-01"
            export_end_field.value = "2030-12-31"
            export_start_field.visible = False
            export_end_field.visible = False
        else:
            export_start_field.visible = True
            export_end_field.visible = True
        page.update()

    export_preset_dropdown.on_change = on_export_preset_changed

    def close_export_dialog(e=None):
        export_modal.open = False
        page.update()

    def trigger_export_save(e=None):
        close_export_dialog()
        preset_val = (export_preset_dropdown.value or "Statement").replace(" ", "_")
        export_file_picker.save_file(
            dialog_title="Save Budget Statement",
            file_name=f"Budget_Statement_{preset_val}.csv",
            file_type=ft.FilePickerFileType.CUSTOM,
            allowed_extensions=["csv"],
        )

    export_modal = ft.AlertDialog(
        title=ft.Text("Select Export Interval", weight=ft.FontWeight.BOLD),
        content=ft.Container(
            width=min((page.width or 380) - 32, 380),
            content=ft.Column(
                tight=True,
                spacing=10,
                controls=[
                    export_preset_dropdown,
                    export_start_field,
                    export_end_field,
                ],
            ),
        ),
        actions=[
            ft.TextButton("Cancel", on_click=close_export_dialog),
            ft.ElevatedButton("Download CSV", on_click=trigger_export_save),
        ],
    )
    page.overlay.append(export_modal)

    def open_export_modal(e):
        export_modal.open = True
        page.update()

    def load_monthly_report():
        rep = analytics.generate_health_report(current_month)
        report_title.value = f"Health Summary: {current_month}"
        income_metric.value = f"₹{rep.total_income:,.2f}"
        expense_metric.value = f"₹{rep.total_expense:,.2f}"
        monthly_savings_metric.value = f"₹{rep.monthly_net_savings:,.2f}"
        quarterly_savings_metric.value = f"₹{rep.quarterly_net_savings:,.2f}"
        overall_savings_metric.value = f"₹{rep.overall_cumulative_savings:,.2f}"

        budget_input.value = str(int(rep.budget_cap))
        pct = rep.budget_used_percentage
        budget_progress.value = min(pct / 100.0, 1.0)

        if pct >= 100.0:
            budget_progress.color = getattr(Colors, "RED_600", "red")
            budget_label.value = (
                f"Overbudget! Used {pct}% of ₹{rep.effective_budget_cap:,.0f}"
            )
            budget_label.color = getattr(Colors, "RED_700", "red")
        elif pct >= 80.0:
            budget_progress.color = getattr(Colors, "ORANGE_600", "orange")
            budget_label.value = (
                f"Warning! Used {pct}% of ₹{rep.effective_budget_cap:,.0f}"
            )
            budget_label.color = getattr(Colors, "ORANGE_800", "orange")
        else:
            budget_progress.color = getattr(Colors, "BLUE_600", "blue")
            budget_label.value = f"Healthy: Used {pct}% of ₹{rep.effective_budget_cap:,.0f} (includes ₹{rep.rollover_buffer:,.0f} rollover)"
            budget_label.color = getattr(Colors, "GREEN_800", "green")

        safe_spend_badge.value = (
            f"Safe daily spend: ₹{rep.safe_daily_spend:,.2f} ({rep.days_remaining}"
            " days remaining)"
        )

        category_metrics_col.controls.clear()
        if not rep.category_breakdown:
            category_metrics_col.controls.append(
                ft.Text("No spending registered this month.", italic=True)
            )
        else:
            for cat, amount in rep.category_breakdown.items():
                cat_pct = (
                    (amount / rep.total_expense * 100.0)
                    if rep.total_expense > 0
                    else 0.0
                )
                category_metrics_col.controls.append(
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text(f"{cat} ({cat_pct:.1f}%)", size=12),
                            ft.Text(
                                f"₹{amount:,.2f}", weight=ft.FontWeight.W_600, size=12
                            ),
                        ],
                    )
                )

        payment_metrics_col.controls.clear()
        if not rep.payment_mode_distribution:
            payment_metrics_col.controls.append(
                ft.Text("No payment metrics registered.", italic=True)
            )
        else:
            for mode, amount in rep.payment_mode_distribution.items():
                m_pct = (
                    (amount / rep.total_expense * 100.0)
                    if rep.total_expense > 0
                    else 0.0
                )
                payment_metrics_col.controls.append(
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text(f"{mode} Channel ({m_pct:.1f}%)", size=12),
                            ft.Text(
                                f"₹{amount:,.2f}", weight=ft.FontWeight.W_600, size=12
                            ),
                        ],
                    )
                )

        page.update()

    report_tab_view = ft.Column(
        expand=True,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            report_title,
            ft.Card(
                content=ft.Container(
                    padding=12,
                    content=ft.Column(
                        [
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_AROUND,
                                controls=[
                                    ft.Column(
                                        [
                                            ft.Text("Monthly Net", size=11),
                                            monthly_savings_metric,
                                        ]
                                    ),
                                    ft.Column(
                                        [
                                            ft.Text("Quarterly Net", size=11),
                                            quarterly_savings_metric,
                                        ]
                                    ),
                                    ft.Column(
                                        [
                                            ft.Text("All-Time Net", size=11),
                                            overall_savings_metric,
                                        ]
                                    ),
                                ],
                            ),
                            ft.Divider(),
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_AROUND,
                                controls=[
                                    ft.Column(
                                        [ft.Text("Income", size=11), income_metric]
                                    ),
                                    ft.Column(
                                        [ft.Text("Expense", size=11), expense_metric]
                                    ),
                                ],
                            ),
                        ]
                    ),
                )
            ),
            ft.Divider(),
            ft.Text("Financial Meter & Budget Rollover", weight=ft.FontWeight.BOLD),
            budget_progress,
            budget_label,
            safe_spend_badge,
            ft.Row(
                [
                    budget_input,
                    ft.ElevatedButton("Update Cap", on_click=on_budget_save),
                ]
            ),
            ft.Divider(),
            ft.Text("Category Breakdown", weight=ft.FontWeight.BOLD),
            category_metrics_col,
            ft.Divider(),
            ft.Text("Payment Channel Breakdown", weight=ft.FontWeight.BOLD),
            payment_metrics_col,
            ft.Divider(),
            ft.ElevatedButton(
                "Export Statement to CSV",
                icon=getattr(Icons, "FILE_DOWNLOAD_OUTLINED", "file_download"),
                on_click=open_export_modal,
            ),
        ],
    )

    # ----------------------------------------------------
    # TAB 3: SETTINGS, BACKUP/RESTORE & CONFIRMATIONS
    # ----------------------------------------------------
    def toggle_theme(e):
        is_dark = e.control.value
        page.theme_mode = ft.ThemeMode.DARK if is_dark else ft.ThemeMode.LIGHT

        new_mode = "DARK" if is_dark else "LIGHT"

        db.set_preference("theme_mode", new_mode)

        sync_engine.push_preference("theme_mode", new_mode)

        page.update()

    dark_mode_switch = ft.Switch(
        value=(page.theme_mode == ft.ThemeMode.DARK), on_change=toggle_theme
    )

    def on_backup_save_result(e: ft.FilePickerResultEvent):
        if e.path:
            payload = db.export_backup_json()
            with open(e.path, "w", encoding="utf-8") as f:
                f.write(payload)
            page.snack_bar = ft.SnackBar(ft.Text(f"Backup saved to {e.path}"))
            page.snack_bar.open = True
            page.update()

    backup_file_picker = ft.FilePicker(on_result=on_backup_save_result)
    page.overlay.append(backup_file_picker)

    def on_backup_pick_result(e: ft.FilePickerResultEvent):
        if e.files and len(e.files) > 0:
            file_path = e.files[0].path
            if file_path:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                success = db.restore_backup_json(content)
                msg = (
                    "Backup restored successfully."
                    if success
                    else "Restore failed: Invalid format."
                )
                refresh_balance()
                load_calendar_records()
                load_monthly_report()
                page.snack_bar = ft.SnackBar(ft.Text(msg))
                page.snack_bar.open = True
                page.update()

    restore_file_picker = ft.FilePicker(on_result=on_backup_pick_result)
    page.overlay.append(restore_file_picker)

    def trigger_backup_export(e):
        backup_file_picker.save_file(
            dialog_title="Save Ledger Backup",
            file_name=f"Budget_Manager_Backup_{date.today().isoformat()}.json",
            file_type=ft.FilePickerFileType.CUSTOM,
            allowed_extensions=["json"],
        )

    def trigger_backup_restore(e):
        restore_file_picker.pick_files(
            dialog_title="Select Backup File",
            file_type=ft.FilePickerFileType.CUSTOM,
            allowed_extensions=["json"],
        )

    def confirm_wipe_action(e):
        db.clear_all_transactions()
        confirm_wipe_modal.open = False
        refresh_balance()
        load_calendar_records()
        load_monthly_report()
        page.snack_bar = ft.SnackBar(ft.Text("Ledger completely wiped."))
        page.snack_bar.open = True
        page.update()

    def close_confirm_wipe_modal(e):
        confirm_wipe_modal.open = False
        page.update()

    confirm_wipe_modal = ft.AlertDialog(
        title=ft.Text(
            "Confirm Permanent Data Wipe", color=getattr(Colors, "RED_700", "red")
        ),
        content=ft.Text(
            "Are you sure you want to wipe all local records? This action cannot"
            " be undone unless you have created a backup."
        ),
        actions=[
            ft.TextButton("Cancel", on_click=close_confirm_wipe_modal),
            ft.ElevatedButton(
                "Yes, Wipe Everything",
                bgcolor=getattr(Colors, "RED_700", "red"),
                color=getattr(Colors, "WHITE", "white"),
                on_click=confirm_wipe_action,
            ),
        ],
    )
    page.overlay.append(confirm_wipe_modal)

    def open_confirm_wipe_modal(e):
        confirm_wipe_modal.open = True
        page.update()

    def manual_sync_action(e):
        success = sync_engine.sync()
        status_msg = (
            "Cloud sync successful."
            if success
            else "Sync skipped (offline or invalid key)."
        )
        refresh_balance()
        load_calendar_records()
        load_monthly_report()
        page.snack_bar = ft.SnackBar(ft.Text(status_msg))
        page.snack_bar.open = True
        page.update()

    settings_tab_view = ft.Column(
        expand=True,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            ft.Text("Settings & System Hub", size=17, weight=ft.FontWeight.BOLD),
            ft.Text(
                "Preferences, cryptographic backup and database tools",
                size=12,
                color=getattr(Colors, "GREY_600", "grey"),
            ),
            ft.Divider(),
            ft.ListTile(
                leading=ft.Icon(getattr(Icons, "DARK_MODE_OUTLINED", "dark_mode")),
                title=ft.Text("Dark Theme"),
                subtitle=ft.Text(
                    "Persists across app restarts",
                    size=11,
                    color=getattr(Colors, "GREY_600", "grey"),
                ),
                trailing=dark_mode_switch,
            ),
            ft.Divider(),
            ft.Text("Backup & Recovery", weight=ft.FontWeight.BOLD, size=14),
            ft.Row(
                [
                    ft.ElevatedButton(
                        "Create Backup (JSON)",
                        icon=getattr(Icons, "BACKUP", "backup"),
                        on_click=trigger_backup_export,
                    ),
                    ft.ElevatedButton(
                        "Restore Backup",
                        icon=getattr(Icons, "RESTORE", "restore"),
                        on_click=trigger_backup_restore,
                    ),
                ]
            ),
            ft.Divider(),
            ft.Text("Cloud Synchronization", weight=ft.FontWeight.BOLD, size=14),
            ft.Text(
                f"Endpoint: {config.SUPABASE_URL[:32]}...",
                size=12,
                color=getattr(Colors, "GREY_700", "grey"),
            ),
            ft.ElevatedButton(
                "Force Cloud Sync",
                icon=getattr(Icons, "SYNC", "sync"),
                on_click=manual_sync_action,
            ),
            ft.Divider(),
            ft.Text(
                "Danger Zone",
                weight=ft.FontWeight.BOLD,
                size=14,
                color=getattr(Colors, "RED_700", "red"),
            ),
            ft.Text(
                "Clear all transactions stored in your local SQLite ledger.",
                size=12,
                color=getattr(Colors, "GREY_600", "grey"),
            ),
            ft.ElevatedButton(
                "Wipe Local Ledger",
                icon=getattr(Icons, "DELETE_FOREVER", "delete_forever"),
                bgcolor=getattr(Colors, "RED_50", "#ffebee"),
                color=getattr(Colors, "RED_800", "red"),
                on_click=open_confirm_wipe_modal,
            ),
        ],
    )

    # ----------------------------------------------------
    # ADAPTIVE RESPONSIVE CONTAINER WRAPPER
    # ----------------------------------------------------
    content_area = ft.Container(content=calendar_tab_view, expand=True)

    inner_content_container = ft.Container(
        content=content_area,
        width=860,
        padding=ft.padding.symmetric(horizontal=16, vertical=12),
        expand=True,
    )

    responsive_root_container = ft.Container(
        expand=True,
        alignment=ft.alignment.top_center,
        content=inner_content_container,
    )

    add_tx_fab = ft.FloatingActionButton(
        icon=getattr(Icons, "ADD", "add"),
        text="New Transaction",
        on_click=open_tx_modal,
    )
    page.floating_action_button = add_tx_fab

    def on_nav_change(e):
        idx = e.control.selected_index
        if idx == 0:
            content_area.content = calendar_tab_view
            page.floating_action_button = add_tx_fab
            load_calendar_records()
            refresh_balance()
        elif idx == 1:
            content_area.content = report_tab_view
            page.floating_action_button = None
            load_monthly_report()
        elif idx == 2:
            content_area.content = settings_tab_view
            page.floating_action_button = None
        page.update()

    page.navigation_bar = ft.NavigationBar(
        selected_index=0,
        on_change=on_nav_change,
        destinations=[
            getattr(ft, 'NavigationBarDestination', getattr(ft, 'NavigationDestination', None))(
                icon=getattr(Icons, "CALENDAR_MONTH", "calendar_month"),
                label="Ledger",
            ),
            getattr(ft, 'NavigationBarDestination', getattr(ft, 'NavigationDestination', None))(
                icon=getattr(Icons, "PIE_CHART_OUTLINE", "pie_chart"),
                label="Report",
            ),
            getattr(ft, 'NavigationBarDestination', getattr(ft, 'NavigationDestination', None))(
                icon=getattr(Icons, "SETTINGS", "settings"), label="Settings"
            ),
        ],
    )

    def on_page_resize(e):
        dialog_container.width = min((page.width or 420) - 32, 420)
        page.update()

    page.on_resize = on_page_resize
    page.add(responsive_root_container)

    reload_categories()
    refresh_balance()
    load_calendar_records()


if __name__ == "__main__":
    if hasattr(ft, "run"):
        ft.run(main)
    else:
        ft.app(target=main)
