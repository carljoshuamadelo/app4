from werkzeug.wrappers import Request, Response
from werkzeug.routing import Map, Rule
from werkzeug.exceptions import NotFound
from jinja2 import Environment, FileSystemLoader
import os
from werkzeug.middleware.shared_data import SharedDataMiddleware

# ------------------------
# Basic setup
# ------------------------
# When running locally, we don't need a prefix for URLs. The templates
# use `base_url` to construct links, so an empty string gives us paths like
# `/products` which work in development. For deployment you can override
# this value via an environment variable or configuration.
BASE_URL = ""  # local base URL

env = Environment(loader=FileSystemLoader("templates"))

def render(template, **context):
    context.update({
        "base_url": BASE_URL,        
    })
    return Response(
        env.get_template(template).render(**context),
        content_type="text/html"
    )

# ------------------------
# Routes
# ------------------------
url_map = Map([
    Rule("/", endpoint="home"),
    Rule("/products", endpoint="products"),
    Rule("/services", endpoint="services"),
    Rule("/about", endpoint="about"),
    Rule("/contact", endpoint="contact"),
    Rule("/register", endpoint="register", methods=["GET", "POST"]),
    Rule("/checkout", endpoint="checkout", methods=["POST"]),
])

# ------------------------
# View functions
# ------------------------
def home(request):
    product_items = [
        {"id": 1, "name": "House Blend", "brand": "Timplabrew", "price": "14.00", "stock": "Fresh", "image": "product1.png"},
        {"id": 2, "name": "Single Origin Espresso", "brand": "Timplabrew", "price": "18.00", "stock": "Fresh", "image": "product2.png"},
        {"id": 3, "name": "Cold Brew Pitcher", "brand": "Timplabrew", "price": "22.00", "stock": "Local", "image": "product3.png"}
    ]
    service_items = [
        {"name": "Barista Workshop", "price": "50.00", "duration": "2 Hours"},
        {"name": "Coffee Cupping", "price": "35.00", "duration": "1 Hour"},
        {"name": "Private Event Catering", "price": "By Request", "duration": "Varies"}
    ]
    return render("home.html", title="Timplabrew", product_items=product_items, service_items=service_items)

# ------------------------
def products(request):

    product_items = [
        {
            "id": 1,
            "name": "Gaming Laptop",
            "brand": "Dell",
            "price": 1500,
            "stock": 10
        },
        {
            "id": 2,
            "name": "Mechanical Keyboard",
            "brand": "Logitech",
            "price": 120,
            "stock": 25
        }]
    return render("products.html", title="Products", message="Check out our products!", product_items = product_items)


def services(request):
    service_items = [
        {
            "name": "Web Development",
            "description": "Custom web applications and websites",
            "price": 5000,
            "duration": "4-8 weeks",
            "availability": "Available"
        },
        {
            "name": "Consulting",
            "description": "Technical consulting and architecture",
            "price": 150,
            "duration": "Per hour",
            "availability": "Available"
        }
    ]
    return render("services.html", title="Services", message="Our professional services!", service_items = service_items)


def about(request):
    return render("aboutus.html", title="About Us", message="Learn more about our company!")


def contact(request):
    return render("contact.html", title="Contact Us", message="Get in touch with us!")


def register(request):
    error = None
    success = None

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()

        if not email or not password:
            error = "All fields are required."
        else:
            success = f"Welcome, {email}! You are registered."

    return render("register.html", error=error, success=success)

# ------------------------
def checkout(request):
    import json

    name    = request.form.get("name", "").strip()
    email   = request.form.get("email", "").strip()
    phone   = request.form.get("phone", "").strip()
    address = request.form.get("address", "").strip()
    pickup  = request.form.get("pickup", "off") == "on"
    cart_json = request.form.get("cart_data", "{}")

    try:
        cart = json.loads(cart_json)
    except Exception:
        cart = {}

    items = []
    total = 0.0
    for item_id, item in cart.items():
        subtotal = float(item["price"]) * int(item["qty"])
        total += subtotal
        items.append({
            "name":     item["name"],
            "qty":      item["qty"],
            "price":    "{:.2f}".format(float(item["price"])),
            "subtotal": "{:.2f}".format(subtotal),
        })

    return render(
        "checkout.html",
        title="Order Confirmed",
        name=name,
        email=email,
        phone=phone,
        address=address,
        pickup=pickup,
        items=items,
        total="{:.2f}".format(total),
    )

# ------------------------
# WSGI app
# ------------------------
@Request.application
def app(request):
    adapter = url_map.bind_to_environ(request.environ)

    try:
        endpoint, values = adapter.match()
        return globals()[endpoint](request, **values)
    except NotFound:
        return Response("404 Not Found", status=404)

app = SharedDataMiddleware(app, {
    '/static':  os.path.join(os.path.dirname(__file__), 'static'),
    '/img':     os.path.join(os.path.dirname(__file__), 'img'),
})

# ------------------------
# run standalone server
# ------------------------
if __name__ == '__main__':
    from werkzeug.serving import run_simple
    print('Starting development server on http://localhost:5000')
    run_simple('localhost', 5000, app, use_debugger=True, use_reloader=True)

