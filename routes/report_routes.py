from flask import Blueprint, request, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from services.report_service import ReportService
from utils.response_utils import success_response, error_response

report_bp = Blueprint('report', __name__, url_prefix='/reports')

@report_bp.route('/monthly', methods=['GET'])
@report_bp.route('/summary', methods=['GET'])
@jwt_required()
def get_report_data():
    user_id = int(get_jwt_identity())
    report_type = request.args.get('report_type', default='monthly_summary')
    month = request.args.get('month', type=int)
    year = request.args.get('year', type=int)
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    data, err = ReportService.get_report_data(
        user_id=user_id,
        report_type=report_type,
        month=month,
        year=year,
        start_date_str=start_date,
        end_date_str=end_date
    )
    if err:
        return error_response(message=err, status_code=400)
    return success_response(data=data, status_code=200)

@report_bp.route('/download-pdf', methods=['GET'])
@jwt_required()
def download_pdf_report():
    user_id = int(get_jwt_identity())
    report_type = request.args.get('report_type', default='monthly_summary')
    month = request.args.get('month', type=int)
    year = request.args.get('year', type=int)
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    filepath, err = ReportService.generate_pdf_report(
        user_id=user_id,
        report_type=report_type,
        month=month,
        year=year,
        start_date_str=start_date,
        end_date_str=end_date
    )
    if err:
        return error_response(message=err, status_code=400)

    download_filename = f"{report_type}_report_{year or 'custom'}_{month or 'period'}.pdf"
    return send_file(
        filepath,
        as_attachment=True,
        download_name=download_filename,
        mimetype='application/pdf'
    )
