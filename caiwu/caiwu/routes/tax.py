from flask import Blueprint, request, jsonify
from db import db
from utils import login_required, get_current_company_id
from datetime import datetime

tax_bp = Blueprint('tax', __name__)

@tax_bp.route('/type/list', methods=['GET'])
@login_required
def get_tax_types():
    types = db.execute_query('SELECT * FROM tax_type ORDER BY id')
    return jsonify({'code': 200, 'data': types})

@tax_bp.route('/type', methods=['POST'])
@login_required
def create_tax_type():
    data = request.json
    tax_name = data.get('tax_name')
    tax_rate = data.get('tax_rate')
    
    if not tax_name or tax_rate is None:
        return jsonify({'code': 400, 'message': '税种名称和税率不能为空'}), 400
    
    existing = db.execute_one('SELECT id FROM tax_type WHERE tax_name = %s', (tax_name,))
    if existing:
        return jsonify({'code': 400, 'message': '税种名称已存在'}), 400
    
    db.execute_query(
        'INSERT INTO tax_type (tax_name, tax_rate) VALUES (%s, %s)',
        (tax_name, tax_rate)
    )
    
    return jsonify({'code': 200, 'message': '创建成功'})

@tax_bp.route('/type/<int:type_id>', methods=['PUT'])
@login_required
def update_tax_type(type_id):
    data = request.json
    tax_name = data.get('tax_name')
    tax_rate = data.get('tax_rate')
    
    if not tax_name or tax_rate is None:
        return jsonify({'code': 400, 'message': '税种名称和税率不能为空'}), 400
    
    db.execute_query(
        'UPDATE tax_type SET tax_name = %s, tax_rate = %s WHERE id = %s',
        (tax_name, tax_rate, type_id)
    )
    
    return jsonify({'code': 200, 'message': '更新成功'})

@tax_bp.route('/type/<int:type_id>', methods=['DELETE'])
@login_required
def delete_tax_type(type_id):
    accrual = db.execute_one('SELECT id FROM tax_accrual WHERE tax_type_id = %s LIMIT 1', (type_id,))
    if accrual:
        return jsonify({'code': 400, 'message': '该税种存在计提记录，无法删除'}), 400
    
    db.execute_query('DELETE FROM tax_type WHERE id = %s', (type_id,))
    return jsonify({'code': 200, 'message': '删除成功'})

@tax_bp.route('/accrual/list', methods=['GET'])
@login_required
def get_tax_accruals():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    tax_type_id = request.args.get('tax_type_id')
    
    sql = '''SELECT ta.*, tt.tax_name, tt.tax_rate 
             FROM tax_accrual ta 
             LEFT JOIN tax_type tt ON ta.tax_type_id = tt.id 
             WHERE 1=1'''
    params = []
    
    if start_date:
        sql += ' AND ta.accrual_date >= %s'
        params.append(start_date)
    if end_date:
        sql += ' AND ta.accrual_date <= %s'
        params.append(end_date)
    if tax_type_id:
        sql += ' AND ta.tax_type_id = %s'
        params.append(tax_type_id)
    
    sql += ' ORDER BY ta.accrual_date DESC, ta.id DESC'
    accruals = db.execute_query(sql, tuple(params) if params else None)
    
    return jsonify({'code': 200, 'data': accruals})

@tax_bp.route('/accrual/<int:accrual_id>', methods=['GET'])
@login_required
def get_tax_accrual(accrual_id):
    accrual = db.execute_one(
        '''SELECT ta.*, tt.tax_name, tt.tax_rate 
           FROM tax_accrual ta 
           LEFT JOIN tax_type tt ON ta.tax_type_id = tt.id 
           WHERE ta.id = %s''',
        (accrual_id,)
    )
    if not accrual:
        return jsonify({'code': 404, 'message': '税金计提记录不存在'}), 404
    return jsonify({'code': 200, 'data': accrual})

@tax_bp.route('/accrual', methods=['POST'])
@login_required
def create_tax_accrual():
    data = request.json
    tax_type_id = data.get('tax_type_id')
    accrual_date = data.get('accrual_date')
    tax_base = data.get('tax_base')
    
    if not tax_type_id or not accrual_date or tax_base is None:
        return jsonify({'code': 400, 'message': '税种、计提日期和计税基数不能为空'}), 400
    
    tax_type = db.execute_one('SELECT tax_rate FROM tax_type WHERE id = %s', (tax_type_id,))
    if not tax_type:
        return jsonify({'code': 400, 'message': '税种不存在'}), 400
    
    tax_amount = float(tax_base) * float(tax_type['tax_rate'])
    
    user_id = request.current_user.get('user_id')
    db.execute_query(
        '''INSERT INTO tax_accrual 
           (tax_type_id, accrual_date, tax_base, tax_amount, created_by, remark)
           VALUES (%s, %s, %s, %s, %s, %s)''',
        (tax_type_id, accrual_date, tax_base, tax_amount, user_id, data.get('remark'))
    )
    
    return jsonify({'code': 200, 'message': '创建成功', 'data': {'tax_amount': tax_amount}})

@tax_bp.route('/accrual/<int:accrual_id>', methods=['PUT'])
@login_required
def update_tax_accrual(accrual_id):
    data = request.json
    accrual_date = data.get('accrual_date')
    tax_base = data.get('tax_base')
    tax_type_id = data.get('tax_type_id')
    
    if not accrual_date or tax_base is None:
        return jsonify({'code': 400, 'message': '计提日期和计税基数不能为空'}), 400
    
    if tax_type_id:
        tax_type = db.execute_one('SELECT tax_rate FROM tax_type WHERE id = %s', (tax_type_id,))
        if tax_type:
            tax_amount = float(tax_base) * float(tax_type['tax_rate'])
            db.execute_query(
                '''UPDATE tax_accrual 
                   SET tax_type_id = %s, accrual_date = %s, tax_base = %s, tax_amount = %s, remark = %s 
                   WHERE id = %s''',
                (tax_type_id, accrual_date, tax_base, tax_amount, data.get('remark'), accrual_id)
            )
        else:
            return jsonify({'code': 400, 'message': '税种不存在'}), 400
    else:
        accrual = db.execute_one('SELECT tax_type_id FROM tax_accrual WHERE id = %s', (accrual_id,))
        if accrual:
            tax_type = db.execute_one('SELECT tax_rate FROM tax_type WHERE id = %s', (accrual['tax_type_id'],))
            if tax_type:
                tax_amount = float(tax_base) * float(tax_type['tax_rate'])
                db.execute_query(
                    '''UPDATE tax_accrual 
                       SET accrual_date = %s, tax_base = %s, tax_amount = %s, remark = %s 
                       WHERE id = %s''',
                    (accrual_date, tax_base, tax_amount, data.get('remark'), accrual_id)
                )
    
    return jsonify({'code': 200, 'message': '更新成功'})

@tax_bp.route('/accrual/<int:accrual_id>', methods=['DELETE'])
@login_required
def delete_tax_accrual(accrual_id):
    accrual = db.execute_one('SELECT voucher_id FROM tax_accrual WHERE id = %s', (accrual_id,))
    if accrual and accrual['voucher_id']:
        return jsonify({'code': 400, 'message': '该税金计提记录已关联凭证，无法删除'}), 400
    
    db.execute_query('DELETE FROM tax_accrual WHERE id = %s', (accrual_id,))
    return jsonify({'code': 200, 'message': '删除成功'})

@tax_bp.route('/accrual/<int:accrual_id>/create-voucher', methods=['POST'])
@login_required
def create_voucher_for_tax_accrual(accrual_id):
    """为税金计提生成纳税凭证"""
    accrual = db.execute_one('SELECT * FROM tax_accrual WHERE id = %s', (accrual_id,))
    if not accrual:
        return jsonify({'code': 404, 'message': '税金计提记录不存在'}), 404
    
    if accrual['voucher_id']:
        return jsonify({'code': 400, 'message': '该税金计提记录已生成凭证'}), 400
    
    tax_type = db.execute_one('SELECT tax_name FROM tax_type WHERE id = %s', (accrual['tax_type_id'],))
    tax_name = tax_type['tax_name'] if tax_type else '税金'
    
    # 生成凭证编号
    today = datetime.now().strftime('%Y%m%d')
    voucher_no = f'PZ{today}{accrual_id:04d}'
    
    # 检查凭证编号是否已存在
    existing = db.execute_one('SELECT id FROM voucher WHERE voucher_no = %s', (voucher_no,))
    if existing:
        voucher_no = f'PZ{today}{accrual_id:04d}-{datetime.now().strftime("%H%M%S")}'
    
    user_id = request.current_user.get('user_id')
    
    # 获取凭证日期（从前端传入或使用计提日期）
    data = request.json
    voucher_date = data.get('voucher_date', accrual['accrual_date'])
    
    # 创建凭证
    voucher_id = db.execute_query(
        '''INSERT INTO voucher (voucher_no, voucher_date, summary, created_by)
           VALUES (%s, %s, %s, %s)''',
        (voucher_no, voucher_date, f'缴纳{tax_name}', user_id)
    )
    
    # 创建凭证分录：借：应交税费 贷：银行存款
    # 获取应交税费科目（假设科目编码为2211）
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    tax_subject = db.execute_one('SELECT id FROM account_subject WHERE subject_code = %s AND company_id = %s LIMIT 1', ('2211', company_id))
    if tax_subject:
        db.execute_query(
            '''INSERT INTO voucher_entry (voucher_id, subject_id, debit_amount, credit_amount, summary, sort_order)
               VALUES (%s, %s, %s, %s, %s, %s)''',
            (voucher_id, tax_subject['id'], accrual['tax_amount'], 0, f'缴纳{tax_name}', 0)
        )
    
    # 获取银行存款科目（假设科目编码为1002）
    bank_subject = db.execute_one('SELECT id FROM account_subject WHERE subject_code = %s AND company_id = %s LIMIT 1', ('1002', company_id))
    if bank_subject:
        db.execute_query(
            '''INSERT INTO voucher_entry (voucher_id, subject_id, debit_amount, credit_amount, summary, sort_order)
               VALUES (%s, %s, %s, %s, %s, %s)''',
            (voucher_id, bank_subject['id'], 0, accrual['tax_amount'], f'缴纳{tax_name}', 1)
        )
    
    # 更新税金计提记录的凭证ID
    db.execute_query('UPDATE tax_accrual SET voucher_id = %s WHERE id = %s', (voucher_id, accrual_id))
    
    return jsonify({'code': 200, 'message': '纳税凭证生成成功', 'data': {'voucher_id': voucher_id}})

@tax_bp.route('/statistics/payable', methods=['GET'])
@login_required
def get_tax_payable_statistics():
    """获取待纳税统计"""
    result = db.execute_query(
        '''SELECT 
             tt.id as tax_type_id,
             tt.tax_name,
             SUM(ta.tax_amount) as total_amount,
             COUNT(ta.id) as accrual_count
           FROM tax_accrual ta
           LEFT JOIN tax_type tt ON ta.tax_type_id = tt.id
           WHERE ta.voucher_id IS NULL
           GROUP BY ta.tax_type_id, tt.id, tt.tax_name
           ORDER BY total_amount DESC'''
    )
    return jsonify({'code': 200, 'data': result})
