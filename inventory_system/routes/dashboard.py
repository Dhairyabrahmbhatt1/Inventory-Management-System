# routes/dashboard.py
from flask import Blueprint, render_template, session, redirect, url_for
from database import query_db

dashboard_bp = Blueprint('dashboard', __name__)

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated

@dashboard_bp.route('/')
@login_required
def index():
    # Summary stats
    total_products  = query_db("SELECT COUNT(*) as c FROM products", one=True)['c']
    total_sales     = query_db("SELECT COUNT(*) as c FROM sales WHERE status='completed'", one=True)['c']
    revenue_today   = query_db(
        "SELECT IFNULL(SUM(total_amount),0) as r FROM sales WHERE DATE(created_at)=CURDATE() AND status='completed'",
        one=True)['r'] or 0
    low_stock_count = query_db(
        "SELECT COUNT(*) as c FROM products WHERE stock_quantity <= low_stock_threshold", one=True)['c']
    total_revenue   = query_db(
        "SELECT IFNULL(SUM(total_amount),0) as r FROM sales WHERE status='completed'", one=True)['r'] or 0

    # Low stock items
    low_stock_items = query_db(
        "SELECT p.name, p.sku, p.stock_quantity, p.low_stock_threshold, c.name as category "
        "FROM products p LEFT JOIN categories c ON p.category_id=c.id "
        "WHERE p.stock_quantity <= p.low_stock_threshold ORDER BY p.stock_quantity ASC LIMIT 8"
    )

    # Recent sales
    recent_sales = query_db(
        "SELECT s.invoice_number, s.customer_name, s.total_amount, s.payment_method, s.status, s.created_at "
        "FROM sales s ORDER BY s.created_at DESC LIMIT 6"
    )

    # Category breakdown — convert to plain int for JSON
    category_data_raw = query_db(
        "SELECT c.name, COUNT(p.id) as count FROM categories c "
        "LEFT JOIN products p ON c.id=p.category_id GROUP BY c.id, c.name"
    )
    category_data = [
        {'name': row['name'], 'count': int(row['count'])}
        for row in category_data_raw
    ]

    # Monthly sales — convert Decimal to float for JSON
    # Daily sales for chart (last 30 days)
    monthly_sales_raw = query_db(
        "SELECT DATE_FORMAT(created_at, '%d %b') as month, "
        "SUM(total_amount) as total "
        "FROM sales WHERE status='completed' "
        "AND created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY) "
        "GROUP BY DATE(created_at), DATE_FORMAT(created_at, '%d %b') "
        "ORDER BY DATE(created_at)"
    ) 
    monthly_sales = [
        {'month': row['month'], 'total': float(row['total'])}
        for row in monthly_sales_raw
    ]

    return render_template('dashboard.html',
        total_products=total_products,
        total_sales=total_sales,
        revenue_today=float(revenue_today),
        low_stock_count=low_stock_count,
        total_revenue=float(total_revenue),
        low_stock_items=low_stock_items,
        recent_sales=recent_sales,
        category_data=category_data,
        monthly_sales=monthly_sales
    )