from flask import Blueprint, request, jsonify
from db import db
from utils import login_required, get_current_company_id, require_permission

account_subject_bp = Blueprint('account_subject', __name__)

@account_subject_bp.route('/list', methods=['GET'])
@login_required
def get_subjects():
    subject_type = request.args.get('subject_type')
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    if subject_type:
        sql = 'SELECT * FROM account_subject WHERE subject_type = %s AND is_enabled = 1 AND company_id = %s ORDER BY subject_code'
        subjects = db.execute_query(sql, (subject_type, company_id))
    else:
        subjects = db.execute_query('SELECT * FROM account_subject WHERE is_enabled = 1 AND company_id = %s ORDER BY subject_code', (company_id,))
    
    return jsonify({'code': 200, 'data': subjects})

@account_subject_bp.route('/tree', methods=['GET'])
@login_required
def get_subject_tree():
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    subjects = db.execute_query('SELECT * FROM account_subject WHERE is_enabled = 1 AND company_id = %s ORDER BY subject_code', (company_id,))
    
    tree = {}
    for subject in subjects:
        if subject['parent_id'] is None:
            subject['children'] = []
            tree[subject['id']] = subject
        else:
            if subject['parent_id'] in tree:
                tree[subject['parent_id']]['children'].append(subject)
    
    return jsonify({'code': 200, 'data': list(tree.values())})

@account_subject_bp.route('/<int:subject_id>', methods=['GET'])
@login_required
def get_subject(subject_id):
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    subject = db.execute_one('SELECT * FROM account_subject WHERE id = %s AND company_id = %s', (subject_id, company_id))
    if not subject:
        return jsonify({'code': 404, 'message': '科目不存在'}), 404
    return jsonify({'code': 200, 'data': subject})

@account_subject_bp.route('', methods=['POST'])
@login_required
@require_permission('account_subject:create')
def create_subject():
    data = request.json
    subject_code = data.get('subject_code')
    subject_name = data.get('subject_name')
    subject_type = data.get('subject_type')
    balance_direction = data.get('balance_direction')
    parent_id = data.get('parent_id')
    
    if not subject_code or not subject_name or not subject_type or not balance_direction:
        return jsonify({'code': 400, 'message': '必填字段不能为空'}), 400
    
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    existing = db.execute_one('SELECT id FROM account_subject WHERE subject_code = %s AND company_id = %s', (subject_code, company_id))
    if existing:
        return jsonify({'code': 400, 'message': '科目编码已存在'}), 400
    
    level = 1 if not parent_id else 2
    db.execute_query(
        '''INSERT INTO account_subject 
           (subject_code, subject_name, subject_type, balance_direction, parent_id, level, company_id)
           VALUES (%s, %s, %s, %s, %s, %s, %s)''',
        (subject_code, subject_name, subject_type, balance_direction, parent_id, level, company_id)
    )
    
    return jsonify({'code': 200, 'message': '创建成功'})

@account_subject_bp.route('/<int:subject_id>', methods=['PUT'])
@login_required
@require_permission('account_subject:update')
def update_subject(subject_id):
    data = request.json
    subject_name = data.get('subject_name')
    subject_type = data.get('subject_type')
    balance_direction = data.get('balance_direction')

    if not subject_name:
        return jsonify({'code': 400, 'message': '科目名称不能为空'}), 400

    # 动态构建更新语句
    update_fields = ['subject_name = %s']
    params = [subject_name]

    if subject_type is not None and subject_type != '':
        update_fields.append('subject_type = %s')
        params.append(subject_type)

    if balance_direction is not None and balance_direction != '':
        update_fields.append('balance_direction = %s')
        params.append(balance_direction)

    params.append(subject_id)

    sql = f"UPDATE account_subject SET {', '.join(update_fields)} WHERE id = %s"
    db.execute_query(sql, params)

    return jsonify({'code': 200, 'message': '更新成功'})

@account_subject_bp.route('/<int:subject_id>', methods=['DELETE'])
@login_required
@require_permission('account_subject:delete')
def delete_subject(subject_id):
    children = db.execute_query('SELECT id FROM account_subject WHERE parent_id = %s', (subject_id,))
    if children:
        return jsonify({'code': 400, 'message': '存在子科目，无法删除'}), 400
    
    db.execute_query('UPDATE account_subject SET is_enabled = 0 WHERE id = %s', (subject_id,))
    return jsonify({'code': 200, 'message': '删除成功'})

