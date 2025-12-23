from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from flask import request, jsonify
import jwt
import json
from config import Config
from db import db

def hash_password(password):
    return generate_password_hash(password)

def verify_password(password_hash, password):
    return check_password_hash(password_hash, password)

def generate_token(user_id, username, company_id=None, is_admin=False):
    payload = {
        'user_id': user_id,
        'username': username,
        'company_id': company_id,
        'is_admin': is_admin
    }
    token = jwt.encode(payload, Config.SECRET_KEY, algorithm='HS256')
    if isinstance(token, bytes):
        return token.decode('utf-8')
    return token

def verify_token(token):
    try:
        payload = jwt.decode(token, Config.SECRET_KEY, algorithms=['HS256'])
        return payload
    except:
        return None

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'code': 401, 'message': '未提供认证令牌'}), 401
        
        if token.startswith('Bearer '):
            token = token[7:]
        
        payload = verify_token(token)
        if not payload:
            return jsonify({'code': 401, 'message': '无效的认证令牌'}), 401
        
        request.current_user = payload
        return f(*args, **kwargs)
    return decorated_function

def get_current_user():
    """获取当前登录用户的ID"""
    if hasattr(request, 'current_user'):
        return request.current_user.get('user_id')
    return None

def get_current_company_id():
    """获取当前用户所属企业ID"""
    if hasattr(request, 'current_user'):
        cid = request.current_user.get('company_id')
        if cid:
            return cid
        # 尝试从数据库读取（用于刚刚初始化企业但 token 尚未刷新时）
        user_id = request.current_user.get('user_id')
        if user_id:
            try:
                row = db.execute_one('SELECT company_id FROM user WHERE id = %s', (user_id,))
                if row and row.get('company_id'):
                    # 更新 request.current_user 以便同一请求后续使用
                    request.current_user['company_id'] = row.get('company_id')
                    return row.get('company_id')
            except Exception:
                return None
    return None

def is_company_admin():
    """判断当前用户是否为企业管理员"""
    if hasattr(request, 'current_user'):
        return request.current_user.get('is_admin', False)
    return False

def require_company_admin(f):
    """要求企业管理员权限的装饰器"""
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if not is_company_admin():
            return jsonify({'code': 403, 'message': '需要企业管理员权限'}), 403
        return f(*args, **kwargs)
    return decorated_function


def has_permission(permission_code: str) -> bool:
    """检查当前用户是否具备指定 permission_code（结合 company_id）。

    - 企业管理员（is_admin）自动拥有所有权限。
    - 否则检查 user_role -> role_permission -> permission 的映射。
    """
    if not hasattr(request, 'current_user'):
        return False

    user_id = request.current_user.get('user_id')
    company_id = request.current_user.get('company_id')
    is_admin_flag = request.current_user.get('is_admin', False)

    # 如果 token 中标记为 is_admin，直接返回 True
    if is_admin_flag:
        return True

    # 如果不是企业管理员，检查具体权限
    if not user_id or not company_id:
        return False

    sql = '''
    SELECT 1
    FROM user_role ur
    JOIN role_permission rp ON ur.role_id = rp.role_id
    JOIN permission p ON rp.permission_id = p.id
    WHERE ur.user_id = %s
      AND ur.company_id = %s
      AND p.permission_code = %s
    LIMIT 1
    '''
    res = db.execute_one(sql, (user_id, company_id, permission_code))
    return bool(res)


def require_permission(permission_code: str):
    """装饰器：要求当前用户具备指定 permission_code"""
    def decorator(f):
        @wraps(f)
        @login_required
        def wrapped(*args, **kwargs):
            if has_permission(permission_code):
                return f(*args, **kwargs)
            return jsonify({'code': 403, 'message': '缺少权限'}), 403
        return wrapped
    return decorator

