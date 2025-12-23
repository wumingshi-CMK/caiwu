from flask import Blueprint, request, jsonify
from db import db
from utils import login_required, get_current_company_id, require_permission
from datetime import datetime

sale_bp = Blueprint('sale', __name__)

@sale_bp.route('/list', methods=['GET'])
@login_required
@require_permission('sale:view')
def get_sales():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    customer_id = request.args.get('customer_id')
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    sql = '''SELECT s.*, c.customer_name
             FROM sale s
             LEFT JOIN customer c ON s.customer_id = c.id
             WHERE s.company_id = %s'''
    params = [company_id]
    
    if start_date:
        sql += ' AND s.sale_date >= %s'
        params.append(start_date)
    if end_date:
        sql += ' AND s.sale_date <= %s'
        params.append(end_date)
    if customer_id:
        sql += ' AND s.customer_id = %s'
        params.append(customer_id)
    
    sql += ' ORDER BY s.sale_date DESC, s.id DESC'
    sales = db.execute_query(sql, tuple(params) if params else None)
    
    return jsonify({'code': 200, 'data': sales})

@sale_bp.route('/<int:sale_id>', methods=['GET'])
@login_required
@require_permission('sale:view')
def get_sale(sale_id):
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    sale = db.execute_one(
        '''SELECT s.*, c.customer_name
           FROM sale s
           LEFT JOIN customer c ON s.customer_id = c.id
           WHERE s.id = %s AND s.company_id = %s''',
        (sale_id, company_id)
    )
    if not sale:
        return jsonify({'code': 404, 'message': '销售记录不存在'}), 404
    return jsonify({'code': 200, 'data': sale})

@sale_bp.route('', methods=['POST'])
@login_required
@require_permission('sale:create')
def create_sale():
    data = request.json
    customer_id = data.get('customer_id')
    sale_date = data.get('sale_date')
    sale_amount = data.get('sale_amount')
    receivable_subject_id = data.get('receivable_subject_id')

    if not customer_id or not sale_date or not sale_amount or not receivable_subject_id:
        return jsonify({'code': 400, 'message': '必填字段不能为空'}), 400

    user_id = request.current_user.get('user_id')
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    db.execute_query(
        '''INSERT INTO sale
           (customer_id, sale_date, sale_amount, receivable_subject_id, created_by, remark, company_id)
           VALUES (%s, %s, %s, %s, %s, %s, %s)''',
        (customer_id, sale_date, sale_amount, receivable_subject_id, user_id, data.get('remark'), company_id)
    )
    
    return jsonify({'code': 200, 'message': '创建成功'})

@sale_bp.route('/<int:sale_id>', methods=['PUT'])
@login_required
@require_permission('sale:update')
def update_sale(sale_id):
    data = request.json
    sale_date = data.get('sale_date')
    sale_amount = data.get('sale_amount')

    if not sale_date or not sale_amount:
        return jsonify({'code': 400, 'message': '销售日期和金额不能为空'}), 400

    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    db.execute_query(
        'UPDATE sale SET sale_date = %s, sale_amount = %s, remark = %s WHERE id = %s AND company_id = %s',
        (sale_date, sale_amount, data.get('remark'), sale_id, company_id)
    )
    
    return jsonify({'code': 200, 'message': '更新成功'})

@sale_bp.route('/<int:sale_id>', methods=['DELETE'])
@login_required
@require_permission('sale:delete')
def delete_sale(sale_id):
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    sale = db.execute_one('SELECT voucher_id FROM sale WHERE id = %s AND company_id = %s', (sale_id, company_id))
    if sale and sale['voucher_id']:
        return jsonify({'code': 400, 'message': '该销售记录已关联凭证，无法删除'}), 400

    db.execute_query('DELETE FROM sale WHERE id = %s AND company_id = %s', (sale_id, company_id))
    return jsonify({'code': 200, 'message': '删除成功'})

@sale_bp.route('/statistics/receivable', methods=['GET'])
@login_required
@require_permission('sale:view')
def get_receivable_statistics():
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    result = db.execute_query(
        '''SELECT
             s.customer_id,
             c.customer_name,
             SUM(s.sale_amount) as total_amount,
             COUNT(s.id) as sale_count
           FROM sale s
           LEFT JOIN customer c ON s.customer_id = c.id
           WHERE s.voucher_id IS NULL AND s.company_id = %s
           GROUP BY s.customer_id, c.customer_name
           ORDER BY total_amount DESC''',
        (company_id,)
    )
    return jsonify({'code': 200, 'data': result})

@sale_bp.route('/<int:sale_id>/create-voucher', methods=['POST'])
@login_required
@require_permission('sale:create_voucher')
def create_voucher_for_sale(sale_id):
    """为销售记录生成收款凭证"""
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    sale = db.execute_one('SELECT * FROM sale WHERE id = %s AND company_id = %s', (sale_id, company_id))
    if not sale:
        return jsonify({'code': 404, 'message': '销售记录不存在'}), 404
    
    if sale['voucher_id']:
        return jsonify({'code': 400, 'message': '该销售记录已生成凭证'}), 400
    
    # 生成凭证编号
    today = datetime.now().strftime('%Y%m%d')
    voucher_no = f'PZ{today}{sale_id:04d}'
    
    # 检查凭证编号是否已存在
    existing = db.execute_one('SELECT id FROM voucher WHERE voucher_no = %s', (voucher_no,))
    if existing:
        voucher_no = f'PZ{today}{sale_id:04d}-{datetime.now().strftime("%H%M%S")}'
    
    user_id = request.current_user.get('user_id')
    
    # 获取凭证日期（从前端传入或使用销售日期）
    data = request.json
    voucher_date = data.get('voucher_date', sale['sale_date'])
    
    # 创建凭证
    voucher_id = db.execute_query(
        '''INSERT INTO voucher (voucher_no, voucher_date, summary, created_by)
           VALUES (%s, %s, %s, %s)''',
        (voucher_no, voucher_date, f'收到客户{sale["customer_id"]}货款', user_id)
    )
    
    # 创建凭证分录：借：银行存款 贷：应收账款
    # 获取银行存款科目（假设科目编码为1002）
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    bank_subject = db.execute_one('SELECT id FROM account_subject WHERE subject_code = %s AND company_id = %s LIMIT 1', ('1002', company_id))
    if bank_subject:
        db.execute_query(
            '''INSERT INTO voucher_entry (voucher_id, subject_id, debit_amount, credit_amount, summary, sort_order)
               VALUES (%s, %s, %s, %s, %s, %s)''',
            (voucher_id, bank_subject['id'], sale['sale_amount'], 0, f'收到客户货款', 0)
        )
    
    db.execute_query(
        '''INSERT INTO voucher_entry (voucher_id, subject_id, debit_amount, credit_amount, summary, sort_order)
           VALUES (%s, %s, %s, %s, %s, %s)''',
        (voucher_id, sale['receivable_subject_id'], 0, sale['sale_amount'], f'收到客户货款', 1)
    )
    
    # 更新销售记录的凭证ID
    db.execute_query('UPDATE sale SET voucher_id = %s WHERE id = %s', (voucher_id, sale_id))
    
    return jsonify({'code': 200, 'message': '凭证生成成功', 'data': {'voucher_id': voucher_id}})
