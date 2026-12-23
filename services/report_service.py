import os
from datetime import datetime
from flask import current_app
from sqlalchemy import extract, func
from extensions import db
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, KeepTogether
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

from models.user import User
from models.transaction import Transaction
from models.category import Category
from models.budget import Budget
from models.prediction import Prediction
from services.dashboard_service import DashboardService
from services.analytics_service import AnalyticsService
from services.budget_service import BudgetService
from services.prediction_service import PredictionService
from utils.currency_utils import format_currency_inr
from utils.date_utils import parse_date, get_current_time

class NumberedCanvas(canvas.Canvas):
    """Two-pass canvas to dynamically compute and render total page numbers."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_number(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 9)
        self.setFillColor(colors.HexColor('#64748B'))

        # Footer text
        footer_text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(595.27 - 36, 20, footer_text)
        self.drawString(36, 20, "Personal Finance System - Confidential Financial Report")
        self.setStrokeColor(colors.HexColor('#E2E8F0'))
        self.setLineWidth(0.5)
        self.line(36, 32, 595.27 - 36, 32)
        self.restoreState()

class ReportService:
    @staticmethod
    def get_report_data(user_id: int, report_type: str = 'monthly_summary', month: int = None, year: int = None, start_date_str: str = None, end_date_str: str = None):
        user = User.query.get(user_id)
        if not user:
            return None, "User not found."

        start_dt = parse_date(start_date_str) if start_date_str else None
        end_dt = parse_date(end_date_str) if end_date_str else None

        summary = DashboardService.get_dashboard_summary(user_id, month, year)
        m = summary['month']
        y = summary['year']

        date_label = f"{datetime(y, m, 1).strftime('%B %Y')}"
        if start_dt and end_dt:
            date_label = f"{start_dt.strftime('%d %b %Y')} to {end_dt.strftime('%d %b %Y')}"

        # Fetch Transactions
        tx_query = Transaction.query.filter_by(user_id=user_id)
        if start_dt:
            tx_query = tx_query.filter(Transaction.transaction_date >= start_dt)
        if end_dt:
            tx_query = tx_query.filter(Transaction.transaction_date <= end_dt)
        if not start_dt and not end_dt:
            tx_query = tx_query.filter(
                extract('month', Transaction.transaction_date) == m,
                extract('year', Transaction.transaction_date) == y
            )

        txns = tx_query.order_by(Transaction.transaction_date.desc()).all()

        # Category wise breakdown
        category_breakdown = AnalyticsService.get_category_wise_expense(user_id, month=m, year=y)

        # Budget utilization
        budgets = BudgetService.get_budget_utilization(user_id, month=m, year=y)

        # Prediction
        pred_data, _ = PredictionService.generate_expense_forecast(user_id)

        return {
            "user": user.to_dict(),
            "report_type": report_type,
            "period": date_label,
            "month": m,
            "year": y,
            "summary": summary,
            "category_breakdown": category_breakdown,
            "transactions": [t.to_dict() for t in txns],
            "budgets": budgets,
            "prediction": pred_data
        }, None

    @staticmethod
    def generate_pdf_report(user_id: int, report_type: str = 'monthly_summary', month: int = None, year: int = None, start_date_str: str = None, end_date_str: str = None):
        data, err = ReportService.get_report_data(
            user_id=user_id,
            report_type=report_type,
            month=month,
            year=year,
            start_date_str=start_date_str,
            end_date_str=end_date_str
        )
        if err:
            return None, err

        user = data['user']
        summary = data['summary']
        period = data['period']
        txns = data['transactions']
        cat_breakdown = data['category_breakdown']
        budgets = data['budgets']
        pred_data = data['prediction']

        report_titles = {
            'monthly_summary': 'Monthly Financial Summary Report',
            'income_expense': 'Income and Expense Detailed Report',
            'category_wise': 'Category-Wise Expense Breakdown Report',
            'budget_utilization': 'Budget Utilization Performance Report',
            'transaction_history': 'Transaction History Detailed Report',
            'expense_prediction': 'AI Expense Forecast & Trend Report'
        }

        report_title = report_titles.get(report_type, 'Personal Financial Report')
        filename = f"{report_type}_user_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        filepath = os.path.join(current_app.config['REPORTS_FOLDER'], filename)

        doc = SimpleDocTemplate(
            filepath,
            pagesize=A4,
            leftMargin=36,
            rightMargin=36,
            topMargin=36,
            bottomMargin=48
        )

        story = []
        styles = getSampleStyleSheet()

        # Styles
        brand_purple = colors.HexColor('#171B49')
        accent_purple = colors.HexColor('#7C3AED')
        light_bg = colors.HexColor('#F8FAFC')
        border_color = colors.HexColor('#E2E8F0')

        title_style = ParagraphStyle(
            'DocTitle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=brand_purple,
            fontName='Helvetica-Bold',
            spaceAfter=4
        )

        header_label_style = ParagraphStyle(
            'HeaderLabel',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#475569')
        )

        section_heading = ParagraphStyle(
            'SectionHead',
            parent=styles['Heading2'],
            fontSize=13,
            textColor=accent_purple,
            fontName='Helvetica-Bold',
            spaceBefore=14,
            spaceAfter=6
        )

        cell_bold = ParagraphStyle('CellBold', parent=styles['Normal'], fontSize=9, fontName='Helvetica-Bold')
        cell_normal = ParagraphStyle('CellNormal', parent=styles['Normal'], fontSize=9, fontName='Helvetica')

        # Header Block
        header_data = [
            [
                Paragraph(f"<b>Personal Finance System</b><br/><font size=9 color='#64748B'>AI-Powered Analytics</font>", title_style),
                Paragraph(f"<b>{report_title}</b><br/>Period: {period}<br/>Generated: {datetime.now().strftime('%d %b %Y, %I:%M %p')}", header_label_style)
            ]
        ]
        header_table = Table(header_data, colWidths=[260, 260])
        header_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
        ]))
        story.append(header_table)
        story.append(Spacer(1, 8))
        story.append(HRFlowable(width="100%", thickness=1.5, color=accent_purple, spaceAfter=12))

        # User Info Bar
        user_info_text = f"<b>Account Holder:</b> {user['full_name']} | <b>Email:</b> {user['email']} | <b>Currency:</b> {user['currency']}"
        story.append(Paragraph(user_info_text, header_label_style))
        story.append(Spacer(1, 12))

        # 1. Summary Metrics Card Table
        story.append(Paragraph("<b>Financial Overview</b>", section_heading))
        summary_table_data = [
            ["Metric", "Amount", "Metric", "Amount"],
            ["Total Income", format_currency_inr(summary['total_income']), "Total Expenses", format_currency_inr(summary['total_expenses'])],
            ["Net Savings", format_currency_inr(summary['net_savings']), "Savings Rate", f"{summary['savings_percentage']}%"],
            ["Monthly Budget", format_currency_inr(summary['monthly_budget']), "Remaining Budget", format_currency_inr(summary['remaining_budget'])],
        ]
        sum_table = Table(summary_table_data, colWidths=[130, 130, 130, 130])
        sum_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), brand_purple),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BACKGROUND', (0, 1), (-1, -1), light_bg),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, border_color),
            ('BOX', (0, 0), (-1, -1), 1, brand_purple),
            ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
            ('ALIGN', (3, 1), (3, -1), 'RIGHT'),
        ]))
        story.append(sum_table)
        story.append(Spacer(1, 12))

        # 2. Category-Wise Breakdown Table
        if report_type in ['monthly_summary', 'category_wise', 'income_expense']:
            story.append(Paragraph("<b>Category-Wise Expense Breakdown</b>", section_heading))
            cat_table_data = [["Category Name", "Total Spent", "Distribution Percentage"]]
            if cat_breakdown:
                for c in cat_breakdown:
                    cat_table_data.append([
                        c['category_name'],
                        format_currency_inr(c['amount'] if 'amount' in c else c.get('total_amount', 0)),
                        f"{c['percentage']}%"
                    ])
            else:
                cat_table_data.append(["No expenses recorded in this period.", "₹0.00", "0%"])

            cat_table = Table(cat_table_data, colWidths=[220, 150, 150])
            cat_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), accent_purple),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BACKGROUND', (0, 1), (-1, -1), light_bg),
                ('INNERGRID', (0, 0), (-1, -1), 0.5, border_color),
                ('BOX', (0, 0), (-1, -1), 1, accent_purple),
                ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
            ]))
            story.append(cat_table)
            story.append(Spacer(1, 12))

        # 3. Budget Utilization Table
        if report_type in ['monthly_summary', 'budget_utilization']:
            story.append(Paragraph("<b>Budget Utilization Performance</b>", section_heading))
            b_data = [["Category", "Budget Target", "Spent Amount", "Remaining", "Status"]]
            if budgets:
                for b in budgets:
                    b_data.append([
                        b.get('category_name', 'General'),
                        format_currency_inr(b.get('budget_amount', 0)),
                        format_currency_inr(b.get('spent_amount', 0)),
                        format_currency_inr(b.get('remaining_amount', 0)),
                        b.get('status', 'NORMAL')
                    ])
            else:
                b_data.append(["Overall Monthly Budget", format_currency_inr(summary['monthly_budget']), format_currency_inr(summary['total_expenses']), format_currency_inr(summary['remaining_budget']), "NORMAL" if summary['remaining_budget'] > 0 else "EXCEEDED"])

            b_table = Table(b_data, colWidths=[120, 100, 100, 100, 100])
            b_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), brand_purple),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BACKGROUND', (0, 1), (-1, -1), light_bg),
                ('INNERGRID', (0, 0), (-1, -1), 0.5, border_color),
                ('BOX', (0, 0), (-1, -1), 1, brand_purple),
                ('ALIGN', (1, 1), (-2, -1), 'RIGHT'),
                ('ALIGN', (-1, 1), (-1, -1), 'CENTER'),
            ]))
            story.append(b_table)
            story.append(Spacer(1, 12))

        # 4. Expense Prediction Forecast Table
        if report_type in ['monthly_summary', 'expense_prediction']:
            story.append(Paragraph("<b>Expense Forecast & Trend Prediction</b>", section_heading))
            if pred_data and pred_data.get('data_sufficiency'):
                p_text = f"Predicted Next Month Expense ({pred_data.get('prediction_month')}/{pred_data.get('prediction_year')}): <b>{format_currency_inr(pred_data.get('predicted_amount', 0))}</b> (Model: {pred_data.get('model_name')})"
                story.append(Paragraph(p_text, cell_normal))
                story.append(Spacer(1, 6))
            else:
                story.append(Paragraph("Forecast notice: At least 2 months of historical transaction records are required to generate predictions.", ParagraphStyle('Notice', parent=cell_normal, textColor=colors.HexColor('#64748B'))))
                story.append(Spacer(1, 6))

        # 5. Transaction Details Table
        if report_type in ['monthly_summary', 'transaction_history', 'income_expense']:
            story.append(Paragraph("<b>Transaction Details History</b>", section_heading))
            txn_table_data = [["Date", "Type", "Category", "Merchant / Description", "Mode", "Amount"]]

            if txns:
                for t in txns:
                    txn_table_data.append([
                        t['transaction_date'][:10] if t.get('transaction_date') else '',
                        t.get('transaction_type', 'EXPENSE'),
                        t.get('category_name', 'Uncategorized'),
                        (t.get('merchant_name') or t.get('description') or 'N/A')[:25],
                        t.get('payment_mode', 'CASH'),
                        format_currency_inr(t.get('amount', 0))
                    ])
            else:
                txn_table_data.append(["N/A", "N/A", "N/A", "No transactions found in this period.", "N/A", "₹0.00"])

            txn_table = Table(txn_table_data, colWidths=[70, 55, 90, 160, 65, 80])
            txn_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), brand_purple),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BACKGROUND', (0, 1), (-1, -1), light_bg),
                ('INNERGRID', (0, 0), (-1, -1), 0.5, border_color),
                ('BOX', (0, 0), (-1, -1), 1, brand_purple),
                ('ALIGN', (-1, 1), (-1, -1), 'RIGHT'),
            ]))
            story.append(txn_table)

        doc.build(story, canvasmaker=NumberedCanvas)
        return filepath, None
