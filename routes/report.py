from flask import Blueprint, request, jsonify
from db import db
from utils import login_required
from datetime import datetime

report_bp = Blueprint('report', __name__)

def validate_date(date_str):
    """验证日期格式和有效性"""
    try:
        datetime.strptime(date_str, '%Y-%m-%d')
        return True
    except ValueError:
        return False

@report_bp.route('/balance-sheet', methods=['GET'])
@login_required
def get_balance_sheet():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    if not start_date or not end_date:
        return jsonify({'code': 400, 'message': '开始日期和结束日期不能为空'}), 400

    if not validate_date(start_date) or not validate_date(end_date):
        return jsonify({'code': 400, 'message': '日期格式不正确或日期无效'}), 400
    
    # 资产类科目余额（借方余额 - 贷方余额）
    assets = db.execute_query(
        '''SELECT 
             asub.id,
             asub.subject_code,
             asub.subject_name,
             asub.subject_type,
             COALESCE(SUM(CASE WHEN asub.balance_direction = 1 THEN ve.debit_amount - ve.credit_amount 
                              ELSE ve.credit_amount - ve.debit_amount END), 0) as balance
           FROM account_subject asub
           LEFT JOIN voucher_entry ve ON asub.id = ve.subject_id
           LEFT JOIN voucher v ON ve.voucher_id = v.id
           WHERE asub.subject_type = 1 
             AND asub.is_enabled = 1
             AND (v.voucher_date IS NULL OR (v.voucher_date >= %s AND v.voucher_date <= %s))
           GROUP BY asub.id, asub.subject_code, asub.subject_name, asub.subject_type
           HAVING balance != 0
           ORDER BY asub.subject_code''',
        (start_date, end_date)
    )
    
    # 负债类科目余额
    liabilities = db.execute_query(
        '''SELECT 
             asub.id,
             asub.subject_code,
             asub.subject_name,
             asub.subject_type,
             COALESCE(SUM(CASE WHEN asub.balance_direction = 2 THEN ve.credit_amount - ve.debit_amount 
                              ELSE ve.debit_amount - ve.credit_amount END), 0) as balance
           FROM account_subject asub
           LEFT JOIN voucher_entry ve ON asub.id = ve.subject_id
           LEFT JOIN voucher v ON ve.voucher_id = v.id
           WHERE asub.subject_type = 2 
             AND asub.is_enabled = 1
             AND (v.voucher_date IS NULL OR (v.voucher_date >= %s AND v.voucher_date <= %s))
           GROUP BY asub.id, asub.subject_code, asub.subject_name, asub.subject_type
           HAVING balance != 0
           ORDER BY asub.subject_code''',
        (start_date, end_date)
    )
    
    # 权益类科目余额
    equity = db.execute_query(
        '''SELECT 
             asub.id,
             asub.subject_code,
             asub.subject_name,
             asub.subject_type,
             COALESCE(SUM(CASE WHEN asub.balance_direction = 2 THEN ve.credit_amount - ve.debit_amount 
                              ELSE ve.debit_amount - ve.credit_amount END), 0) as balance
           FROM account_subject asub
           LEFT JOIN voucher_entry ve ON asub.id = ve.subject_id
           LEFT JOIN voucher v ON ve.voucher_id = v.id
           WHERE asub.subject_type = 3 
             AND asub.is_enabled = 1
             AND (v.voucher_date IS NULL OR (v.voucher_date >= %s AND v.voucher_date <= %s))
           GROUP BY asub.id, asub.subject_code, asub.subject_name, asub.subject_type
           HAVING balance != 0
           ORDER BY asub.subject_code''',
        (start_date, end_date)
    )
    
    total_assets = sum(float(item['balance']) for item in assets)
    total_liabilities = sum(float(item['balance']) for item in liabilities)
    total_equity = sum(float(item['balance']) for item in equity)
    
    return jsonify({
        'code': 200,
        'data': {
            'assets': assets,
            'liabilities': liabilities,
            'equity': equity,
            'total_assets': total_assets,
            'total_liabilities': total_liabilities,
            'total_equity': total_equity,
            'total_liabilities_equity': total_liabilities + total_equity
        }
    })

@report_bp.route('/profit-loss', methods=['GET'])
@login_required
def get_profit_loss():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    if not start_date or not end_date:
        return jsonify({'code': 400, 'message': '开始日期和结束日期不能为空'}), 400

    if not validate_date(start_date) or not validate_date(end_date):
        return jsonify({'code': 400, 'message': '日期格式不正确或日期无效'}), 400
    
    # 收入类科目（损益类，余额方向为贷方）
    income = db.execute_query(
        '''SELECT 
             asub.id,
             asub.subject_code,
             asub.subject_name,
             COALESCE(SUM(ve.credit_amount - ve.debit_amount), 0) as amount
           FROM account_subject asub
           LEFT JOIN voucher_entry ve ON asub.id = ve.subject_id
           LEFT JOIN voucher v ON ve.voucher_id = v.id
           WHERE asub.subject_type = 5 
             AND asub.balance_direction = 2
             AND asub.is_enabled = 1
             AND v.voucher_date >= %s AND v.voucher_date <= %s
           GROUP BY asub.id, asub.subject_code, asub.subject_name
           HAVING amount != 0
           ORDER BY asub.subject_code''',
        (start_date, end_date)
    )
    
    # 成本费用类科目（损益类，余额方向为借方）
    expenses = db.execute_query(
        '''SELECT 
             asub.id,
             asub.subject_code,
             asub.subject_name,
             COALESCE(SUM(ve.debit_amount - ve.credit_amount), 0) as amount
           FROM account_subject asub
           LEFT JOIN voucher_entry ve ON asub.id = ve.subject_id
           LEFT JOIN voucher v ON ve.voucher_id = v.id
           WHERE asub.subject_type = 5 
             AND asub.balance_direction = 1
             AND asub.is_enabled = 1
             AND v.voucher_date >= %s AND v.voucher_date <= %s
           GROUP BY asub.id, asub.subject_code, asub.subject_name
           HAVING amount != 0
           ORDER BY asub.subject_code''',
        (start_date, end_date)
    )
    
    total_income = sum(float(item['amount']) for item in income)
    total_expenses = sum(float(item['amount']) for item in expenses)
    net_profit = total_income - total_expenses
    
    return jsonify({
        'code': 200,
        'data': {
            'income': income,
            'expenses': expenses,
            'total_income': total_income,
            'total_expenses': total_expenses,
            'net_profit': net_profit
        }
    })

@report_bp.route('/cash-flow', methods=['GET'])
@login_required
def get_cash_flow():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    if not start_date or not end_date:
        return jsonify({'code': 400, 'message': '开始日期和结束日期不能为空'}), 400

    if not validate_date(start_date) or not validate_date(end_date):
        return jsonify({'code': 400, 'message': '日期格式不正确或日期无效'}), 400
    
    # 经营活动现金流量（简化处理，基于现金科目）
    operating = db.execute_query(
        '''SELECT 
             asub.subject_name,
             COALESCE(SUM(ve.debit_amount - ve.credit_amount), 0) as amount
           FROM account_subject asub
           LEFT JOIN voucher_entry ve ON asub.id = ve.subject_id
           LEFT JOIN voucher v ON ve.voucher_id = v.id
           WHERE asub.subject_code LIKE '1001%%'
             AND asub.is_enabled = 1
             AND v.voucher_date >= %s AND v.voucher_date <= %s
           GROUP BY asub.id, asub.subject_name''',
        (start_date, end_date)
    )
    
    return jsonify({
        'code': 200,
        'data': {
            'operating': operating,
            'investing': [],
            'financing': []
        }
    })

