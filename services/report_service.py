import os
from datetime import datetime
from flask import current_app
from sqlalchemy import extract
from extensions import db
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from models.user import User
from models.transaction import Transaction
from services.dashboard_service import DashboardService
from utils.currency_utils import format_currency_inr

class ReportService:
    @staticmethod
    def generate_monthly_pdf_report(user_id: int, month: int = None, year: int = None):
        user = User.query.get(user_id)
        if not user:
            return None, "User not found."

        summary = DashboardService.get_dashboard_summary(user_id, month, year)
        m = summary['month']
        y = summary['year']

        # Get monthly transactions
        txns = Transaction.query.filter(
            Transaction.user_id == user_id,
            extract('month', Transaction.transaction_date) == m,
            extract('year', Transaction.transaction_date) == y
        ).order_by(Transaction.transaction_date.desc()).all()

        filename = f"financial_report_user_{user_id}_{y}_{m}.pdf"
        filepath = os.path.join(current_app.config['REPORTS_FOLDER'], filename)

        doc = SimpleDocTemplate(filepath, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()

        # Title
        title_style = ParagraphStyle(
            'TitleStyle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#1E88E5'),
            spaceAfter=12
        )
        story.append(Paragraph(f"Personal Financial Report - {datetime(y, m, 1).strftime('%B %Y')}", title_style))
        story.append(Paragraph(f"User: <b>{user.full_name}</b> ({user.email}) | Currency: {user.currency}", styles['Normal']))
        story.append(Paragraph(f"Generated on: {datetime.now().strftime('%d %b %Y, %I:%M %p')}", styles['Normal']))
        story.append(Spacer(1, 15))

        # Financial Summary Table
        story.append(Paragraph("<b>Monthly Financial Summary</b>", styles['Heading2']))
        summary_data = [
            ["Total Income", format_currency_inr(summary['total_income'])],
            ["Total Expenses", format_currency_inr(summary['total_expenses'])],
            ["Net Savings", format_currency_inr(summary['net_savings'])],
            ["Savings Rate", f"{summary['savings_percentage']}%"],
            ["Monthly Budget", format_currency_inr(summary['monthly_budget'])],
            ["Remaining Budget", format_currency_inr(summary['remaining_budget'])],
        ]
        sum_table = Table(summary_data, colWidths=[200, 250])
        sum_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F5F5F5')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#1E88E5')),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ]))
        story.append(sum_table)
        story.append(Spacer(1, 20))

        # Transaction Table
        story.append(Paragraph("<b>Transaction Details</b>", styles['Heading2']))
        txn_table_data = [["Date", "Type", "Category", "Merchant / Description", "Amount"]]

        for t in txns:
            txn_table_data.append([
                t.transaction_date.strftime('%Y-%m-%d'),
                t.transaction_type,
                t.category.name if t.category else 'Uncategorized',
                (t.merchant_name or t.description or '')[:30],
                format_currency_inr(t.amount)
            ])

        if len(txn_table_data) > 1:
            txn_table = Table(txn_table_data, colWidths=[70, 60, 90, 170, 80])
            txn_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E88E5')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
                ('BOX', (0, 0), (-1, -1), 1, colors.grey),
            ]))
            story.append(txn_table)
        else:
            story.append(Paragraph("No transactions recorded for this month.", styles['Italic']))

        doc.build(story)
        return filepath, None
