from flask import Blueprint, request, jsonify
from db import db
from utils import login_required, get_current_company_id, is_company_admin, generate_token

company_bp = Blueprint('company', __name__)

@company_bp.route('/info', methods=['GET'])
@login_required
def get_company_info():
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入任何企业'}), 403

    info = db.execute_one('SELECT * FROM company_info WHERE id = %s', (company_id,))
    if not info:
        return jsonify({'code': 404, 'message': '企业信息不存在'}), 404
    return jsonify({'code': 200, 'data': info})

@company_bp.route('/init', methods=['POST'])
@login_required
def init_company():
    company_id = get_current_company_id()
    user_id = request.current_user.get('user_id')

    data = request.json
    company_name = data.get('company_name')
    period_type = data.get('period_type', 1)
    period_start_date = data.get('period_start_date')
    period_end_date = data.get('period_end_date')
    default_currency = data.get('default_currency', 'CNY')

    if not company_name or not period_start_date or not period_end_date:
        return jsonify({'code': 400, 'message': '企业名称和会计期间不能为空'}), 400

    if not company_id:
        existing_by_name = db.execute_one('SELECT id FROM company_info WHERE company_name = %s', (company_name,))
        if existing_by_name:
            return jsonify({'code': 400, 'message': '企业名已存在，请使用其它名称或加入该企业'}), 400

        new_company_id = db.execute_query(
            '''INSERT INTO company_info (company_name, admin_user_id, period_type, period_start_date, period_end_date, default_currency)
               VALUES (%s, %s, %s, %s, %s, %s)''',
            (company_name, user_id, period_type, period_start_date, period_end_date, default_currency)
        )
        db.execute_query('UPDATE user SET company_id = %s, is_admin = 1 WHERE id = %s', (new_company_id, user_id))
        admin_role = db.execute_one('SELECT id FROM role WHERE role_code = %s', ('company_admin',))
        if admin_role:
            existing = db.execute_one('SELECT id FROM user_role WHERE user_id = %s AND company_id = %s AND role_id = %s',
                                      (user_id, new_company_id, admin_role['id']))
            if not existing:
                db.execute_query('INSERT INTO user_role (user_id, role_id, company_id) VALUES (%s, %s, %s)',
                                 (user_id, admin_role['id'], new_company_id))
        username = request.current_user.get('username')
        new_token = generate_token(user_id, username, new_company_id, True)

        roles = db.execute_query(
            'SELECT r.id, r.role_name, r.role_code FROM user_role ur JOIN role r ON ur.role_id = r.id WHERE ur.user_id = %s AND ur.company_id = %s',
            (user_id, new_company_id)
        )
        role_ids = [r['id'] for r in roles] if roles else []
        permissions = []
        if role_ids:
            placeholders = ','.join(['%s'] * len(role_ids))
            sql = f'''
            SELECT DISTINCT p.id, p.permission_name, p.permission_code
            FROM role_permission rp
            JOIN permission p ON rp.permission_id = p.id
            WHERE rp.role_id IN ({placeholders})
            '''
            permissions = db.execute_query(sql, tuple(role_ids))

        perm_codes = [p['permission_code'] for p in permissions] if permissions else []

        return jsonify({'code': 200, 'message': '企业创建并初始化成功', 'data': {'company_id': new_company_id, 'token': new_token, 'roles': roles, 'permissions': perm_codes}})

    if not is_company_admin():
        admin_check = db.execute_one(
            '''SELECT 1 FROM user_role ur JOIN role r ON ur.role_id = r.id
               WHERE ur.user_id = %s AND ur.company_id = %s AND r.role_code = %s LIMIT 1''',
            (user_id, company_id, 'company_admin')
        )
        if not admin_check:
            return jsonify({'code': 403, 'message': '需要企业管理员权限'}), 403

    existing = db.execute_one('SELECT id FROM company_info WHERE id = %s', (company_id,))
    if existing:
        return jsonify({'code': 400, 'message': '企业信息已初始化，不可修改'}), 400

    db.execute_query(
        '''UPDATE company_info
           SET company_name = %s, period_type = %s, period_start_date = %s,
               period_end_date = %s, default_currency = %s
           WHERE id = %s''',
        (company_name, period_type, period_start_date, period_end_date, default_currency, company_id)
    )

    return jsonify({'code': 200, 'message': '企业信息初始化成功'})

