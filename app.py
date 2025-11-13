from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from models import db, Product, Order, OrderItem
from datetime import datetime
import os, json, requests
import requests



def create_app():
    app = Flask(__name__, static_folder='static', template_folder='templates')
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'  # or MySQL URI if needed
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'devsecretkey123')
    db.init_app(app)
    return app


app = create_app()


# --------------------- CART HELPERS ---------------------
def get_cart():
    return session.get('cart', {})


def save_cart(cart):
    session['cart'] = cart
    session.modified = True


# --------------------- ROUTES ---------------------
@app.route('/')
def index():
    products = Product.query.order_by(Product.category).all()
    grouped = {}
    for p in products:
        grouped.setdefault(p.category, []).append(p)
    return render_template('index.html', grouped=grouped)


@app.route('/cart/add', methods=['POST'])
def add_to_cart():
    data = request.get_json()
    pid = str(data.get('product_id'))
    qty = int(data.get('qty', 1))
    cart = get_cart()
    current = cart.get(pid, 0)
    cart[pid] = max(0, current + qty)
    if cart[pid] == 0:
        cart.pop(pid)
    save_cart(cart)
    return jsonify(success=True, cart=cart)


@app.route('/cart/set', methods=['POST'])
def set_cart_item():
    data = request.get_json()
    pid = str(data.get('product_id'))
    qty = int(data.get('qty', 0))
    cart = get_cart()
    if qty <= 0:
        cart.pop(pid, None)
    else:
        cart[pid] = qty
    save_cart(cart)
    return jsonify(success=True, cart=cart)


@app.route('/cart/clear', methods=['POST'])
def clear_cart():
    save_cart({})
    return jsonify(success=True)


# --------------------- SAVE ORDER + SMS ---------------------
# --------------------- SAVE ORDER + SMS ---------------------
@app.route('/order/save', methods=['POST'])
def save_order():
    data = request.form
    customer = data.get('customer', '').strip()
    mobile = data.get('mobile', '').strip()
    cart = get_cart()

    if not cart:
        return "Cart empty", 400
    if not customer or not mobile.isdigit() or len(mobile) != 10:
        return "Invalid customer or mobile", 400

    total = 0
    order = Order(customer=customer, mobile=mobile, total=0)

    for pid_str, qty in cart.items():
        p = Product.query.get(int(pid_str))
        if not p:
            continue
        item_total = p.price * qty
        order.items.append(OrderItem(
            product_id=p.id,
            product_name=p.name,
            qty=qty,
            rate=p.price,
            total=item_total
        ))
        total += item_total

    order.total = total
    db.session.add(order)
    db.session.commit()
    save_cart({})

    # ✅ Send SMS (call the function)
    send_sms(mobile, total)

    # ✅ Always return a valid response
    return redirect(url_for('receipt', order_id=order.id))


# --------------------- SMS FUNCTION ---------------------
def send_sms(mobile, total):
    try:
        api_key = "SwQ9GwIacC3NKTie9OiGyMpfydvkkm163Sa9JR4GR8YitWblon5ukqaPUNLz"
        url = "https://www.fast2sms.com/dev/bulkV2"  # Correct transactional endpoint

        payload = {
            "route": "dlt",
            "numbers": mobile,
            "sender_id": "TXTIND",       
            "message": f"Your order total is ₹{total:.2f}",  # For testing
            "flash": 0
        }

        headers = {
            "authorization": api_key,
            "Content-Type": "application/json"
        }

        response = requests.post(url, json=payload, headers=headers)
        print("📨 SMS Response:", response.text)
        return response.json()
    except Exception as e:
        print("⚠️ SMS sending failed:", e)
        return None

    return redirect(url_for('receipt', order_id=order.id))


# --------------------- OTHER ROUTES ---------------------
@app.route('/receipt/<int:order_id>')
def receipt(order_id):
    order = Order.query.get_or_404(order_id)
    return render_template('receipt.html', order=order)


@app.route('/orders')
def orders():
    orders = Order.query.order_by(Order.created_at.desc()).limit(100).all()
    return render_template('orders.html', orders=orders)


@app.route('/_cartdata')
def cart_data():
    cart = get_cart()
    items, count, total = [], 0, 0
    for pid, qty in cart.items():
        p = Product.query.get(int(pid))
        if not p:
            continue
        t = p.price * qty
        items.append({
            "id": p.id,
            "name": p.name,
            "qty": qty,
            "price": p.price,
            "total": t
        })
        total += t
        count += qty
    return jsonify({"items": items, "count": count, "total": total})



# ✅ Auto-create database when app starts
with app.app_context():
    from models import Product
    db.create_all()
    if not Product.query.first():
        sample_products = [
            Product(name="Triple Rice", category="Non_Veg", price=120, image="TripleRice.jpg", description="TripleRice"),
            Product(name="Veg FriedRice", category="Veg", price=120, image="VegFriedRice.jpg", description="Classic vanilla delight"),
            Product(name="Gobi Manchurian", category="Veg", price=90, image="Manchurian.jpg", description="Traditional malai kulfi"),
            Product(name="img", category="Non_Veg", price=50, image="img.jpg", description="Premium dry fruit taste"),
            Product(name="Dry Fruit Sundae", category="Sundaes", price=180, image="dryfruit_sundae.jpg", description="Loaded with nuts & cream")
        ]
        db.session.add_all(sample_products)
        db.session.commit()
        print("✅ Database initialized with demo products (Render auto-init)")



# --------------------- RUN APP ---------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
