from flask import Blueprint, request, jsonify
from db import db
from utils import login_required, get_current_company_id, require_company_admin

permission_bp = Blueprint('permission', __name__)


@permission_bp.route('/me/permissions', methods=['GET'])
@login_required
def get_my_permissions():
    """返回当前用户的角色和权限列表（按 company_id）"""
    user_id = request.current_user.get('user_id')
    company_id = request.current_user.get('company_id')
    is_admin_flag = request.current_user.get('is_admin', False)
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    # 企业管理员直接返回所有权限
    if is_admin_flag:
        all_permissions = db.execute_query('SELECT permission_name, permission_code FROM permission ORDER BY id')
        return jsonify({
            'code': 200,
            'data': {
                'roles': [{'id': 0, 'role_name': '企业管理员', 'role_code': 'company_admin'}],
                'permissions': all_permissions
            }
        })

    roles = db.execute_query(
        'SELECT r.id, r.role_name, r.role_code FROM user_role ur JOIN role r ON ur.role_id = r.id WHERE ur.user_id = %s AND ur.company_id = %s',
        (user_id, company_id)
    )

    # 收集角色id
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

    return jsonify({'code': 200, 'data': {'roles': roles, 'permissions': permissions}})


@permission_bp.route('/permissions', methods=['GET'])
@login_required
def list_permissions():
    """列出系统所有权限（按公司无差异）"""
    perms = db.execute_query('SELECT id, permission_name, permission_code, description FROM permission ORDER BY id')
    return jsonify({'code': 200, 'data': perms})


@permission_bp.route('/permissions', methods=['POST'])
@login_required
def create_permission():
    """创建权限（需要企业管理员）"""
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    # 仅企业管理员可创建权限
    if not request.current_user.get('is_admin', False):
        return jsonify({'code': 403, 'message': '需要企业管理员权限'}), 403

    data = request.json
    permission_name = data.get('permission_name')
    permission_code = data.get('permission_code')
    description = data.get('description')
    if not permission_name or not permission_code:
        return jsonify({'code': 400, 'message': '权限名称和编码不能为空'}), 400

    existing = db.execute_one('SELECT id FROM permission WHERE permission_code = %s', (permission_code,))
    if existing:
        return jsonify({'code': 400, 'message': '权限编码已存在'}), 400

    pid = db.execute_query('INSERT INTO permission (permission_name, permission_code, description) VALUES (%s, %s, %s)',
                           (permission_name, permission_code, description))
    return jsonify({'code': 200, 'message': '权限创建成功', 'data': {'permission_id': pid}})


@permission_bp.route('/roles', methods=['GET'])
@login_required
def list_roles():
    roles = db.execute_query('SELECT id, role_name, role_code, description FROM role ORDER BY id')
    return jsonify({'code': 200, 'data': roles})


@permission_bp.route('/users/<int:user_id>/roles', methods=['GET'])
@login_required
def get_user_roles(user_id):
    """获取用户的角色列表"""
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    # 只有企业管理员可以查看其他用户的角色
    if not request.current_user.get('is_admin', False):
        # 用户只能查看自己的角色
        if request.current_user.get('user_id') != user_id:
            return jsonify({'code': 403, 'message': '只能查看自己的角色信息'}), 403

    # 检查用户是否属于当前企业
    user = db.execute_one(
        '''SELECT u.id, u.username, u.real_name
           FROM user u
           WHERE u.id = %s AND u.company_id = %s''',
        (user_id, company_id)
    )
    if not user:
        return jsonify({'code': 404, 'message': '用户不存在'}), 404

    # 获取用户当前的角色
    roles = db.execute_query(
        '''SELECT r.id, r.role_name, r.role_code, r.description
           FROM user_role ur
           JOIN role r ON ur.role_id = r.id
           WHERE ur.user_id = %s AND ur.company_id = %s''',
        (user_id, company_id)
    )

    return jsonify({
        'code': 200,
        'data': {
            'user_id': user_id,
            'username': user['username'],
            'real_name': user['real_name'],
            'roles': roles
        }
    })

@permission_bp.route('/users/<int:user_id>/roles', methods=['POST'])
@login_required
def assign_user_roles(user_id):
    """为用户分配角色（需要企业管理员权限）"""
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    # 只有企业管理员可以分配角色
    if not request.current_user.get('is_admin', False):
        return jsonify({'code': 403, 'message': '需要企业管理员权限'}), 403

    # 检查用户是否属于当前企业
    user = db.execute_one(
        '''SELECT u.id, u.username, u.real_name, u.is_admin
           FROM user u
           WHERE u.id = %s AND u.company_id = %s''',
        (user_id, company_id)
    )
    if not user:
        return jsonify({'code': 404, 'message': '用户不存在'}), 404

    data = request.json
    role_ids = data.get('role_ids', [])

    if not isinstance(role_ids, list):
        return jsonify({'code': 400, 'message': 'role_ids必须是数组'}), 400

    try:
        db.execute_query('START TRANSACTION')

        # 删除用户现有的角色分配
        db.execute_query(
            'DELETE FROM user_role WHERE user_id = %s AND company_id = %s',
            (user_id, company_id)
        )

        # 分配新的角色
        if role_ids:
            for role_id in role_ids:
                # 验证角色是否存在
                role = db.execute_one(
                    'SELECT id, role_name, role_code FROM role WHERE id = %s',
                    (role_id,)
                )
                if role:
                    # 插入角色分配
                    db.execute_query(
                        'INSERT INTO user_role (user_id, role_id, company_id) VALUES (%s, %s, %s)',
                        (user_id, role_id, company_id)
                    )

        db.execute_query('COMMIT')

        # 获取更新后的角色列表
        updated_roles = db.execute_query(
            '''SELECT r.id, r.role_name, r.role_code, r.description
               FROM user_role ur
               JOIN role r ON ur.role_id = r.id
               WHERE ur.user_id = %s AND ur.company_id = %s''',
            (user_id, company_id)
        )

        return jsonify({
            'code': 200,
            'message': '角色分配成功',
            'data': {
                'user_id': user_id,
                'username': user['username'],
                'real_name': user['real_name'],
                'roles': updated_roles
            }
        })

    except Exception as e:
        db.execute_query('ROLLBACK')
        return jsonify({'code': 500, 'message': f'角色分配失败：{str(e)}'}), 500

@permission_bp.route('/users', methods=['GET'])
@login_required
def get_company_users():
    """获取当前企业的用户列表"""
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    # 只有企业管理员可以查看用户列表
    if not request.current_user.get('is_admin', False):
        return jsonify({'code': 403, 'message': '需要企业管理员权限'}), 403

    users = db.execute_query(
        '''SELECT u.id, u.username, u.real_name, u.email, u.status, u.created_at,
                  GROUP_CONCAT(r.role_name) as role_names
           FROM user u
           LEFT JOIN user_role ur ON u.id = ur.user_id AND ur.company_id = %s
           LEFT JOIN role r ON ur.role_id = r.id
           WHERE u.company_id = %s
           GROUP BY u.id
           ORDER BY u.created_at DESC''',
        (company_id, company_id)
    )

    # 格式化角色名称
    for user in users:
        if user['role_names']:
            user['role_names'] = user['role_names'].split(',')
        else:
            user['role_names'] = []

    return jsonify({'code': 200, 'data': users})


@permission_bp.route('/roles/<int:role_id>/permissions', methods=['POST'])
@login_required
def assign_permissions_to_role(role_id):
    """为角色分配权限（企业管理员） body: {permission_codes: [..]}"""
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    if not request.current_user.get('is_admin', False):
        return jsonify({'code': 403, 'message': '需要企业管理员权限'}), 403

    data = request.json or {}
    codes = data.get('permission_codes', [])
    if not isinstance(codes, list) or not codes:
        return jsonify({'code': 400, 'message': 'permission_codes 必须是非空数组'}), 400

    # 将 permission_code 转为 id
    placeholders = ','.join(['%s'] * len(codes))
    sql = f'SELECT id, permission_code FROM permission WHERE permission_code IN ({placeholders})'
    found = db.execute_query(sql, tuple(codes))
    found_map = {p['permission_code']: p['id'] for p in found} if found else {}

    inserted = 0
    for code in codes:
        pid = found_map.get(code)
        if not pid:
            continue
        # 插入 role_permission，忽略已存在
        existing = db.execute_one('SELECT id FROM role_permission WHERE role_id = %s AND permission_id = %s', (role_id, pid))
        if not existing:
            db.execute_query('INSERT INTO role_permission (role_id, permission_id) VALUES (%s, %s)', (role_id, pid))
            inserted += 1

    return jsonify({'code': 200, 'message': f'已分配 {inserted} 个权限到角色'})


