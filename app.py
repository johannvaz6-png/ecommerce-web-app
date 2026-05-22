from flask import Flask, render_template, request, redirect, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user

app = Flask(__name__)

app.config['SECRET_KEY'] = 'secret123'

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///store.db'

# Initialize database
db = SQLAlchemy(app)

login_manager = LoginManager()

login_manager.init_app(app)

# Product table
class Product(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100))

    price = db.Column(db.Float)

    description = db.Column(db.Text)

    image = db.Column(db.String(200))

class User(UserMixin, db.Model):

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(100), unique=True)

    password = db.Column(db.String(100))

    role = db.Column(db.String(20), default="user")

class Order(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(100))

    product_name = db.Column(db.String(100))

    price = db.Column(db.Float)

@login_manager.user_loader
def load_user(user_id):

    return User.query.get(int(user_id))

# Homepage
@app.route("/")
def home():

    products = Product.query.all()

    return render_template("index.html", products=products)

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get("username")

        password = request.form.get("password")

        role = "user"

        if username == "admin":
            role = "admin"

        user = User(
            username=username,
            password=password,
            role=role
        )

        db.session.add(user)

        db.session.commit()

        return redirect("/login")

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username")

        password = request.form.get("password")

        user = User.query.filter_by(
            username=username,
            password=password
        ).first()

        if user:

            login_user(user)

            return redirect("/")

    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():

    logout_user()

    return redirect("/")

@app.route("/add_to_cart/<int:product_id>")
def add_to_cart(product_id):

    if "cart" not in session:
        session["cart"] = []

    session["cart"].append(product_id)

    session.modified = True

    return redirect("/")

@app.route("/cart")
def cart():

    cart_items = []

    if "cart" in session:

        for product_id in session["cart"]:

            product = Product.query.get(product_id)

            if product:
                cart_items.append(product)

    return render_template(
        "cart.html",
        cart_items=cart_items
    )

@app.route("/checkout")
@login_required
def checkout():

    if "cart" in session:

        for product_id in session["cart"]:

            product = Product.query.get(product_id)

            if product:

                order = Order(
                    username=current_user.username,
                    product_name=product.name,
                    price=product.price
                )

                db.session.add(order)

        db.session.commit()

        session["cart"] = []

    return redirect("/orders")

@app.route("/orders")
@login_required
def orders():

    user_orders = Order.query.filter_by(
        username=current_user.username
    ).all()

    return render_template(
        "orders.html",
        orders=user_orders
    )

@app.route("/admin")
@login_required
def admin():

    if current_user.role != "admin":
        return "Access Denied"

    products = Product.query.all()

    return render_template(
        "admin.html",
        products=products
    )

@app.route("/add_product", methods=["GET", "POST"])
@login_required
def add_product():

    if current_user.role != "admin":
        return "Access Denied"

    if request.method == "POST":

        name = request.form.get("name")

        price = request.form.get("price")

        description = request.form.get("description")

        image = request.form.get("image")

        product = Product(
            name=name,
            price=float(price),
            description=description,
            image=image
        )

        db.session.add(product)

        db.session.commit()

        return redirect("/admin")

    return render_template("add_product.html")

# Run app

@app.route("/api/products")
def api_products():

    products = Product.query.all()

    product_list = []

    for product in products:

        product_list.append({
            "id": product.id,
            "name": product.name,
            "price": product.price,
            "description": product.description
        })

    return jsonify(product_list)

@app.route("/api/orders")
@login_required
def api_orders():

    orders = Order.query.filter_by(
        username=current_user.username
    ).all()

    order_list = []

    for order in orders:

        order_list.append({
            "id": order.id,
            "product_name": order.product_name,
            "price": order.price
        })

    return jsonify(order_list)

if __name__ == "__main__":

    with app.app_context():

        db.create_all()

        # Add sample products only once
        if Product.query.count() == 0:

            product1 = Product(
                name="Laptop",
                price=50000,
                description="Powerful laptop",
                image="laptop.jpg"
            )

            product2 = Product(
                name="Shoes",
                price=2000,
                description="Running shoes",
                image="shoes.jpg"
            )

            product3 = Product(
                name="Smartphone",
                price=30000,
                description="Latest smartphone",
                image="phone.jpg"
            )

            db.session.add(product1)
            db.session.add(product2)
            db.session.add(product3)

            db.session.commit()

    app.run(debug=True)