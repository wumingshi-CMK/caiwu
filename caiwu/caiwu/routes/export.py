from flask import Blueprint, send_file, jsonify, request
from db import db
from utils import login_required
from datetime import datetime
import io
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter

export_bp = Blueprint('export', __name__)

@export_bp.route('/voucher', methods=['GET'])
@login_required
def export_vouchers():
    """导出凭证数据为Excel"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    # 获取凭证列表
    sql = '''SELECT 
                v.id,
                v.voucher_no,
                v.voucher_date,
                v.summary,
                ve.subject_id,
                ve.debit_amount,
                ve.credit_amount,
                ve.summary as entry_summary,
                ve.sort_order,
                asub.subject_code,
                asub.subject_name
             FROM voucher v
             LEFT JOIN voucher_entry ve ON v.id = ve.voucher_id
             LEFT JOIN account_subject asub ON ve.subject_id = asub.id
             WHERE 1=1'''
    params = []
    
    if start_date:
        sql += ' AND v.voucher_date >= %s'
        params.append(start_date)
    if end_date:
        sql += ' AND v.voucher_date <= %s'
        params.append(end_date)
    
    sql += ' ORDER BY v.voucher_date DESC, v.id DESC, ve.sort_order'
    
    vouchers = db.execute_query(sql, tuple(params) if params else None)
    
    # 创建Excel工作簿
    wb = Workbook()
    ws = wb.active
    ws.title = '凭证数据'
    
    # 设置表头样式
    header_fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
    header_font = Font(bold=True, color='FFFFFF', size=12)
    header_alignment = Alignment(horizontal='center', vertical='center')
    
    # 写入表头
    headers = ['凭证编号', '凭证日期', '摘要', '科目编码', '科目名称', '借方金额', '贷方金额', '分录摘要']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = header_alignment
    
    # 写入数据
    row = 2
    for voucher in vouchers:
        ws.cell(row=row, column=1, value=voucher.get('voucher_no', ''))
        ws.cell(row=row, column=2, value=voucher.get('voucher_date', ''))
        ws.cell(row=row, column=3, value=voucher.get('summary', ''))
        ws.cell(row=row, column=4, value=voucher.get('subject_code', ''))
        ws.cell(row=row, column=5, value=voucher.get('subject_name', ''))
        ws.cell(row=row, column=6, value=float(voucher.get('debit_amount', 0) or 0))
        ws.cell(row=row, column=7, value=float(voucher.get('credit_amount', 0) or 0))
        ws.cell(row=row, column=8, value=voucher.get('entry_summary', ''))
        row += 1
    
    # 调整列宽
    column_widths = [18, 12, 30, 12, 20, 15, 15, 30]
    for col, width in enumerate(column_widths, 1):
        ws.column_dimensions[get_column_letter(col)].width = width
    
    # 保存到内存
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    
    filename = f'凭证数据_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=filename
    )

@export_bp.route('/report/<report_type>', methods=['GET'])
@login_required
def export_report(report_type):
    """导出报表数据为Excel"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if not start_date or not end_date:
            return jsonify({'code': 400, 'message': '开始日期和结束日期不能为空'}), 400
        
        # 根据报表类型获取数据
        try:
            if report_type == 'balance-sheet':
                data = _get_balance_sheet_data(start_date, end_date)
                sheet_name = '资产负债表'
                headers = ['项目', '金额']
            elif report_type == 'profit-loss':
                data = _get_profit_loss_data(start_date, end_date)
                sheet_name = '利润表'
                headers = ['项目', '金额']
            elif report_type == 'cash-flow':
                data = _get_cash_flow_data(start_date, end_date)
                sheet_name = '现金流量表'
                headers = ['项目', '金额']
            else:
                return jsonify({'code': 400, 'message': '不支持的报表类型'}), 400
        except Exception as e:
            import traceback
            print(f'获取报表数据错误: {str(e)}')
            print(traceback.format_exc())
            return jsonify({'code': 500, 'message': f'获取报表数据失败: {str(e)}'}), 500
        
        # 创建Excel
        try:
            wb = Workbook()
            ws = wb.active
            ws.title = sheet_name
            
            # 设置表头
            header_fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
            header_font = Font(bold=True, color='FFFFFF', size=12)
            header_alignment = Alignment(horizontal='center', vertical='center')
            
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = header_alignment
            
            # 写入数据
            row = 2
            for item in data:
                item_name = item.get('item_name', '')
                amount = item.get('amount', '')
                ws.cell(row=row, column=1, value=item_name)
                # 如果是空字符串（表头），不写入数字
                if amount != '':
                    try:
                        ws.cell(row=row, column=2, value=float(amount))
                    except (ValueError, TypeError):
                        ws.cell(row=row, column=2, value=str(amount))
                else:
                    ws.cell(row=row, column=2, value='')
                row += 1
            
            # 调整列宽
            ws.column_dimensions['A'].width = 30
            ws.column_dimensions['B'].width = 20
            
            # 保存到内存
            output = io.BytesIO()
            wb.save(output)
            output.seek(0)
            
            filename = f'{sheet_name}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
            return send_file(
                output,
                mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                as_attachment=True,
                download_name=filename
            )
        except ImportError as e:
            return jsonify({'code': 500, 'message': 'openpyxl模块未安装，请运行: pip install openpyxl'}), 500
        except Exception as e:
            import traceback
            print(f'生成Excel错误: {str(e)}')
            print(traceback.format_exc())
            return jsonify({'code': 500, 'message': f'生成Excel失败: {str(e)}'}), 500
    except Exception as e:
        import traceback
        print(f'导出报表错误: {str(e)}')
        print(traceback.format_exc())
        return jsonify({'code': 500, 'message': f'导出失败: {str(e)}'}), 500

def _get_balance_sheet_data(start_date, end_date):
    """获取资产负债表数据"""
    # 资产类科目余额
    assets = db.execute_query(
        '''SELECT 
             asub.subject_code,
             asub.subject_name,
             COALESCE(SUM(CASE WHEN asub.balance_direction = 1 THEN ve.debit_amount - ve.credit_amount 
                          ELSE ve.credit_amount - ve.debit_amount END), 0) as balance
           FROM account_subject asub
           LEFT JOIN voucher_entry ve ON asub.id = ve.subject_id
           LEFT JOIN voucher v ON ve.voucher_id = v.id
           WHERE asub.subject_type = 1 
             AND asub.is_enabled = 1
             AND (v.voucher_date IS NULL OR (v.voucher_date >= %s AND v.voucher_date <= %s))
           GROUP BY asub.id, asub.subject_code, asub.subject_name
           HAVING ABS(balance) > 0.01
           ORDER BY asub.subject_code''',
        (start_date, end_date)
    )
    
    # 负债类科目余额
    liabilities = db.execute_query(
        '''SELECT 
             asub.subject_code,
             asub.subject_name,
             COALESCE(SUM(CASE WHEN asub.balance_direction = 2 THEN ve.credit_amount - ve.debit_amount 
                          ELSE ve.debit_amount - ve.credit_amount END), 0) as balance
           FROM account_subject asub
           LEFT JOIN voucher_entry ve ON asub.id = ve.subject_id
           LEFT JOIN voucher v ON ve.voucher_id = v.id
           WHERE asub.subject_type = 2 
             AND asub.is_enabled = 1
             AND (v.voucher_date IS NULL OR (v.voucher_date >= %s AND v.voucher_date <= %s))
           GROUP BY asub.id, asub.subject_code, asub.subject_name
           HAVING ABS(balance) > 0.01
           ORDER BY asub.subject_code''',
        (start_date, end_date)
    )
    
    # 权益类科目余额
    equity = db.execute_query(
        '''SELECT 
             asub.subject_code,
             asub.subject_name,
             COALESCE(SUM(CASE WHEN asub.balance_direction = 2 THEN ve.credit_amount - ve.debit_amount 
                          ELSE ve.debit_amount - ve.credit_amount END), 0) as balance
           FROM account_subject asub
           LEFT JOIN voucher_entry ve ON asub.id = ve.subject_id
           LEFT JOIN voucher v ON ve.voucher_id = v.id
           WHERE asub.subject_type = 3 
             AND asub.is_enabled = 1
             AND (v.voucher_date IS NULL OR (v.voucher_date >= %s AND v.voucher_date <= %s))
           GROUP BY asub.id, asub.subject_code, asub.subject_name
           HAVING ABS(balance) > 0.01
           ORDER BY asub.subject_code''',
        (start_date, end_date)
    )
    
    result = []
    # 资产
    result.append({'item_name': '资产', 'amount': ''})
    for item in assets:
        result.append({
            'item_name': f"{item['subject_code']} {item['subject_name']}",
            'amount': float(item['balance'])
        })
    total_assets = sum(float(item['balance']) for item in assets)
    result.append({'item_name': '资产合计', 'amount': total_assets})
    
    # 负债
    result.append({'item_name': '负债', 'amount': ''})
    for item in liabilities:
        result.append({
            'item_name': f"{item['subject_code']} {item['subject_name']}",
            'amount': float(item['balance'])
        })
    total_liabilities = sum(float(item['balance']) for item in liabilities)
    result.append({'item_name': '负债合计', 'amount': total_liabilities})
    
    # 权益
    result.append({'item_name': '权益', 'amount': ''})
    for item in equity:
        result.append({
            'item_name': f"{item['subject_code']} {item['subject_name']}",
            'amount': float(item['balance'])
        })
    total_equity = sum(float(item['balance']) for item in equity)
    result.append({'item_name': '权益合计', 'amount': total_equity})
    result.append({'item_name': '负债和权益合计', 'amount': total_liabilities + total_equity})
    
    return result

def _get_profit_loss_data(start_date, end_date):
    """获取利润表数据"""
    income = db.execute_query(
        '''SELECT 
             asub.subject_code,
             asub.subject_name,
             COALESCE(SUM(ve.credit_amount - ve.debit_amount), 0) as amount
           FROM account_subject asub
           LEFT JOIN voucher_entry ve ON asub.id = ve.subject_id
           LEFT JOIN voucher v ON ve.voucher_id = v.id
           WHERE asub.subject_type = 5 
             AND asub.balance_direction = 2
             AND asub.is_enabled = 1
             AND v.voucher_date >= %s AND v.voucher_date <= %s
           GROUP BY asub.id, asub.subject_code, asub.subject_name
           HAVING ABS(amount) > 0.01
           ORDER BY asub.subject_code''',
        (start_date, end_date)
    )
    
    expenses = db.execute_query(
        '''SELECT 
             asub.subject_code,
             asub.subject_name,
             COALESCE(SUM(ve.debit_amount - ve.credit_amount), 0) as amount
           FROM account_subject asub
           LEFT JOIN voucher_entry ve ON asub.id = ve.subject_id
           LEFT JOIN voucher v ON ve.voucher_id = v.id
           WHERE asub.subject_type = 5 
             AND asub.balance_direction = 1
             AND asub.is_enabled = 1
             AND v.voucher_date >= %s AND v.voucher_date <= %s
           GROUP BY asub.id, asub.subject_code, asub.subject_name
           HAVING ABS(amount) > 0.01
           ORDER BY asub.subject_code''',
        (start_date, end_date)
    )
    
    result = []
    # 收入
    result.append({'item_name': '收入', 'amount': ''})
    for item in income:
        result.append({
            'item_name': f"{item['subject_code']} {item['subject_name']}",
            'amount': float(item['amount'])
        })
    total_income = sum(float(item['amount']) for item in income)
    result.append({'item_name': '收入合计', 'amount': total_income})
    
    # 费用
    result.append({'item_name': '费用', 'amount': ''})
    for item in expenses:
        result.append({
            'item_name': f"{item['subject_code']} {item['subject_name']}",
            'amount': float(item['amount'])
        })
    total_expenses = sum(float(item['amount']) for item in expenses)
    result.append({'item_name': '费用合计', 'amount': total_expenses})
    result.append({'item_name': '净利润', 'amount': total_income - total_expenses})
    
    return result

def _get_cash_flow_data(start_date, end_date):
    """获取现金流量表数据"""
    operating = db.execute_query(
        '''SELECT 
             asub.subject_name,
             COALESCE(SUM(ve.debit_amount - ve.credit_amount), 0) as amount
           FROM account_subject asub
           LEFT JOIN voucher_entry ve ON asub.id = ve.subject_id
           LEFT JOIN voucher v ON ve.voucher_id = v.id
           WHERE asub.subject_code LIKE '1001%%'
             AND asub.is_enabled = 1
             AND v.voucher_date >= %s AND v.voucher_date <= %s
           GROUP BY asub.id, asub.subject_name''',
        (start_date, end_date)
    )
    
    result = []
    result.append({'item_name': '经营活动现金流量', 'amount': ''})
    for item in operating:
        result.append({
            'item_name': item['subject_name'] or '现金',
            'amount': float(item['amount'])
        })
    
    return result

