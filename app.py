# app.py
from flask import Flask, render_template, request, redirect, session, flash, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from flask_migrate import Migrate
from extensions import db
from models import User, Product

app = Flask(__name__)
app.secret_key = 'your_secret_key'

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///farmcart.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize SQLAlchemy with app
db.init_app(app)
migrate = Migrate(app, db)

# Create database tables
with app.app_context():
    db.create_all()

# -----------------------
# ROUTES
# -----------------------
@app.route('/')
def home():
    return render_template('opening.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form['role']

        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash("Username already exists")
            return redirect('/signup')

        hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
        new_user = User(username=username, password=hashed_password, role=role)
        db.session.add(new_user)
        db.session.commit()

        flash("Signup successful! Please log in.")
        return redirect('/login')

    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['username'] = user.username
            session['role'] = user.role

            if user.role == 'farmer':
                return redirect('/dashboard_farm')
            else:
                return redirect('/dashboard_consumer')
        else:
            flash("Invalid username or password")
            return redirect('/login')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out successfully")
    return redirect('/')

@app.route('/dashboard_farm')
def dashboard_farm():
    if 'role' not in session or session['role'] != 'farmer':
        flash("Unauthorized access")
        return redirect('/login')

    farmer_id = session['user_id']
    products = Product.query.filter_by(farmer_id=farmer_id).all()
    return render_template('dashboard_farm.html', username=session['username'], products=products)

@app.route('/dashboard_consumer')
def dashboard_consumer():
    if 'role' not in session or session['role'] != 'consumer':
        flash("Unauthorized access")
        return redirect('/login')

    products = Product.query.all()
    bill = session.get('bill')
    return render_template('dashboard_consumer.html', username=session['username'], products=products, bill=bill)

@app.route('/add_product', methods=['POST'])
def add_product():
    if 'role' not in session or session['role'] != 'farmer':
        flash("Unauthorized access")
        return redirect('/login')

    # farmer_id from session
    farmer_id = session.get('user_id')
    if not farmer_id:
        flash("User session expired. Please log in again.")
        return redirect('/login')

    name = request.form.get('product_name')
    price = request.form.get('price')
    quantity = request.form.get('quantity')
    category = request.form.get('category')
    description = request.form.get('description') or ''

    if not all([name, price, quantity, category]):
        flash("All fields are required")
        return redirect('/dashboard_farm')

    try:
        existing_product = Product.query.filter_by(
            name=name, category=category, farmer_id=farmer_id
        ).first()

        if existing_product:
            existing_product.quantity += int(quantity)
            existing_product.price = float(price)
            existing_product.description = description
        else:
            product = Product(
                name=name,
                price=float(price),
                quantity=int(quantity),
                category=category,
                description=description,
                farmer_id=farmer_id
            )
            db.session.add(product)

        db.session.commit()
        flash("Product added/updated successfully")
        return redirect('/dashboard_farm')

    except Exception as e:
        db.session.rollback()
        flash(f"Error adding product: {str(e)}")
        return redirect('/dashboard_farm')


@app.route('/place_order', methods=['POST'])
def place_order():
    if 'role' not in session or session['role'] != 'consumer':
        flash("Unauthorized access")
        return redirect('/login')

    try:
        product_id = int(request.form['product_id'])
        quantity = int(request.form['quantity'])
        product = Product.query.get(product_id)

        if product and product.quantity >= quantity:
            product.quantity -= quantity
            db.session.commit()

            total = product.price * quantity
            bill = {
    'product': product.name,
    'quantity': quantity,
    'total': total,
    'farmer': product.farmer.name  # assuming relationship is set up
}
            session['bill'] = bill

            flash("Order placed successfully")
            return redirect('/dashboard_consumer')
        else:
            flash("Insufficient stock or invalid product")
            return redirect('/dashboard_consumer')
    except Exception as e:
        flash(f"Error placing order: {str(e)}")
        return redirect('/dashboard_consumer')

if __name__ == '__main__':
    app.run(debug=True)
