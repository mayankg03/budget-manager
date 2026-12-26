import calendar
from collections import defaultdict
import csv
from datetime import date
import io
from typing import Optional

try:
    from app.database import DatabaseManager
    from app.models import MonthlyHealthReport, TransactionType
except ModuleNotFoundError:
    from database import DatabaseManager
    from models import MonthlyHealthReport, TransactionType


class AnalyticsEngine:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def generate_health_report(self, target_month: str) -> MonthlyHealthReport:
        all_records = self.db.get_ledger_records(selected_date=None, search_query=None)

        tot_income = 0.0
        tot_expense = 0.0
        tot_lent = 0.0
        tot_borrowed = 0.0
        category_breakdown = defaultdict(float)
        payment_dist = defaultdict(float)

        overall_savings = 0.0
        for r in all_records:
            if r.type == TransactionType.INCOME:
                overall_savings += r.amount
            elif r.type == TransactionType.EXPENSE:
                overall_savings -= r.amount

        # Financial Year Quarter Calculations
        y, m = map(int, target_month.split("-"))
        if m in [4, 5, 6]:
            quarter_months = [f"{y}-04", f"{y}-05", f"{y}-06"]
        elif m in [7, 8, 9]:
            quarter_months = [f"{y}-07", f"{y}-08", f"{y}-09"]
        elif m in [10, 11, 12]:
            quarter_months = [f"{y}-10", f"{y}-11", f"{y}-12"]
        else:
            quarter_months = [f"{y}-01", f"{y}-02", f"{y}-03"]

        quarterly_savings = 0.0
        for r in all_records:
            rec_month = r.date[:7]
            if rec_month in quarter_months:
                if r.type == TransactionType.INCOME:
                    quarterly_savings += r.amount
                elif r.type == TransactionType.EXPENSE:
                    quarterly_savings -= r.amount

        for r in all_records:
            if r.date.startswith(target_month):
                if r.type == TransactionType.INCOME:
                    tot_income += r.amount
                elif r.type == TransactionType.EXPENSE:
                    tot_expense += r.amount
                    category_breakdown[r.category] += r.amount
                    payment_dist[r.payment_mode.value] += r.amount
                elif r.type == TransactionType.LENT:
                    tot_lent += r.amount
                elif r.type == TransactionType.BORROWED:
                    tot_borrowed += r.amount

        monthly_net_savings = tot_income - tot_expense
        base_cap = self.db.get_budget_cap(target_month)

        if m == 1:
            prev_month_str = f"{y-1}-12"
        else:
            prev_month_str = f"{y}-{m-1:02d}"

        prev_cap = self.db.get_budget_cap(prev_month_str)
        prev_expense = sum(
            r.amount
            for r in all_records
            if r.date.startswith(prev_month_str) and r.type == TransactionType.EXPENSE
        )
        rollover_buffer = max(0.0, prev_cap - prev_expense)
        effective_cap = base_cap + rollover_buffer

        pct_used = (tot_expense / effective_cap * 100.0) if effective_cap > 0 else 0.0

        now = date.today()
        days_in_month = calendar.monthrange(y, m)[1]
        if y == now.year and m == now.month:
            days_rem = max(1, days_in_month - now.day + 1)
        else:
            days_rem = days_in_month

        rem_budget = max(0.0, effective_cap - tot_expense)
        safe_daily = rem_budget / days_rem if days_rem > 0 else 0.0

        return MonthlyHealthReport(
            month=target_month,
            total_income=tot_income,
            total_expense=tot_expense,
            total_lent=tot_lent,
            total_borrowed=tot_borrowed,
            monthly_net_savings=monthly_net_savings,
            quarterly_net_savings=quarterly_savings,
            overall_cumulative_savings=overall_savings,
            budget_cap=base_cap,
            effective_budget_cap=effective_cap,
            rollover_buffer=rollover_buffer,
            budget_used_percentage=round(pct_used, 1),
            safe_daily_spend=safe_daily,
            days_remaining=days_rem,
            category_breakdown=dict(category_breakdown),
            payment_mode_distribution=dict(payment_dist),
        )

    def export_csv(
        self, start_date: Optional[str] = None, end_date: Optional[str] = None
    ) -> str:
        records = self.db.get_ledger_records(selected_date=None, search_query=None)
        filtered = records
        if start_date:
            filtered = [r for r in filtered if r.date >= start_date]
        if end_date:
            filtered = [r for r in filtered if r.date <= end_date]

        filtered = sorted(filtered, key=lambda x: (x.date, x.created_at))

        output = io.StringIO()
        writer = csv.writer(output, quoting=csv.QUOTE_MINIMAL)
        writer.writerow(
            [
                "Transaction ID",
                "Date",
                "Type",
                "Category",
                "Sub Category",
                "Sub Detail",
                "Note / Reason",
                "Counterparty / Person",
                "Location / Channel",
                "Payment Mode",
                "Amount (INR)",
                "Settled",
                "Wallet Balance Left",
            ]
        )

        for r in filtered:
            writer.writerow(
                [
                    r.id,
                    r.date,
                    r.type.value,
                    r.category,
                    r.sub_category or "",
                    r.sub_detail or "",
                    r.custom_reason or "",
                    r.counterparty or "",
                    r.location or "",
                    r.payment_mode.value,
                    f"{r.amount:.2f}",
                    "YES" if r.is_settled else "NO",
                    f"{r.running_balance:.2f}",
                ]
            )

        return output.getvalue()
