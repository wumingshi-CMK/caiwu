from flask import Blueprint, request, jsonify
from db import db
from utils import login_required, get_current_company_id, require_company_admin, require_permission
from werkzeug.security import generate_password_hash

employee_bp = Blueprint('employee', __name__)

@employee_bp.route('/list', methods=['GET'])
@login_required
@require_permission('employee:view')
def get_employees():
    """获取当前企业的员工列表"""
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入任何企业'}), 403

    employees = db.execute_query(
        '''SELECT e.id as employee_id, e.user_id, e.employee_name, e.department, e.position,
                  e.contact_phone, e.created_at, e.updated_at, e.company_id,
                  u.username, u.email, u.status,
                  GROUP_CONCAT(DISTINCT r.role_name) as role_names,
                  GROUP_CONCAT(DISTINCT r.id) as role_ids,
                  GROUP_CONCAT(DISTINCT r.role_code) as role_codes
           FROM employee e
           LEFT JOIN user u ON e.user_id = u.id
           LEFT JOIN user_role ur ON u.id = ur.user_id AND ur.company_id = e.company_id
           LEFT JOIN role r ON ur.role_id = r.id
           WHERE e.company_id = %s
           GROUP BY e.id, e.user_id, e.employee_name, e.department, e.position, e.contact_phone,
                    e.created_at, e.updated_at, e.company_id, u.username, u.email, u.status
           ORDER BY e.id ASC''',
        (company_id,)
    )

    # 格式化角色信息
    for emp in employees:
        if emp['role_ids']:
            emp['roles'] = []
            role_ids = emp['role_ids'].split(',') if emp['role_ids'] else []
            role_names = emp['role_names'].split(',') if emp['role_names'] else []
            role_codes = emp['role_codes'].split(',') if emp['role_codes'] else []
            for i, rid in enumerate(role_ids):
                emp['roles'].append({
                    'id': int(rid),
                    'role_name': role_names[i] if i < len(role_names) else '',
                    'role_code': role_codes[i] if i < len(role_codes) else ''
                })
        else:
            emp['roles'] = []

        # 清理临时字段
        emp.pop('role_ids', None)
        emp.pop('role_names', None)
        emp.pop('role_codes', None)

    return jsonify({'code': 200, 'data': employees})

@employee_bp.route('/<int:employee_id>', methods=['GET'])
@login_required
@require_permission('employee:view')
def get_employee(employee_id):
    """获取员工详情"""
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入任何企业'}), 403

    employee = db.execute_one(
        'SELECT * FROM employee WHERE id = %s AND company_id = %s',
        (employee_id, company_id)
    )
    if not employee:
        return jsonify({'code': 404, 'message': '员工不存在'}), 404
    return jsonify({'code': 200, 'data': employee})

@employee_bp.route('', methods=['POST'])
@login_required
@require_permission('employee:create')
def create_employee():
    """创建员工并创建系统用户（需要企业管理员权限）"""
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入任何企业'}), 403

    data = request.json
    employee_name = data.get('employee_name')
    username = data.get('username')
    email = data.get('email')

    if not employee_name:
        return jsonify({'code': 400, 'message': '员工姓名不能为空'}), 400

    if not username:
        return jsonify({'code': 400, 'message': '用户名不能为空'}), 400

    if not email:
        return jsonify({'code': 400, 'message': '邮箱不能为空'}), 400

    try:
        db.execute_query('START TRANSACTION')

        # 检查用户名是否已存在
        existing_user = db.execute_one('SELECT id FROM user WHERE username = %s', (username,))
        if existing_user:
            return jsonify({'code': 400, 'message': '用户名已存在'}), 400

        # 检查邮箱是否已存在
        existing_email = db.execute_one('SELECT id FROM user WHERE email = %s', (email,))
        if existing_email:
            return jsonify({'code': 400, 'message': '邮箱已存在'}), 400

        # 创建系统用户
        password = generate_password_hash('123456')  # 默认密码123456
        user_id = db.execute_query(
            '''INSERT INTO user (username, password, real_name, email, company_id, status)
               VALUES (%s, %s, %s, %s, %s, %s)''',
            (username, password, employee_name, email, company_id, 1)
        )

        # 创建员工记录
        db.execute_query(
            '''INSERT INTO employee (user_id, employee_name, department, position, contact_phone, company_id)
               VALUES (%s, %s, %s, %s, %s, %s)''',
            (user_id, employee_name, data.get('department'), data.get('position'),
             data.get('contact_phone'), company_id)
        )

        db.execute_query('COMMIT')
        return jsonify({'code': 200, 'message': '创建成功，默认密码为123456'})

    except Exception as e:
        db.execute_query('ROLLBACK')
        return jsonify({'code': 500, 'message': f'创建失败：{str(e)}'}), 500

@employee_bp.route('/<int:employee_id>', methods=['PUT'])
@login_required
@require_permission('employee:update')
def update_employee(employee_id):
    """更新员工信息"""
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入任何企业'}), 403

    data = request.json
    employee_name = data.get('employee_name')
    email = data.get('email')

    if not employee_name:
        return jsonify({'code': 400, 'message': '员工姓名不能为空'}), 400

    # 检查员工是否属于当前企业
    employee = db.execute_one(
        '''SELECT e.id, e.user_id, e.employee_name, e.department, e.position, e.contact_phone, e.company_id,
                  u.username, u.email
           FROM employee e
           LEFT JOIN user u ON e.user_id = u.id
           WHERE e.id = %s AND e.company_id = %s''',
        (employee_id, company_id)
    )
    if not employee:
        return jsonify({'code': 404, 'message': '员工不存在'}), 404

    try:
        db.execute_query('START TRANSACTION')

        # 更新员工信息
        db.execute_query(
            '''UPDATE employee SET employee_name = %s, department = %s,
               position = %s, contact_phone = %s WHERE id = %s AND company_id = %s''',
            (employee_name, data.get('department'), data.get('position'),
             data.get('contact_phone'), employee_id, company_id)
        )

        # 更新用户信息
        if employee['user_id'] and email:
            db.execute_query(
                'UPDATE user SET real_name = %s, email = %s WHERE id = %s',
                (employee_name, email, employee['user_id'])
            )

        db.execute_query('COMMIT')
        return jsonify({'code': 200, 'message': '更新成功'})

    except Exception as e:
        db.execute_query('ROLLBACK')
        return jsonify({'code': 500, 'message': f'更新失败：{str(e)}'}), 500

@employee_bp.route('/<int:employee_id>', methods=['DELETE'])
@login_required
@require_permission('employee:delete')
def delete_employee(employee_id):
    """删除员工"""
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入任何企业'}), 403

    # 检查员工是否属于当前企业
    employee = db.execute_one(
        'SELECT id FROM employee WHERE id = %s AND company_id = %s',
        (employee_id, company_id)
    )
    if not employee:
        return jsonify({'code': 404, 'message': '员工不存在'}), 404

    expense = db.execute_one(
        'SELECT id FROM expense WHERE employee_id = %s AND company_id = %s LIMIT 1',
        (employee_id, company_id)
    )
    if expense:
        return jsonify({'code': 400, 'message': '该员工存在费用记录，无法删除'}), 400

    db.execute_query('DELETE FROM employee WHERE id = %s AND company_id = %s', (employee_id, company_id))
    return jsonify({'code': 200, 'message': '删除成功'})

@employee_bp.route('/<int:employee_id>/roles', methods=['GET'])
@login_required
@require_permission('employee:view')
def get_employee_roles(employee_id):
    """获取员工的角色列表"""
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    # 检查员工是否属于当前企业
    employee = db.execute_one(
        'SELECT id, employee_name FROM employee WHERE id = %s AND company_id = %s',
        (employee_id, company_id)
    )
    if not employee:
        return jsonify({'code': 404, 'message': '员工不存在'}), 404

    # 获取员工当前的角色
    roles = db.execute_query(
        '''SELECT r.id, r.role_name, r.role_code
           FROM user_role ur
           JOIN role r ON ur.role_id = r.id
           WHERE ur.user_id = %s AND ur.company_id = %s''',
        (employee_id, company_id)
    )

    return jsonify({
        'code': 200,
        'data': {
            'employee_id': employee_id,
            'employee_name': employee['employee_name'],
            'roles': roles
        }
    })

@employee_bp.route('/<int:employee_id>/roles', methods=['POST'])
@login_required
@require_permission('employee:manage_roles')
def assign_employee_roles(employee_id):
    """为员工分配角色"""
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    # 检查员工是否属于当前企业
    employee = db.execute_one(
        'SELECT id, employee_name FROM employee WHERE id = %s AND company_id = %s',
        (employee_id, company_id)
    )
    if not employee:
        return jsonify({'code': 404, 'message': '员工不存在'}), 404

    data = request.json
    role_ids = data.get('role_ids', [])

    if not isinstance(role_ids, list):
        return jsonify({'code': 400, 'message': 'role_ids必须是数组'}), 400

    try:
        db.execute_query('START TRANSACTION')

        # 删除员工现有的角色分配
        db.execute_query(
            'DELETE FROM user_role WHERE user_id = %s AND company_id = %s',
            (employee_id, company_id)
        )

        # 分配新的角色
        if role_ids:
            for role_id in role_ids:
                # 验证角色是否存在
                role = db.execute_one(
                    'SELECT id, role_name FROM role WHERE id = %s',
                    (role_id,)
                )
                if role:
                    # 插入角色分配
                    db.execute_query(
                        'INSERT INTO user_role (user_id, role_id, company_id) VALUES (%s, %s, %s)',
                        (employee_id, role_id, company_id)
                    )

        db.execute_query('COMMIT')

        # 获取更新后的角色列表
        updated_roles = db.execute_query(
            '''SELECT r.id, r.role_name, r.role_code
               FROM user_role ur
               JOIN role r ON ur.role_id = r.id
               WHERE ur.user_id = %s AND ur.company_id = %s''',
            (employee_id, company_id)
        )

        return jsonify({
            'code': 200,
            'message': '角色分配成功',
            'data': {
                'employee_id': employee_id,
                'employee_name': employee['employee_name'],
                'roles': updated_roles
            }
        })

    except Exception as e:
        db.execute_query('ROLLBACK')
        return jsonify({'code': 500, 'message': f'角色分配失败：{str(e)}'}), 500

@employee_bp.route('/roles/available', methods=['GET'])
@login_required
@require_permission('employee:view')
def get_available_roles():
    """获取当前企业可用的角色列表"""
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    roles = db.execute_query(
        'SELECT id, role_name, role_code, description FROM role WHERE status = 1 ORDER BY id'
    )

    return jsonify({'code': 200, 'data': roles})

