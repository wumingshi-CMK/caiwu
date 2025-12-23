from flask import Blueprint, jsonify
from db import db
from utils import login_required, get_current_company_id, require_permission
from datetime import datetime, timedelta

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/statistics', methods=['GET'])
@login_required
@require_permission('dashboard:view')
def get_statistics():
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    # 应收账款余额（未关联凭证的销售金额）
    receivable = db.execute_one(
        'SELECT COALESCE(SUM(sale_amount), 0) as amount FROM sale WHERE voucher_id IS NULL AND company_id = %s',
        (company_id,)
    )

    # 应付账款余额（未关联凭证的采购金额）
    payable = db.execute_one(
        'SELECT COALESCE(SUM(purchase_amount), 0) as amount FROM purchase WHERE voucher_id IS NULL AND company_id = %s',
        (company_id,)
    )
    
    # 凭证数量
    voucher_count = db.execute_one('SELECT COUNT(*) as count FROM voucher')
    
    # 本月收入（当前月份的销售总额）
    today = datetime.now()
    current_month = today.strftime('%Y-%m')
    monthly_income = db.execute_one(
        '''SELECT COALESCE(SUM(sale_amount), 0) as amount
           FROM sale
           WHERE DATE_FORMAT(sale_date, '%%Y-%%m') = %s AND company_id = %s''',
        (current_month, company_id)
    )
    
    # 月度收支趋势（最近6个月）
    monthly_data = []
    today = datetime.now()
    for i in range(5, -1, -1):
        month_start = (today - timedelta(days=30*i)).replace(day=1)
        month_end = (month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        
        month_str = month_start.strftime('%Y-%m')
        month_label = month_start.strftime('%Y年%m月')
        
        # 收入（销售金额）
        income_result = db.execute_one(
            '''SELECT COALESCE(SUM(sale_amount), 0) as amount
               FROM sale
               WHERE DATE_FORMAT(sale_date, '%%Y-%%m') = %s AND company_id = %s''',
            (month_str, company_id)
        )
        income = float(income_result['amount']) if income_result else 0

        # 支出（采购金额 + 费用）
        purchase_result = db.execute_one(
            '''SELECT COALESCE(SUM(purchase_amount), 0) as amount
               FROM purchase
               WHERE DATE_FORMAT(purchase_date, '%%Y-%%m') = %s AND company_id = %s''',
            (month_str, company_id)
        )
        expense_result = db.execute_one(
            '''SELECT COALESCE(SUM(expense_amount), 0) as amount
               FROM expense
               WHERE DATE_FORMAT(expense_date, '%%Y-%%m') = %s AND company_id = %s''',
            (month_str, company_id)
        )
        purchase_amount = float(purchase_result['amount']) if purchase_result else 0
        expense_amount = float(expense_result['amount']) if expense_result else 0
        total_expense = purchase_amount + expense_amount
        
        monthly_data.append({
            'month': month_label,
            'income': income,
            'expense': total_expense
        })
    
    # 最近销售记录（最近10条）
    recent_sales = db.execute_query(
        '''SELECT
               s.id,
               s.sale_date,
               s.sale_amount,
               s.voucher_id,
               c.customer_name
           FROM sale s
           LEFT JOIN customer c ON s.customer_id = c.id
           WHERE s.company_id = %s
           ORDER BY s.sale_date DESC, s.id DESC
           LIMIT 10''',
        (company_id,)
    )
    
    return jsonify({
        'code': 200,
        'data': {
            'receivable_amount': float(receivable['amount']) if receivable else 0,
            'payable_amount': float(payable['amount']) if payable else 0,
            'voucher_count': voucher_count['count'] if voucher_count else 0,
            'monthly_income': float(monthly_income['amount']) if monthly_income else 0,
            'monthly_data': monthly_data,
            'recent_sales': [
                {
                    'id': item['id'],
                    'sale_date': item['sale_date'].strftime('%Y-%m-%d') if item['sale_date'] else '',
                    'sale_amount': float(item['sale_amount']),
                    'voucher_id': item['voucher_id'],
                    'customer_name': item['customer_name'] or '未知客户'
                }
                for item in recent_sales
            ]
        }
    })

