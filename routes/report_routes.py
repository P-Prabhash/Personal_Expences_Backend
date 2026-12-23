from flask import Blueprint, request, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from services.report_service import ReportService
from services.dashboard_service import DashboardService
from utils.response_utils import success_response, error_response

report_bp = Blueprint('report', __name__, url_prefix='/reports')

@report_bp.route('/monthly', methods=['GET'])
@jwt_required()
def get_monthly_report_data():
    user_id = int(get_jwt_identity())
    month = request.args.get('month', type=int)
    year = request.args.get('year', type=int)
    summary = DashboardService.get_dashboard_summary(user_id, month, year)
    return success_response(data=summary, status_code=200)

@report_bp.route('/download-pdf', methods=['GET'])
@jwt_required()
def download_pdf_report():
    user_id = int(get_jwt_identity())
    month = request.args.get('month', type=int)
    year = request.args.get('year', type=int)
    filepath, err = ReportService.generate_monthly_pdf_report(user_id, month, year)
    if err:
        return error_response(message=err, status_code=400)
    return send_file(filepath, as_attachment=True, download_name=f"financial_report_{year}_{month}.pdf", mimetype='application/pdf')
