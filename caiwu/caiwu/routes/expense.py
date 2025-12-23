from flask import Blueprint, request, jsonify
from db import db
from utils import login_required, get_current_company_id, require_permission
from datetime import datetime

expense_bp = Blueprint('expense', __name__)

@expense_bp.route('/type/list', methods=['GET'])
@login_required
@require_permission('expense:view')
def get_expense_types():
    """获取当前企业的费用类型列表"""
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    types = db.execute_query(
        '''SELECT et.*, asub.subject_name
           FROM expense_type et
           LEFT JOIN account_subject asub ON et.subject_id = asub.id
           WHERE et.company_id = %s
           ORDER BY et.id''',
        (company_id,)
    )
    return jsonify({'code': 200, 'data': types})

@expense_bp.route('/type/simple', methods=['GET'])
@login_required
@require_permission('expense:create')
def get_expense_types_simple():
    """获取当前企业的费用类型列表（简化版，用于申请）"""
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    types = db.execute_query(
        '''SELECT et.id, et.expense_type_name
           FROM expense_type et
           WHERE et.company_id = %s
           ORDER BY et.id''',
        (company_id,)
    )
    return jsonify({'code': 200, 'data': types})

@expense_bp.route('/type', methods=['POST'])
@login_required
@require_permission('expense:create')
def create_expense_type():
    """创建费用类型"""
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    data = request.json
    expense_type_name = data.get('expense_type_name')
    subject_id = data.get('subject_id')

    if not expense_type_name or not subject_id:
        return jsonify({'code': 400, 'message': '费用类型名称和关联科目不能为空'}), 400

    existing = db.execute_one('SELECT id FROM expense_type WHERE expense_type_name = %s AND company_id = %s', (expense_type_name, company_id))
    if existing:
        return jsonify({'code': 400, 'message': '费用类型名称已存在'}), 400

    db.execute_query(
        'INSERT INTO expense_type (expense_type_name, subject_id, company_id) VALUES (%s, %s, %s)',
        (expense_type_name, subject_id, company_id)
    )

    return jsonify({'code': 200, 'message': '创建成功'})

@expense_bp.route('/type/<int:type_id>', methods=['PUT'])
@login_required
@require_permission('expense:update')
def update_expense_type(type_id):
    data = request.json
    expense_type_name = data.get('expense_type_name')
    subject_id = data.get('subject_id')
    
    if not expense_type_name or not subject_id:
        return jsonify({'code': 400, 'message': '费用类型名称和关联科目不能为空'}), 400
    
    db.execute_query(
        'UPDATE expense_type SET expense_type_name = %s, subject_id = %s WHERE id = %s',
        (expense_type_name, subject_id, type_id)
    )
    
    return jsonify({'code': 200, 'message': '更新成功'})

@expense_bp.route('/type/<int:type_id>', methods=['DELETE'])
@login_required
@require_permission('expense:delete')
def delete_expense_type(type_id):
    expense = db.execute_one('SELECT id FROM expense WHERE expense_type_id = %s LIMIT 1', (type_id,))
    if expense:
        return jsonify({'code': 400, 'message': '该费用类型存在费用记录，无法删除'}), 400
    
    db.execute_query('DELETE FROM expense_type WHERE id = %s', (type_id,))
    return jsonify({'code': 200, 'message': '删除成功'})

@expense_bp.route('/list', methods=['GET'])
@login_required
@require_permission('expense:view')
def get_expenses():
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    employee_id = request.args.get('employee_id')

    sql = '''SELECT e.*, emp.employee_name, et.expense_type_name
             FROM expense e
             LEFT JOIN employee emp ON e.employee_id = emp.id
             LEFT JOIN user u ON emp.employee_name = u.real_name
             LEFT JOIN expense_type et ON e.expense_type_id = et.id
             WHERE u.company_id = %s'''
    params = [company_id]

    if start_date:
        sql += ' AND e.expense_date >= %s'
        params.append(start_date)
    if end_date:
        sql += ' AND e.expense_date <= %s'
        params.append(end_date)
    if employee_id:
        sql += ' AND e.employee_id = %s'
        params.append(employee_id)

    sql += ' ORDER BY e.expense_date DESC, e.id DESC'
    expenses = db.execute_query(sql, tuple(params))

    return jsonify({'code': 200, 'data': expenses})

@expense_bp.route('/<int:expense_id>', methods=['GET'])
@login_required
@require_permission('expense:view')
def get_expense(expense_id):
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    expense = db.execute_one(
        '''SELECT e.*, emp.employee_name, et.expense_type_name
           FROM expense e
           LEFT JOIN employee emp ON e.employee_id = emp.id
           LEFT JOIN user u ON emp.employee_name = u.real_name
           LEFT JOIN expense_type et ON e.expense_type_id = et.id
           WHERE e.id = %s AND u.company_id = %s''',
        (expense_id, company_id)
    )
    if not expense:
        return jsonify({'code': 404, 'message': '费用记录不存在'}), 404
    return jsonify({'code': 200, 'data': expense})

@expense_bp.route('', methods=['POST'])
@login_required
@require_permission('expense:create')
def create_expense():
    """创建费用申请"""
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    data = request.json
    expense_type_id = data.get('expense_type_id')
    expense_amount = data.get('expense_amount')
    expense_date = data.get('expense_date')
    expense_description = data.get('expense_description')

    if not expense_type_id or not expense_amount or not expense_date or not expense_description:
        return jsonify({'code': 400, 'message': '必填字段不能为空'}), 400

    user_id = request.current_user.get('user_id')

    # 查找当前用户对应的员工记录（通过企业关联）
    employee = db.execute_one(
        '''SELECT e.id FROM employee e
           JOIN user u ON e.employee_name = u.real_name
           WHERE u.id = %s AND u.company_id = %s''',
        (user_id, company_id)
    )

    if not employee:
        return jsonify({'code': 400, 'message': '您还不是企业员工，无法申请报销'}), 400

    # 验证费用类型是否存在
    expense_type = db.execute_one(
        'SELECT id FROM expense_type WHERE id = %s',
        (expense_type_id,)
    )
    if not expense_type:
        return jsonify({'code': 400, 'message': '费用类型不存在'}), 400

    # 创建费用申请，使用 remark 字段存储费用说明
    db.execute_query(
        '''INSERT INTO expense
           (employee_id, expense_type_id, expense_amount, expense_date, remark, created_by)
           VALUES (%s, %s, %s, %s, %s, %s)''',
        (employee['id'], expense_type_id, expense_amount, expense_date, expense_description, user_id)
    )

    return jsonify({'code': 200, 'message': '申请提交成功，等待管理员审核'})

@expense_bp.route('/<int:expense_id>', methods=['PUT'])
@login_required
@require_permission('expense:update')
def update_expense(expense_id):
    data = request.json
    expense_amount = data.get('expense_amount')
    expense_date = data.get('expense_date')
    
    if not expense_amount or not expense_date:
        return jsonify({'code': 400, 'message': '费用金额和日期不能为空'}), 400
    
    db.execute_query(
        'UPDATE expense SET expense_amount = %s, expense_date = %s, remark = %s WHERE id = %s',
        (expense_amount, expense_date, data.get('remark'), expense_id)
    )
    
    return jsonify({'code': 200, 'message': '更新成功'})

@expense_bp.route('/<int:expense_id>', methods=['DELETE'])
@login_required
@require_permission('expense:delete')
def delete_expense(expense_id):
    expense = db.execute_one('SELECT voucher_id FROM expense WHERE id = %s', (expense_id,))
    if expense and expense['voucher_id']:
        return jsonify({'code': 400, 'message': '该费用记录已关联凭证，无法删除'}), 400
    
    db.execute_query('DELETE FROM expense WHERE id = %s', (expense_id,))
    return jsonify({'code': 200, 'message': '删除成功'})

@expense_bp.route('/statistics/pending', methods=['GET'])
@login_required
def get_pending_expense_statistics():
    """获取待报销费用统计（按员工汇总）"""
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    result = db.execute_query(
        '''SELECT
             emp.employee_name,
             emp.id as employee_id,
             SUM(e.expense_amount) as total_amount,
             COUNT(e.id) as expense_count
           FROM expense e
           LEFT JOIN employee emp ON e.employee_id = emp.id
           LEFT JOIN user u ON emp.employee_name = u.real_name
           WHERE e.voucher_id IS NULL AND u.company_id = %s
           GROUP BY e.employee_id, emp.employee_name, emp.id
           ORDER BY total_amount DESC''',
        (company_id,)
    )
    return jsonify({'code': 200, 'data': result})

@expense_bp.route('/batch-create-voucher', methods=['POST'])
@login_required
@require_permission('expense:create_voucher')
def batch_create_voucher_for_expenses():
    """批量生成费用报销凭证"""
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    data = request.json
    expense_ids = data.get('expense_ids', [])
    voucher_date = data.get('voucher_date')

    if not expense_ids or not voucher_date:
        return jsonify({'code': 400, 'message': '费用ID列表和凭证日期不能为空'}), 400

    # 获取所有费用记录（限制在当前企业内）
    placeholders = ','.join(['%s'] * len(expense_ids))
    expenses = db.execute_query(
        f'''SELECT e.*, et.subject_id, emp.employee_name
           FROM expense e
           LEFT JOIN expense_type et ON e.expense_type_id = et.id
           LEFT JOIN employee emp ON e.employee_id = emp.id
           LEFT JOIN user u ON emp.employee_name = u.real_name
           WHERE e.id IN ({placeholders}) AND e.voucher_id IS NULL AND u.company_id = %s''',
        tuple(expense_ids + [company_id])
    )

    if not expenses:
        return jsonify({'code': 400, 'message': '没有可报销的费用记录'}), 400

    # 按费用类型分组汇总
    expense_by_type = {}
    total_amount = 0
    for expense in expenses:
        subject_id = expense['subject_id']
        if subject_id not in expense_by_type:
            expense_by_type[subject_id] = {
                'subject_id': subject_id,
                'amount': 0,
                'expenses': []
            }
        expense_by_type[subject_id]['amount'] += float(expense['expense_amount'])
        expense_by_type[subject_id]['expenses'].append(expense)
        total_amount += float(expense['expense_amount'])

    # 生成凭证编号
    today = datetime.now().strftime('%Y%m%d')
    voucher_no = f'PZ{today}{datetime.now().strftime("%H%M%S")}'

    # 检查凭证编号是否已存在
    existing = db.execute_one('SELECT id FROM voucher WHERE voucher_no = %s', (voucher_no,))
    if existing:
        voucher_no = f'PZ{today}{datetime.now().strftime("%H%M%S%f")}'

    user_id = request.current_user.get('user_id')

    # 创建凭证
    employee_names = ', '.join(set([e['employee_name'] for e in expenses]))
    voucher_id = db.execute_query(
        '''INSERT INTO voucher (voucher_no, voucher_date, summary, created_by)
           VALUES (%s, %s, %s, %s)''',
        (voucher_no, voucher_date, f'员工费用报销（{employee_names}）', user_id)
    )

    # 创建凭证分录
    # 借方：费用科目（按类型汇总）
    sort_order = 0
    for subject_id, type_data in expense_by_type.items():
        db.execute_query(
            '''INSERT INTO voucher_entry (voucher_id, subject_id, debit_amount, credit_amount, summary, sort_order)
               VALUES (%s, %s, %s, %s, %s, %s)''',
            (voucher_id, subject_id, type_data['amount'], 0, '费用报销', sort_order)
        )
        sort_order += 1

    # 贷方：库存现金或银行存款
    cash_subject = db.execute_one('SELECT id FROM account_subject WHERE subject_code = %s LIMIT 1', ('1001',))
    if cash_subject:
        db.execute_query(
            '''INSERT INTO voucher_entry (voucher_id, subject_id, debit_amount, credit_amount, summary, sort_order)
               VALUES (%s, %s, %s, %s, %s, %s)''',
            (voucher_id, cash_subject['id'], 0, total_amount, '费用报销', sort_order)
        )

    # 更新所有费用记录的凭证ID
    db.execute_query(
        f'UPDATE expense SET voucher_id = %s WHERE id IN ({placeholders})',
        (voucher_id, *expense_ids)
    )

    return jsonify({'code': 200, 'message': '批量报销凭证生成成功', 'data': {'voucher_id': voucher_id}})

@expense_bp.route('/<int:expense_id>/create-voucher', methods=['POST'])
@login_required
@require_permission('expense:create_voucher')
def create_voucher_for_expense(expense_id):
    """为单个费用记录生成报销凭证"""
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    expense = db.execute_one(
        '''SELECT e.*, et.subject_id, emp.employee_name
           FROM expense e
           LEFT JOIN expense_type et ON e.expense_type_id = et.id
           LEFT JOIN employee emp ON e.employee_id = emp.id
           LEFT JOIN user u ON emp.employee_name = u.real_name
           WHERE e.id = %s AND u.company_id = %s''',
        (expense_id, company_id)
    )
    if not expense:
        return jsonify({'code': 404, 'message': '费用记录不存在'}), 404

    if expense['voucher_id']:
        return jsonify({'code': 400, 'message': '该费用记录已生成凭证'}), 400

    if not expense['subject_id']:
        return jsonify({'code': 400, 'message': '费用类型未关联会计科目，无法生成凭证'}), 400

    # 获取凭证日期（从前端传入或使用费用日期）
    data = request.json
    voucher_date = data.get('voucher_date', expense['expense_date'])

    # 生成凭证编号
    today = datetime.now().strftime('%Y%m%d')
    voucher_no = f'PZ{today}{expense_id:04d}'

    # 检查凭证编号是否已存在
    existing = db.execute_one('SELECT id FROM voucher WHERE voucher_no = %s', (voucher_no,))
    if existing:
        voucher_no = f'PZ{today}{expense_id:04d}-{datetime.now().strftime("%H%M%S")}'

    user_id = request.current_user.get('user_id')

    # 创建凭证
    voucher_id = db.execute_query(
        '''INSERT INTO voucher (voucher_no, voucher_date, summary, created_by)
           VALUES (%s, %s, %s, %s)''',
        (voucher_no, voucher_date, f'员工{expense["employee_name"]}费用报销', user_id)
    )

    # 获取银行存款科目（假设科目编码为1002）
    bank_subject = db.execute_one('SELECT id FROM account_subject WHERE subject_code = %s LIMIT 1', ('1002',))
    if not bank_subject:
        return jsonify({'code': 400, 'message': '未找到银行存款科目（1002），请先配置会计科目'}), 400

    # 创建凭证分录
    # 借方：费用科目
    db.execute_query(
        '''INSERT INTO voucher_entry (voucher_id, subject_id, debit_amount, credit_amount, summary, sort_order)
           VALUES (%s, %s, %s, %s, %s, %s)''',
        (voucher_id, expense['subject_id'], expense['expense_amount'], 0, f'{expense["employee_name"]}费用报销', 0)
    )

    # 贷方：银行存款
    db.execute_query(
        '''INSERT INTO voucher_entry (voucher_id, subject_id, debit_amount, credit_amount, summary, sort_order)
           VALUES (%s, %s, %s, %s, %s, %s)''',
        (voucher_id, bank_subject['id'], 0, expense['expense_amount'], f'{expense["employee_name"]}费用报销', 1)
    )

    # 更新费用记录的凭证ID
    db.execute_query('UPDATE expense SET voucher_id = %s WHERE id = %s', (voucher_id, expense_id))

    return jsonify({'code': 200, 'message': '报销凭证生成成功', 'data': {'voucher_id': voucher_id}})


@expense_bp.route('/my', methods=['GET'])
@login_required
@require_permission('expense:create')
def get_my_expenses():
    """获取当前用户的费用申请记录"""
    user_id = request.current_user.get('user_id')

    # 先获取用户的真实姓名
    user = db.execute_one('SELECT real_name, company_id FROM user WHERE id = %s', (user_id,))
    if not user:
        return jsonify({'code': 200, 'data': []})

    # 通过真实姓名查找员工记录
    employee = db.execute_one('SELECT id FROM employee WHERE employee_name = %s', (user['real_name'],))
    if not employee:
        return jsonify({'code': 200, 'data': []})

    # 查询费用记录（只返回前端需要的字段）
    expenses = db.execute_query(
        '''SELECT e.id, e.employee_id, e.expense_type_id, e.expense_amount,
                  e.expense_date, e.remark, e.voucher_id, e.created_by,
                  et.expense_type_name,
           CASE WHEN e.voucher_id IS NULL THEN 'pending' ELSE 'approved' END as status
           FROM expense e
           LEFT JOIN expense_type et ON e.expense_type_id = et.id
           WHERE e.employee_id = %s
           ORDER BY e.expense_date DESC, e.id DESC''',
        (employee['id'],)
    )

    # 转换数据格式，确保前端能正确解析
    formatted_expenses = []
    for expense in expenses:
        formatted_expense = {
            'id': expense['id'],
            'expense_amount': float(expense['expense_amount']) if expense['expense_amount'] else 0,
            'expense_date': str(expense['expense_date']),
            'remark': expense['remark'] or '',
            'voucher_id': expense['voucher_id'],
            'expense_type_name': expense['expense_type_name'] or '',
            'status': expense['status']
        }
        formatted_expenses.append(formatted_expense)

    return jsonify({'code': 200, 'data': formatted_expenses})


@expense_bp.route('/<int:expense_id>/cancel', methods=['PUT'])
@login_required
@require_permission('expense:create')
def cancel_expense_application(expense_id):
    """撤销费用申请（直接删除费用记录）"""
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    user_id = request.current_user.get('user_id')

    # 查找当前用户对应的员工记录（通过企业关联）
    employee = db.execute_one(
        '''SELECT e.id FROM employee e
           JOIN user u ON e.employee_name = u.real_name
           WHERE u.id = %s AND u.company_id = %s''',
        (user_id, company_id)
    )

    if not employee:
        return jsonify({'code': 403, 'message': '您还不是企业员工'}), 403

    # 检查申请是否存在且属于当前用户和当前企业
    expense = db.execute_one(
        '''SELECT e.id, e.voucher_id FROM expense e
           JOIN employee emp ON e.employee_id = emp.id
           JOIN user u ON emp.employee_name = u.real_name
           WHERE e.id = %s AND e.employee_id = %s AND u.company_id = %s''',
        (expense_id, employee['id'], company_id)
    )

    if not expense:
        return jsonify({'code': 404, 'message': '申请不存在'}), 404

    if expense['voucher_id']:
        return jsonify({'code': 400, 'message': '该申请已生成凭证，无法撤销'}), 400

    # 删除费用记录
    db.execute_query('DELETE FROM expense WHERE id = %s', (expense_id,))

    return jsonify({'code': 200, 'message': '申请已撤销'})
