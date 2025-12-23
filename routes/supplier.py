from flask import Blueprint, request, jsonify
from db import db
from utils import login_required, get_current_company_id, require_permission

supplier_bp = Blueprint('supplier', __name__)

@supplier_bp.route('/list', methods=['GET'])
@login_required
@require_permission('supplier:view')
def get_suppliers():
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    suppliers = db.execute_query('SELECT * FROM supplier WHERE company_id = %s ORDER BY id ASC', (company_id,))
    return jsonify({'code': 200, 'data': suppliers})

@supplier_bp.route('/<int:supplier_id>', methods=['GET'])
@login_required
@require_permission('supplier:view')
def get_supplier(supplier_id):
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    supplier = db.execute_one('SELECT * FROM supplier WHERE id = %s AND company_id = %s', (supplier_id, company_id))
    if not supplier:
        return jsonify({'code': 404, 'message': '供应商不存在'}), 404
    return jsonify({'code': 200, 'data': supplier})

@supplier_bp.route('', methods=['POST'])
@login_required
@require_permission('supplier:create')
def create_supplier():
    data = request.json
    supplier_name = data.get('supplier_name')
    
    if not supplier_name:
        return jsonify({'code': 400, 'message': '供应商名称不能为空'}), 400
    
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    db.execute_query(
        '''INSERT INTO supplier (supplier_name, contact_person, contact_phone, address, company_id)
           VALUES (%s, %s, %s, %s, %s)''',
        (supplier_name, data.get('contact_person'), data.get('contact_phone'), data.get('address'), company_id)
    )
    
    return jsonify({'code': 200, 'message': '创建成功'})

@supplier_bp.route('/<int:supplier_id>', methods=['PUT'])
@login_required
@require_permission('supplier:update')
def update_supplier(supplier_id):
    data = request.json
    supplier_name = data.get('supplier_name')
    
    if not supplier_name:
        return jsonify({'code': 400, 'message': '供应商名称不能为空'}), 400
    
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    # 仅更新属于当前企业的供应商
    db.execute_query(
        '''UPDATE supplier SET supplier_name = %s, contact_person = %s, 
           contact_phone = %s, address = %s WHERE id = %s AND company_id = %s''',
        (supplier_name, data.get('contact_person'), data.get('contact_phone'),
         data.get('address'), supplier_id, company_id)
    )
    
    return jsonify({'code': 200, 'message': '更新成功'})

@supplier_bp.route('/<int:supplier_id>', methods=['DELETE'])
@login_required
@require_permission('supplier:delete')
def delete_supplier(supplier_id):
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    purchase = db.execute_one('SELECT id FROM purchase WHERE supplier_id = %s AND company_id = %s LIMIT 1', (supplier_id, company_id))
    if purchase:
        return jsonify({'code': 400, 'message': '该供应商存在采购记录，无法删除'}), 400
    
    # 仅删除当前企业下的供应商
    db.execute_query('DELETE FROM supplier WHERE id = %s AND company_id = %s', (supplier_id, company_id))
    return jsonify({'code': 200, 'message': '删除成功'})

