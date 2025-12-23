from flask import Blueprint, request, jsonify
from db import db
from utils import login_required

system_bp = Blueprint('system', __name__)

@system_bp.route('/config/list', methods=['GET'])
@login_required
def get_configs():
    configs = db.execute_query('SELECT * FROM system_config ORDER BY id')
    return jsonify({'code': 200, 'data': configs})

@system_bp.route('/config/<string:config_key>', methods=['GET'])
@login_required
def get_config(config_key):
    config = db.execute_one('SELECT * FROM system_config WHERE config_key = %s', (config_key,))
    if not config:
        return jsonify({'code': 404, 'message': '配置不存在'}), 404
    return jsonify({'code': 200, 'data': config})

@system_bp.route('/config', methods=['POST'])
@login_required
def create_config():
    data = request.json
    config_key = data.get('config_key')
    config_value = data.get('config_value')
    config_desc = data.get('config_desc')
    
    if not config_key:
        return jsonify({'code': 400, 'message': '配置键不能为空'}), 400
    
    existing = db.execute_one('SELECT id FROM system_config WHERE config_key = %s', (config_key,))
    if existing:
        return jsonify({'code': 400, 'message': '配置键已存在'}), 400
    
    db.execute_query(
        'INSERT INTO system_config (config_key, config_value, config_desc) VALUES (%s, %s, %s)',
        (config_key, config_value, config_desc)
    )
    
    return jsonify({'code': 200, 'message': '创建成功'})

@system_bp.route('/config/<string:config_key>', methods=['PUT'])
@login_required
def update_config(config_key):
    data = request.json
    config_value = data.get('config_value')
    config_desc = data.get('config_desc')
    
    db.execute_query(
        'UPDATE system_config SET config_value = %s, config_desc = %s WHERE config_key = %s',
        (config_value, config_desc, config_key)
    )
    
    return jsonify({'code': 200, 'message': '更新成功'})

@system_bp.route('/config/<string:config_key>', methods=['DELETE'])
@login_required
def delete_config(config_key):
    db.execute_query('DELETE FROM system_config WHERE config_key = %s', (config_key,))
    return jsonify({'code': 200, 'message': '删除成功'})

