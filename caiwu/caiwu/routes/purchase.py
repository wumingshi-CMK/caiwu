from flask import Blueprint, request, jsonify
from db import db
from utils import login_required, get_current_company_id, require_permission
from datetime import datetime

purchase_bp = Blueprint('purchase', __name__)

@purchase_bp.route('/list', methods=['GET'])
@login_required
@require_permission('purchase:view')
def get_purchases():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    supplier_id = request.args.get('supplier_id')
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    sql = '''SELECT p.*, s.supplier_name 
             FROM purchase p 
             LEFT JOIN supplier s ON p.supplier_id = s.id 
             WHERE p.company_id = %s'''
    params = [company_id]
    
    if start_date:
        sql += ' AND p.purchase_date >= %s'
        params.append(start_date)
    if end_date:
        sql += ' AND p.purchase_date <= %s'
        params.append(end_date)
    if supplier_id:
        try:
            supplier_id_int = int(supplier_id)
            sql += ' AND p.supplier_id = %s'
            params.append(supplier_id_int)
        except (ValueError, TypeError):
            # 如果 supplier_id 无法转换为整数，忽略该筛选条件
            pass
    
    sql += ' ORDER BY p.purchase_date DESC, p.id DESC'
    purchases = db.execute_query(sql, tuple(params))
    
    return jsonify({'code': 200, 'data': purchases})

@purchase_bp.route('/<int:purchase_id>', methods=['GET'])
@login_required
@require_permission('purchase:view')
def get_purchase(purchase_id):
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    purchase = db.execute_one(
        '''SELECT p.*, s.supplier_name 
           FROM purchase p 
           LEFT JOIN supplier s ON p.supplier_id = s.id 
           WHERE p.id = %s AND p.company_id = %s''',
        (purchase_id, company_id)
    )
    if not purchase:
        return jsonify({'code': 404, 'message': '采购记录不存在'}), 404
    return jsonify({'code': 200, 'data': purchase})

@purchase_bp.route('', methods=['POST'])
@login_required
@require_permission('purchase:create')
def create_purchase():
    data = request.json
    supplier_id = data.get('supplier_id')
    purchase_date = data.get('purchase_date')
    purchase_amount = data.get('purchase_amount')
    payable_subject_id = data.get('payable_subject_id')
    
    if not supplier_id or not purchase_date or not purchase_amount or not payable_subject_id:
        return jsonify({'code': 400, 'message': '必填字段不能为空'}), 400
    
    user_id = request.current_user.get('user_id')
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    db.execute_query(
        '''INSERT INTO purchase 
           (supplier_id, purchase_date, purchase_amount, payable_subject_id, voucher_id, created_by, remark, company_id)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s)''',
        (supplier_id, purchase_date, purchase_amount, payable_subject_id, None, user_id, data.get('remark'), company_id)
    )
    
    return jsonify({'code': 200, 'message': '创建成功'})

@purchase_bp.route('/<int:purchase_id>', methods=['PUT'])
@login_required
@require_permission('purchase:update')
def update_purchase(purchase_id):
    data = request.json
    purchase_date = data.get('purchase_date')
    purchase_amount = data.get('purchase_amount')
    
    if not purchase_date or not purchase_amount:
        return jsonify({'code': 400, 'message': '采购日期和金额不能为空'}), 400
    
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    db.execute_query(
        'UPDATE purchase SET purchase_date = %s, purchase_amount = %s, remark = %s WHERE id = %s AND company_id = %s',
        (purchase_date, purchase_amount, data.get('remark'), purchase_id, company_id)
    )
    
    return jsonify({'code': 200, 'message': '更新成功'})

@purchase_bp.route('/<int:purchase_id>', methods=['DELETE'])
@login_required
@require_permission('purchase:delete')
def delete_purchase(purchase_id):
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    purchase = db.execute_one('SELECT voucher_id FROM purchase WHERE id = %s AND company_id = %s', (purchase_id, company_id))
    if purchase and purchase['voucher_id']:
        return jsonify({'code': 400, 'message': '该采购记录已关联凭证，无法删除'}), 400
    
    db.execute_query('DELETE FROM purchase WHERE id = %s AND company_id = %s', (purchase_id, company_id))
    return jsonify({'code': 200, 'message': '删除成功'})

@purchase_bp.route('/statistics/payable', methods=['GET'])
@login_required
@require_permission('purchase:view')
def get_payable_statistics():
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    result = db.execute_query(
        '''SELECT 
             p.supplier_id,
             s.supplier_name,
             SUM(p.purchase_amount) as total_amount,
             COUNT(p.id) as purchase_count
           FROM purchase p
           LEFT JOIN supplier s ON p.supplier_id = s.id
           WHERE p.voucher_id IS NULL AND p.company_id = %s
           GROUP BY p.supplier_id, s.supplier_name
           ORDER BY total_amount DESC''',
        (company_id,)
    )
    return jsonify({'code': 200, 'data': result})

@purchase_bp.route('/<int:purchase_id>/create-voucher', methods=['POST'])
@login_required
@require_permission('purchase:create_voucher')
def create_voucher_for_purchase(purchase_id):
    """为采购记录生成付款凭证"""
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    purchase = db.execute_one('SELECT * FROM purchase WHERE id = %s AND company_id = %s', (purchase_id, company_id))
    if not purchase:
        return jsonify({'code': 404, 'message': '采购记录不存在'}), 404
    
    if purchase['voucher_id']:
        return jsonify({'code': 400, 'message': '该采购记录已生成凭证'}), 400
    
    # 生成凭证编号
    today = datetime.now().strftime('%Y%m%d')
    voucher_no = f'PZ{today}{purchase_id:04d}'
    
    # 检查凭证编号是否已存在
    existing = db.execute_one('SELECT id FROM voucher WHERE voucher_no = %s', (voucher_no,))
    if existing:
        voucher_no = f'PZ{today}{purchase_id:04d}-{datetime.now().strftime("%H%M%S")}'
    
    user_id = request.current_user.get('user_id')
    
    # 获取凭证日期（从前端传入或使用采购日期）
    data = request.json
    voucher_date = data.get('voucher_date', purchase['purchase_date'])
    
    # 创建凭证
    voucher_id = db.execute_query(
        '''INSERT INTO voucher (voucher_no, voucher_date, summary, created_by)
           VALUES (%s, %s, %s, %s)''',
        (voucher_no, voucher_date, f'支付供应商{purchase["supplier_id"]}货款', user_id)
    )
    
    # 创建凭证分录：借：应付账款 贷：银行存款
    db.execute_query(
        '''INSERT INTO voucher_entry (voucher_id, subject_id, debit_amount, credit_amount, summary, sort_order)
           VALUES (%s, %s, %s, %s, %s, %s)''',
        (voucher_id, purchase['payable_subject_id'], purchase['purchase_amount'], 0, f'支付供应商货款', 0)
    )
    
    # 获取银行存款科目（假设科目编码为1002）
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    bank_subject = db.execute_one('SELECT id FROM account_subject WHERE subject_code = %s AND company_id = %s LIMIT 1', ('1002', company_id))
    if bank_subject:
        db.execute_query(
            '''INSERT INTO voucher_entry (voucher_id, subject_id, debit_amount, credit_amount, summary, sort_order)
               VALUES (%s, %s, %s, %s, %s, %s)''',
            (voucher_id, bank_subject['id'], 0, purchase['purchase_amount'], f'支付供应商货款', 1)
        )
    
    # 更新采购记录的凭证ID
    db.execute_query('UPDATE purchase SET voucher_id = %s WHERE id = %s', (voucher_id, purchase_id))
    
    return jsonify({'code': 200, 'message': '凭证生成成功', 'data': {'voucher_id': voucher_id}})
