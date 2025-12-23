from flask import Blueprint, request, jsonify
from db import db
from utils import hash_password, verify_password, generate_token, login_required, get_current_company_id, is_company_admin, require_company_admin
from datetime import datetime

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'code': 400, 'message': '用户名和密码不能为空'}), 400

    user = db.execute_one(
        '''SELECT u.*, c.company_name
           FROM user u
           LEFT JOIN company_info c ON u.company_id = c.id
           WHERE u.username = %s AND u.status = 1''',
        (username,)
    )

    if not user or not verify_password(user['password'], password):
        return jsonify({'code': 401, 'message': '用户名或密码错误'}), 401

    token = generate_token(
        user['id'],
        user['username'],
        user['company_id'],
        user['is_admin']
    )

    db.execute_query(
        'UPDATE user SET last_login_at = %s, last_login_ip = %s WHERE id = %s',
        (datetime.now(), request.remote_addr, user['id'])
    )
    roles = []
    permissions = []
    if user['company_id']:
        roles = db.execute_query(
            'SELECT r.id, r.role_name, r.role_code FROM user_role ur JOIN role r ON ur.role_id = r.id WHERE ur.user_id = %s AND ur.company_id = %s',
            (user['id'], user['company_id'])
        )
        role_ids = [r['id'] for r in roles] if roles else []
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

    return jsonify({
        'code': 200,
        'message': '登录成功',
        'data': {
            'token': token,
            'user': {
                'id': user['id'],
                'username': user['username'],
                'real_name': user['real_name'],
                'company_id': user['company_id'],
                'company_name': user['company_name'],
                'is_admin': user['is_admin'],
                'roles': roles,
                'permissions': perm_codes
            }
        }
    })

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    real_name = data.get('real_name')
    email = data.get('email')
    phone = data.get('phone')
    company_name = data.get('company_name')

    if not username or not password:
        return jsonify({'code': 400, 'message': '用户名和密码不能为空'}), 400

    if len(username) < 3 or len(password) < 6:
        return jsonify({'code': 400, 'message': '用户名至少3位，密码至少6位'}), 400

    existing = db.execute_one('SELECT id FROM user WHERE username = %s', (username,))
    if existing:
        return jsonify({'code': 400, 'message': '用户名已存在'}), 400

    try:
        db.execute_query('START TRANSACTION')

        password_hash = hash_password(password)

        if company_name:
            existing_company = db.execute_one('SELECT id FROM company_info WHERE company_name = %s', (company_name,))
            if existing_company:
                db.execute_query('ROLLBACK')
                return jsonify({'code': 400, 'message': '企业名称已存在'}), 400

            company_id = db.execute_query(
                '''INSERT INTO company_info (company_name, admin_user_id, period_type, period_start_date, period_end_date, default_currency)
                   VALUES (%s, NULL, 1, DATE_FORMAT(NOW(), '%Y-01-01'), DATE_FORMAT(NOW(), '%Y-12-31'), 'CNY')''',
                (company_name,)
            )

            user_id = db.execute_query(
                '''INSERT INTO user (username, password, real_name, email, phone, company_id, is_admin)
                   VALUES (%s, %s, %s, %s, %s, %s, 1)''',
                (username, password_hash, real_name, email, phone, company_id)
            )

            db.execute_query(
                'UPDATE company_info SET admin_user_id = %s WHERE id = %s',
                (user_id, company_id)
            )

            admin_role = db.execute_one('SELECT id FROM role WHERE role_code = %s', ('company_admin',))
            if admin_role:
                db.execute_query(
                    'INSERT INTO user_role (user_id, role_id, company_id) VALUES (%s, %s, %s)',
                    (user_id, admin_role['id'], company_id)
                )

            db.execute_query('COMMIT')

            return jsonify({
                'code': 200,
                'message': '注册成功，企业创建成功，您已成为企业管理员',
                'data': {
                    'user_id': user_id,
                    'company_id': company_id,
                    'is_admin': True
                }
            })

        else:
            user_id = db.execute_query(
                '''INSERT INTO user (username, password, real_name, email, phone, company_id, is_admin)
                   VALUES (%s, %s, %s, %s, %s, NULL, 0)''',
                (username, password_hash, real_name, email, phone)
            )

            db.execute_query('COMMIT')

            return jsonify({
                'code': 200,
                'message': '注册成功，请联系企业管理员将您添加到企业',
                'data': {
                    'user_id': user_id,
                    'company_id': None,
                    'is_admin': False
                }
            })

    except Exception as e:
        db.execute_query('ROLLBACK')
        return jsonify({'code': 500, 'message': f'注册失败：{str(e)}'}), 500

@auth_bp.route('/profile', methods=['GET'])
@login_required
def get_profile():
    user_id = request.current_user.get('user_id')
    user = db.execute_one(
        '''SELECT u.id, u.username, u.real_name, u.email, u.phone, u.status,
               u.company_id, u.is_admin, u.created_at, u.last_login_at,
               c.company_name
           FROM user u
           LEFT JOIN company_info c ON u.company_id = c.id
           WHERE u.id = %s''',
        (user_id,)
    )

    if not user:
        return jsonify({'code': 404, 'message': '用户不存在'}), 404

    return jsonify({
        'code': 200,
        'message': '获取成功',
        'data': user
    })

@auth_bp.route('/profile', methods=['PUT'])
@login_required
def update_profile():
    user_id = request.current_user.get('user_id')
    data = request.json
    
    real_name = data.get('real_name')
    email = data.get('email')
    phone = data.get('phone')

    if email and '@' not in email:
        return jsonify({'code': 400, 'message': '邮箱格式不正确'}), 400

    if phone and (not phone.isdigit() or len(phone) != 11):
        return jsonify({'code': 400, 'message': '手机号格式不正确'}), 400

    update_fields = []
    params = []
    
    if real_name is not None:
        update_fields.append('real_name = %s')
        params.append(real_name)
    
    if email is not None:
        update_fields.append('email = %s')
        params.append(email)
    
    if phone is not None:
        update_fields.append('phone = %s')
        params.append(phone)
    
    if not update_fields:
        return jsonify({'code': 400, 'message': '没有要更新的字段'}), 400
    
    params.append(user_id)
    
    sql = f'UPDATE user SET {", ".join(update_fields)} WHERE id = %s'
    db.execute_query(sql, tuple(params))
    
    return jsonify({
        'code': 200,
        'message': '更新成功'
    })

@auth_bp.route('/password', methods=['PUT'])
@login_required
def update_password():
    user_id = request.current_user.get('user_id')
    data = request.json
    
    old_password = data.get('old_password')
    new_password = data.get('new_password')
    
    if not old_password or not new_password:
        return jsonify({'code': 400, 'message': '原密码和新密码不能为空'}), 400
    
    if len(new_password) < 6:
        return jsonify({'code': 400, 'message': '新密码长度不能少于6位'}), 400

    user = db.execute_one('SELECT password FROM user WHERE id = %s', (user_id,))

    if not user or not verify_password(user['password'], old_password):
        return jsonify({'code': 400, 'message': '原密码错误'}), 400

    hashed_password = hash_password(new_password)
    db.execute_query('UPDATE user SET password = %s WHERE id = %s', (hashed_password, user_id))
    
    return jsonify({
        'code': 200,
        'message': '密码修改成功'
    })

