from routes.auth import auth_bp
from routes.company import company_bp
from routes.account_subject import account_subject_bp
from routes.voucher import voucher_bp
from routes.supplier import supplier_bp
from routes.purchase import purchase_bp
from routes.customer import customer_bp
from routes.sale import sale_bp
from routes.employee import employee_bp
from routes.expense import expense_bp
from routes.tax import tax_bp
from routes.dashboard import dashboard_bp
from routes.report import report_bp
from routes.system import system_bp
from routes.export import export_bp
from routes.permission import permission_bp

def register_routes(app):
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(company_bp, url_prefix='/api/company')
    app.register_blueprint(account_subject_bp, url_prefix='/api/account-subject')
    app.register_blueprint(voucher_bp, url_prefix='/api/voucher')
    app.register_blueprint(supplier_bp, url_prefix='/api/supplier')
    app.register_blueprint(purchase_bp, url_prefix='/api/purchase')
    app.register_blueprint(customer_bp, url_prefix='/api/customer')
    app.register_blueprint(sale_bp, url_prefix='/api/sale')
    app.register_blueprint(employee_bp, url_prefix='/api/employee')
    app.register_blueprint(expense_bp, url_prefix='/api/expense')
    app.register_blueprint(tax_bp, url_prefix='/api/tax')
    app.register_blueprint(dashboard_bp, url_prefix='/api/dashboard')
    app.register_blueprint(report_bp, url_prefix='/api/report')
    app.register_blueprint(system_bp, url_prefix='/api/system')
    app.register_blueprint(export_bp, url_prefix='/api/export')
    app.register_blueprint(permission_bp, url_prefix='/api/permission')

