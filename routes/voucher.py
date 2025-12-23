from flask import Blueprint, request, jsonify
from db import db
from utils import login_required, get_current_company_id, require_permission
from datetime import datetime

voucher_bp = Blueprint('voucher', __name__)

@voucher_bp.route('/list', methods=['GET'])
@login_required
@require_permission('voucher:view')
def get_vouchers():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    voucher_no = request.args.get('voucher_no')
    summary_keyword = request.args.get('summary_keyword')
    related_type = request.args.get('related_type')  # supplier, customer, employee, tax, company
    related_id = request.args.get('related_id')  # 关联对象的ID

    # 获取当前用户的企业ID
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    # 获取企业信息
    company_info = db.execute_one('SELECT company_name FROM company_info WHERE id = %s', (company_id,))
    my_company_name = company_info['company_name'] if company_info else '本公司'

    # 关联查询凭证，获取关联的供应商/客户信息
    sql = '''SELECT
                v.*,
                COALESCE(
                    (SELECT CONCAT('供应商：', s.supplier_name)
                     FROM purchase p
                     LEFT JOIN supplier s ON p.supplier_id = s.id
                     WHERE p.voucher_id = v.id
                     LIMIT 1),
                    (SELECT CONCAT('客户：', c.customer_name)
                     FROM sale sa
                     LEFT JOIN customer c ON sa.customer_id = c.id
                     WHERE sa.voucher_id = v.id
                     LIMIT 1),
                    (SELECT CONCAT('员工：', emp.employee_name)
                     FROM expense e
                     LEFT JOIN employee emp ON e.employee_id = emp.id
                     WHERE e.voucher_id = v.id
                     LIMIT 1),
                    (SELECT CONCAT('税种：', tt.tax_name)
                     FROM tax_accrual ta
                     LEFT JOIN tax_type tt ON ta.tax_type_id = tt.id
                     WHERE ta.voucher_id = v.id
                     LIMIT 1),
                    %s
                ) as related_company
             FROM voucher v
             WHERE v.company_id = %s'''
    params = [my_company_name, company_id]
    
    if start_date:
        sql += ' AND v.voucher_date >= %s'
        params.append(start_date)
    if end_date:
        sql += ' AND v.voucher_date <= %s'
        params.append(end_date)
    if voucher_no:
        sql += ' AND v.voucher_no LIKE %s'
        params.append(f'%{voucher_no}%')
    if summary_keyword:
        sql += ' AND v.summary LIKE %s'
        params.append(f'%{summary_keyword}%')
    
    # 根据关联类型和ID筛选
    if related_type and related_id:
        if related_type == 'supplier':
            sql += ''' AND EXISTS (
                SELECT 1 FROM purchase p 
                WHERE p.voucher_id = v.id AND p.supplier_id = %s
            )'''
            params.append(int(related_id))
        elif related_type == 'customer':
            sql += ''' AND EXISTS (
                SELECT 1 FROM sale sa 
                WHERE sa.voucher_id = v.id AND sa.customer_id = %s
            )'''
            params.append(int(related_id))
        elif related_type == 'employee':
            sql += ''' AND EXISTS (
                SELECT 1 FROM expense e 
                WHERE e.voucher_id = v.id AND e.employee_id = %s
            )'''
            params.append(int(related_id))
        elif related_type == 'tax':
            sql += ''' AND EXISTS (
                SELECT 1 FROM tax_accrual ta 
                WHERE ta.voucher_id = v.id AND ta.tax_type_id = %s
            )'''
            params.append(int(related_id))
        elif related_type == 'company':
            # 筛选本公司（没有关联供应商/客户/员工/税种的凭证）
            sql += ''' AND NOT EXISTS (
                SELECT 1 FROM purchase p WHERE p.voucher_id = v.id
            ) AND NOT EXISTS (
                SELECT 1 FROM sale sa WHERE sa.voucher_id = v.id
            ) AND NOT EXISTS (
                SELECT 1 FROM expense e WHERE e.voucher_id = v.id
            ) AND NOT EXISTS (
                SELECT 1 FROM tax_accrual ta WHERE ta.voucher_id = v.id
            )'''
    elif related_type:
        # 只指定了类型，没有指定ID
        if related_type == 'supplier':
            sql += ''' AND EXISTS (
                SELECT 1 FROM purchase p WHERE p.voucher_id = v.id
            )'''
        elif related_type == 'customer':
            sql += ''' AND EXISTS (
                SELECT 1 FROM sale sa WHERE sa.voucher_id = v.id
            )'''
        elif related_type == 'employee':
            sql += ''' AND EXISTS (
                SELECT 1 FROM expense e WHERE e.voucher_id = v.id
            )'''
        elif related_type == 'tax':
            sql += ''' AND EXISTS (
                SELECT 1 FROM tax_accrual ta WHERE ta.voucher_id = v.id
            )'''
        elif related_type == 'company':
            sql += ''' AND NOT EXISTS (
                SELECT 1 FROM purchase p WHERE p.voucher_id = v.id
            ) AND NOT EXISTS (
                SELECT 1 FROM sale sa WHERE sa.voucher_id = v.id
            ) AND NOT EXISTS (
                SELECT 1 FROM expense e WHERE e.voucher_id = v.id
            ) AND NOT EXISTS (
                SELECT 1 FROM tax_accrual ta WHERE ta.voucher_id = v.id
            )'''
    
    sql += ' ORDER BY v.voucher_date DESC, v.id DESC'
    vouchers = db.execute_query(sql, tuple(params) if params else None)
    
    return jsonify({'code': 200, 'data': vouchers})

@voucher_bp.route('/<int:voucher_id>', methods=['GET'])
@login_required
@require_permission('voucher:view')
def get_voucher(voucher_id):
    """获取凭证详情"""
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    # 获取企业信息
    company_info = db.execute_one('SELECT company_name FROM company_info WHERE id = %s', (company_id,))
    my_company_name = company_info['company_name'] if company_info else '本公司'

    # 检查凭证是否属于当前企业
    voucher = db.execute_one('SELECT id FROM voucher WHERE id = %s AND company_id = %s', (voucher_id, company_id))
    if not voucher:
        return jsonify({'code': 404, 'message': '凭证不存在'}), 404

    # 关联查询凭证，获取关联的供应商/客户信息
    voucher_detail = db.execute_one(
        '''SELECT
                v.*,
                COALESCE(
                    (SELECT CONCAT('供应商：', s.supplier_name)
                     FROM purchase p
                     LEFT JOIN supplier s ON p.supplier_id = s.id
                     WHERE p.voucher_id = v.id
                     LIMIT 1),
                    (SELECT CONCAT('客户：', c.customer_name)
                     FROM sale sa
                     LEFT JOIN customer c ON sa.customer_id = c.id
                     WHERE sa.voucher_id = v.id
                     LIMIT 1),
                    (SELECT CONCAT('员工：', emp.employee_name)
                     FROM expense e
                     LEFT JOIN employee emp ON e.employee_id = emp.id
                     WHERE e.voucher_id = v.id
                     LIMIT 1),
                    (SELECT CONCAT('税种：', tt.tax_name)
                     FROM tax_accrual ta
                     LEFT JOIN tax_type tt ON ta.tax_type_id = tt.id
                     WHERE ta.voucher_id = v.id
                     LIMIT 1),
                    %s
                ) as related_company
             FROM voucher v
             WHERE v.id = %s AND v.company_id = %s''',
        (my_company_name, voucher_id, company_id)
    )

    entries = db.execute_query(
        'SELECT * FROM voucher_entry WHERE voucher_id = %s AND company_id = %s ORDER BY sort_order',
        (voucher_id, company_id)
    )
    voucher_detail['entries'] = entries

    return jsonify({'code': 200, 'data': voucher_detail})

@voucher_bp.route('', methods=['POST'])
@login_required
@require_permission('voucher:create')
def create_voucher():
    try:
        data = request.json
        voucher_no = data.get('voucher_no')
        voucher_date = data.get('voucher_date')
        summary = data.get('summary')
        entries = data.get('entries', [])
        
        if not voucher_no or not voucher_date or not entries:
            return jsonify({'code': 400, 'message': '凭证编号、日期和分录不能为空'}), 400
        
        existing = db.execute_one('SELECT id FROM voucher WHERE voucher_no = %s AND company_id = %s', (voucher_no, company_id))
        if existing:
            return jsonify({'code': 400, 'message': '凭证编号已存在'}), 400
        
        # 处理分录：如果一行同时有借方和贷方，需要拆分成两行
        processed_entries = []
        for entry in entries:
            if not entry.get('subject_id'):
                return jsonify({'code': 400, 'message': '分录中会计科目不能为空'}), 400
            
            debit_amount = float(entry.get('debit_amount', 0))
            credit_amount = float(entry.get('credit_amount', 0))
            
            # 如果同时有借方和贷方，拆分成两行分录
            if debit_amount > 0 and credit_amount > 0:
                # 借方分录
                processed_entries.append({
                    'subject_id': entry['subject_id'],
                    'debit_amount': debit_amount,
                    'credit_amount': 0,
                    'summary': entry.get('summary', '')
                })
                # 贷方分录（使用同一个科目）
                processed_entries.append({
                    'subject_id': entry['subject_id'],
                    'debit_amount': 0,
                    'credit_amount': credit_amount,
                    'summary': entry.get('summary', '')
                })
            elif debit_amount > 0:
                processed_entries.append({
                    'subject_id': entry['subject_id'],
                    'debit_amount': debit_amount,
                    'credit_amount': 0,
                    'summary': entry.get('summary', '')
                })
            elif credit_amount > 0:
                processed_entries.append({
                    'subject_id': entry['subject_id'],
                    'debit_amount': 0,
                    'credit_amount': credit_amount,
                    'summary': entry.get('summary', '')
                })
        
        total_debit = sum(float(e.get('debit_amount', 0)) for e in processed_entries)
        total_credit = sum(float(e.get('credit_amount', 0)) for e in processed_entries)
        
        if abs(total_debit - total_credit) > 0.01:
            return jsonify({'code': 400, 'message': '借贷不平衡'}), 400
        
        user_id = request.current_user.get('user_id')
        company_id = get_current_company_id()
        voucher_id = db.execute_query(
            'INSERT INTO voucher (voucher_no, voucher_date, summary, created_by, company_id) VALUES (%s, %s, %s, %s, %s)',
            (voucher_no, voucher_date, summary, user_id, company_id)
        )

        for idx, entry in enumerate(processed_entries):
            db.execute_query(
                '''INSERT INTO voucher_entry
                   (voucher_id, subject_id, debit_amount, credit_amount, summary, sort_order, company_id)
                   VALUES (%s, %s, %s, %s, %s, %s, %s)''',
                (voucher_id, entry['subject_id'], entry.get('debit_amount', 0),
                 entry.get('credit_amount', 0), entry.get('summary', ''), idx, company_id)
            )
        
        return jsonify({'code': 200, 'message': '创建成功', 'data': {'id': voucher_id}})
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'code': 500, 'message': f'服务器内部错误: {str(e)}'}), 500

@voucher_bp.route('/<int:voucher_id>', methods=['PUT'])
@login_required
@require_permission('voucher:update')
def update_voucher(voucher_id):
    try:
        data = request.json
        voucher_date = data.get('voucher_date')
        summary = data.get('summary')
        entries = data.get('entries', [])
        
        if not voucher_date or not entries:
            return jsonify({'code': 400, 'message': '凭证日期和分录不能为空'}), 400
        
        # 处理分录：如果一行同时有借方和贷方，需要拆分成两行
        processed_entries = []
        for entry in entries:
            if not entry.get('subject_id'):
                return jsonify({'code': 400, 'message': '分录中会计科目不能为空'}), 400
            
            debit_amount = float(entry.get('debit_amount', 0))
            credit_amount = float(entry.get('credit_amount', 0))
            
            # 如果同时有借方和贷方，拆分成两行分录
            if debit_amount > 0 and credit_amount > 0:
                # 借方分录
                processed_entries.append({
                    'subject_id': entry['subject_id'],
                    'debit_amount': debit_amount,
                    'credit_amount': 0,
                    'summary': entry.get('summary', '')
                })
                # 贷方分录（使用同一个科目）
                processed_entries.append({
                    'subject_id': entry['subject_id'],
                    'debit_amount': 0,
                    'credit_amount': credit_amount,
                    'summary': entry.get('summary', '')
                })
            elif debit_amount > 0:
                processed_entries.append({
                    'subject_id': entry['subject_id'],
                    'debit_amount': debit_amount,
                    'credit_amount': 0,
                    'summary': entry.get('summary', '')
                })
            elif credit_amount > 0:
                processed_entries.append({
                    'subject_id': entry['subject_id'],
                    'debit_amount': 0,
                    'credit_amount': credit_amount,
                    'summary': entry.get('summary', '')
                })
        
        # 检查凭证是否属于当前企业
        company_id = get_current_company_id()
        voucher = db.execute_one('SELECT id FROM voucher WHERE id = %s AND company_id = %s', (voucher_id, company_id))
        if not voucher:
            return jsonify({'code': 404, 'message': '凭证不存在'}), 403

        total_debit = sum(float(e.get('debit_amount', 0)) for e in processed_entries)
        total_credit = sum(float(e.get('credit_amount', 0)) for e in processed_entries)

        if abs(total_debit - total_credit) > 0.01:
            return jsonify({'code': 400, 'message': '借贷不平衡'}), 400

        db.execute_query(
            'UPDATE voucher SET voucher_date = %s, summary = %s WHERE id = %s AND company_id = %s',
            (voucher_date, summary, voucher_id, company_id)
        )

        db.execute_query('DELETE FROM voucher_entry WHERE voucher_id = %s AND company_id = %s', (voucher_id, company_id))

        for idx, entry in enumerate(processed_entries):
            db.execute_query(
                '''INSERT INTO voucher_entry
                   (voucher_id, subject_id, debit_amount, credit_amount, summary, sort_order, company_id)
                   VALUES (%s, %s, %s, %s, %s, %s, %s)''',
                (voucher_id, entry['subject_id'], entry.get('debit_amount', 0),
                 entry.get('credit_amount', 0), entry.get('summary', ''), idx, company_id)
            )
        
        return jsonify({'code': 200, 'message': '更新成功'})
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'code': 500, 'message': f'服务器内部错误: {str(e)}'}), 500

@voucher_bp.route('/<int:voucher_id>', methods=['DELETE'])
@login_required
@require_permission('voucher:delete')
def delete_voucher(voucher_id):
    """删除凭证"""
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    # 检查凭证是否属于当前企业
    voucher = db.execute_one('SELECT id FROM voucher WHERE id = %s AND company_id = %s', (voucher_id, company_id))
    if not voucher:
        return jsonify({'code': 404, 'message': '凭证不存在'}), 403

    db.execute_query('DELETE FROM voucher_entry WHERE voucher_id = %s AND company_id = %s', (voucher_id, company_id))
    db.execute_query('DELETE FROM voucher WHERE id = %s AND company_id = %s', (voucher_id, company_id))
    return jsonify({'code': 200, 'message': '删除成功'})

