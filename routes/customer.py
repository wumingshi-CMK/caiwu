from flask import Blueprint, request, jsonify
from db import db
from utils import login_required, get_current_company_id, require_permission

customer_bp = Blueprint('customer', __name__)

@customer_bp.route('/list', methods=['GET'])
@login_required
@require_permission('customer:view')
def get_customers():
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    customers = db.execute_query('SELECT * FROM customer WHERE company_id = %s ORDER BY id ASC', (company_id,))
    return jsonify({'code': 200, 'data': customers})

@customer_bp.route('/<int:customer_id>', methods=['GET'])
@login_required
@require_permission('customer:view')
def get_customer(customer_id):
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    customer = db.execute_one('SELECT * FROM customer WHERE id = %s AND company_id = %s', (customer_id, company_id))
    if not customer:
        return jsonify({'code': 404, 'message': '客户不存在'}), 404
    return jsonify({'code': 200, 'data': customer})

@customer_bp.route('', methods=['POST'])
@login_required
@require_permission('customer:create')
def create_customer():
    data = request.json
    customer_name = data.get('customer_name')
    
    if not customer_name:
        return jsonify({'code': 400, 'message': '客户名称不能为空'}), 400
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    db.execute_query(
        '''INSERT INTO customer (customer_name, contact_person, contact_phone, address, company_id)
           VALUES (%s, %s, %s, %s, %s)''',
        (customer_name, data.get('contact_person'), data.get('contact_phone'), data.get('address'), company_id)
    )
    
    return jsonify({'code': 200, 'message': '创建成功'})

@customer_bp.route('/<int:customer_id>', methods=['PUT'])
@login_required
@require_permission('customer:update')
def update_customer(customer_id):
    data = request.json
    customer_name = data.get('customer_name')
    
    if not customer_name:
        return jsonify({'code': 400, 'message': '客户名称不能为空'}), 400
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    db.execute_query(
        '''UPDATE customer SET customer_name = %s, contact_person = %s, 
           contact_phone = %s, address = %s WHERE id = %s AND company_id = %s''',
        (customer_name, data.get('contact_person'), data.get('contact_phone'),
         data.get('address'), customer_id, company_id)
    )
    
    return jsonify({'code': 200, 'message': '更新成功'})

@customer_bp.route('/<int:customer_id>', methods=['DELETE'])
@login_required
@require_permission('customer:delete')
def delete_customer(customer_id):
    company_id = get_current_company_id()
    if not company_id:
        return jsonify({'code': 403, 'message': '用户未加入企业'}), 403

    sale = db.execute_one('SELECT id FROM sale WHERE customer_id = %s AND company_id = %s LIMIT 1', (customer_id, company_id))
    if sale:
        return jsonify({'code': 400, 'message': '该客户存在销售记录，无法删除'}), 400
    
    db.execute_query('DELETE FROM customer WHERE id = %s AND company_id = %s', (customer_id, company_id))
    return jsonify({'code': 200, 'message': '删除成功'})

