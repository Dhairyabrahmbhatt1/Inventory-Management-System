# routes/inventory.py
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from database import query_db
from routes.dashboard import login_required

inventory_bp = Blueprint('inventory', __name__)

@inventory_bp.route('/inventory')
@login_required
def index():
    search = request.args.get('search', '')
    category_filter = request.args.get('category', '')
    
    sql = ("SELECT p.*, c.name as category_name FROM products p "
           "LEFT JOIN categories c ON p.category_id=c.id WHERE 1=1")
    args = []
    
    if search:
        sql += " AND (p.name LIKE %s OR p.sku LIKE %s OR p.supplier LIKE %s)"
        args += [f'%{search}%', f'%{search}%', f'%{search}%']
    if category_filter:
        sql += " AND p.category_id=%s"
        args.append(category_filter)
    
    sql += " ORDER BY p.name"
    products   = query_db(sql, args)
    categories = query_db("SELECT * FROM categories ORDER BY name")
    
    return render_template('inventory.html',
        products=products, categories=categories,
        search=search, category_filter=category_filter)

@inventory_bp.route('/inventory/add', methods=['GET', 'POST'])
@login_required
def add_product():
    categories = query_db("SELECT * FROM categories ORDER BY name")
    
    if request.method == 'POST':
        f = request.form
        query_db(
            "INSERT INTO products (name, sku, category_id, description, unit_price, cost_price, "
            "stock_quantity, low_stock_threshold, unit, supplier) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
            (f['name'], f['sku'], f['category_id'], f.get('description',''),
             f['unit_price'], f['cost_price'], f['stock_quantity'],
             f.get('low_stock_threshold', 10), f.get('unit','piece'), f.get('supplier','')),
            commit=True
        )
        flash(f"Product '{f['name']}' added successfully!", 'success')
        return redirect(url_for('inventory.index'))
    
    return render_template('add_product.html', categories=categories)

@inventory_bp.route('/inventory/edit/<int:pid>', methods=['GET', 'POST'])
@login_required
def edit_product(pid):
    product    = query_db("SELECT * FROM products WHERE id=%s", (pid,), one=True)
    categories = query_db("SELECT * FROM categories ORDER BY name")
    
    if not product:
        flash('Product not found', 'danger')
        return redirect(url_for('inventory.index'))
    
    if request.method == 'POST':
        f = request.form
        query_db(
            "UPDATE products SET name=%s, sku=%s, category_id=%s, description=%s, "
            "unit_price=%s, cost_price=%s, stock_quantity=%s, low_stock_threshold=%s, "
            "unit=%s, supplier=%s WHERE id=%s",
            (f['name'], f['sku'], f['category_id'], f.get('description',''),
             f['unit_price'], f['cost_price'], f['stock_quantity'],
             f.get('low_stock_threshold',10), f.get('unit','piece'),
             f.get('supplier',''), pid),
            commit=True
        )
        flash(f"Product updated!", 'success')
        return redirect(url_for('inventory.index'))
    
    return render_template('edit_product.html', product=product, categories=categories)

@inventory_bp.route('/inventory/delete/<int:pid>', methods=['POST'])
@login_required
def delete_product(pid):
    product = query_db("SELECT name FROM products WHERE id=%s", (pid,), one=True)
    if product:
        query_db("DELETE FROM products WHERE id=%s", (pid,), commit=True)
        flash(f"Product '{product['name']}' deleted.", 'success')
    return redirect(url_for('inventory.index'))

@inventory_bp.route('/inventory/search-api')
@login_required
def search_api():
    """JSON endpoint for live search autocomplete."""
    q = request.args.get('q', '')
    if len(q) < 2:
        return jsonify([])
    results = query_db(
        "SELECT id, name, sku, stock_quantity, unit_price FROM products "
        "WHERE name LIKE %s OR sku LIKE %s LIMIT 8",
        (f'%{q}%', f'%{q}%')
    )
    return jsonify(results)
@inventory_bp.route('/inventory/add-item', methods=['GET', 'POST'])
@login_required
def add_item():
    categories = query_db("SELECT * FROM categories ORDER BY name")
    product = None
    
    if request.method == 'POST':
        action = request.form.get('action')
        sku    = request.form.get('sku', '').strip().upper()
        
        # ── STEP 1: User entered SKU to search ──
        if action == 'search':
            product = query_db(
                "SELECT p.*, c.name as category_name FROM products p "
                "LEFT JOIN categories c ON p.category_id = c.id "
                "WHERE p.sku = %s", (sku,), one=True
            )
            if not product:
                flash(f"No product found with SKU '{sku}'. Fill the form below to create it.", 'warning')
            return render_template('add_item.html',
                categories=categories, product=product, searched_sku=sku)
        
        # ── STEP 2: Restock existing product ──
        elif action == 'restock':
            pid      = request.form.get('product_id')
            quantity = int(request.form.get('quantity', 0))
            if quantity <= 0:
                flash('Quantity must be greater than 0.', 'danger')
                return redirect(url_for('inventory.add_item'))
            
            query_db(
                "UPDATE products SET stock_quantity = stock_quantity + %s WHERE id = %s",
                (quantity, pid), commit=True
            )
            product_name = request.form.get('product_name')
            flash(f"Successfully added {quantity} units to '{product_name}'!", 'success')
            return redirect(url_for('inventory.index'))
        
        # ── STEP 3: Create new product with initial stock ──
        elif action == 'create_new':
            f = request.form
            # Check SKU doesn't already exist
            existing = query_db("SELECT id FROM products WHERE sku = %s", (f['sku'],), one=True)
            if existing:
                flash(f"SKU '{f['sku']}' already exists. Use restock instead.", 'danger')
                return redirect(url_for('inventory.add_item'))
            
            query_db(
                "INSERT INTO products (name, sku, category_id, description, unit_price, "
                "cost_price, stock_quantity, low_stock_threshold, unit, supplier) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                (f['name'], f['sku'].upper(), f['category_id'], f.get('description', ''),
                 f['unit_price'], f['cost_price'], f['stock_quantity'],
                 f.get('low_stock_threshold', 10), f.get('unit', 'piece'),
                 f.get('supplier', '')),
                commit=True
            )
            flash(f"New product '{f['name']}' created with {f['stock_quantity']} units in stock!", 'success')
            return redirect(url_for('inventory.index'))
    
    return render_template('add_item.html', categories=categories, product=None, searched_sku='')

@inventory_bp.route('/inventory/restock/<int:pid>', methods=['POST'])
@login_required
def restock(pid):
    product  = query_db("SELECT * FROM products WHERE id=%s", (pid,), one=True)
    quantity = int(request.form.get('quantity', 0))

    if not product:
        flash('Product not found.', 'danger')
        return redirect(url_for('inventory.index'))

    if quantity <= 0:
        flash('Quantity must be greater than 0.', 'danger')
        return redirect(url_for('inventory.index'))

    query_db(
        "UPDATE products SET stock_quantity = stock_quantity + %s WHERE id = %s",
        (quantity, pid), commit=True
    )
    flash(f"Added {quantity} units to '{product['name']}'. New stock: {product['stock_quantity'] + quantity}.", 'success')
    return redirect(url_for('inventory.index'))