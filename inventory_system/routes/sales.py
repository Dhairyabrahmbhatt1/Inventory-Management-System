# routes/sales.py
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from database import query_db
from routes.dashboard import login_required
import datetime

sales_bp = Blueprint('sales', __name__)

@sales_bp.route('/sales')
@login_required
def index():
    sales = query_db(
        "SELECT s.*, u.full_name as staff_name FROM sales s "
        "LEFT JOIN users u ON s.user_id=u.id ORDER BY s.created_at DESC"
    )
    return render_template('sales.html', sales=sales)

@sales_bp.route('/sales/new', methods=['GET', 'POST'])
@login_required
def new_sale():
    products = query_db(
        "SELECT p.*, c.name as category_name FROM products p "
        "LEFT JOIN categories c ON p.category_id=c.id WHERE p.stock_quantity > 0 ORDER BY p.name"
    )
    
    if request.method == 'POST':
        f = request.form
        product_ids = request.form.getlist('product_id[]')
        quantities  = request.form.getlist('quantity[]')
        prices      = request.form.getlist('price[]')
        
        if not product_ids:
            flash('Add at least one product to the sale.', 'danger')
            return render_template('new_sale.html', products=products)
        
        # Auto-generate invoice number
        count = query_db("SELECT COUNT(*) as c FROM sales", one=True)['c']
        invoice_no = f"INV-{datetime.date.today().year}-{str(count+1).zfill(4)}"
        
        total = sum(float(prices[i]) * int(quantities[i]) for i in range(len(product_ids)))
        discount = float(f.get('discount', 0))
        
        sale_id = query_db(
            "INSERT INTO sales (invoice_number, customer_name, customer_email, "
            "total_amount, discount, payment_method, user_id) VALUES (%s,%s,%s,%s,%s,%s,%s)",
            (invoice_no, f.get('customer_name','Walk-in'), f.get('customer_email',''),
             total - discount, discount, f.get('payment_method','cash'), session['user_id']),
            commit=True
        )
        
        for i, pid in enumerate(product_ids):
            qty     = int(quantities[i])
            price   = float(prices[i])
            subtotal = qty * price
            query_db(
                "INSERT INTO transactions (sale_id, product_id, quantity, unit_price, subtotal) "
                "VALUES (%s,%s,%s,%s,%s)",
                (sale_id, pid, qty, price, subtotal), commit=True
            )
            # Deduct stock
            query_db(
                "UPDATE products SET stock_quantity = stock_quantity - %s WHERE id=%s",
                (qty, pid), commit=True
            )
        
        flash(f'Sale {invoice_no} recorded successfully!', 'success')
        return redirect(url_for('sales.index'))
    
    return render_template('new_sale.html', products=products)

@sales_bp.route('/transactions')
@login_required
def transactions():
    txns = query_db(
        "SELECT t.*, p.name as product_name, p.sku, s.invoice_number, s.customer_name "
        "FROM transactions t "
        "JOIN products p ON t.product_id=p.id "
        "JOIN sales s ON t.sale_id=s.id "
        "ORDER BY t.created_at DESC"
    )
    return render_template('transactions.html', txns=txns)