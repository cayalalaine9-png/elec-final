import math

from django.shortcuts import render, redirect
from django.contrib import messages
from products import get_catalog, OutOfStockError, find_product_by_barcode
from barcodes import InvalidBarcodeError, UnknownBarcodeError, BarcodeGenerator
from cart import Cart, InvalidQuantityError
from customers import RegularCustomer, DiscountCustomer
from checkout import Checkout, InsufficientPaymentError
from sales import history

STORE_NAME = "CTU Mini Mart"
STORE_OWNER = "Owned & Managed by CDIMOP iTech 6"


def build_cart(session):
    """Rebuilds a Cart object from the quantities saved in the session."""
    catalog = get_catalog()
    cart = Cart()
    for index, quantity in session.get("cart", {}).items():
        cart.add_item(catalog[int(index)], quantity)
    return cart


def build_customer(session):
    """Creates the right Customer object from the choice saved in the session."""
    name = session.get("customer_name", "").strip() or "Guest"
    if session.get("customer_type") == "discount":
        return DiscountCustomer(name)
    return RegularCustomer(name)


def page_context(request):
    """Everything the main page needs, built from the session."""
    cart = build_cart(request.session)
    customer = build_customer(request.session)
    products = get_catalog()

    # Unique category names, in order, for the filter buttons
    categories = []
    for product in products:
        if product.category not in categories:
            categories.append(product.category)

    # Pair each cart item with its product position, so the page can update it
    indexes = list(request.session.get("cart", {}).keys())
    lines = [{"index": i, "item": item} for i, item in zip(indexes, cart.items)]

    return {
        "store_name": STORE_NAME,
        "store_owner": STORE_OWNER,
        "products": products,
        "categories": categories,
        "lines": lines,
        "checkout": Checkout(cart, customer),
        "customer_name": request.session.get("customer_name", ""),
        "customer_type": request.session.get("customer_type", "regular"),
        "discount_percent": round(DiscountCustomer.DISCOUNT_RATE * 100),
    }


def catalog(request):
    return render(request, "pos/catalog.html", page_context(request))


def add_to_cart(request):
    if request.method == "POST":
        try:
            index = int(request.POST["product"])
            quantity = int(request.POST["quantity"])
            product = get_catalog()[index]

            saved = request.session.get("cart", {})
            new_total = saved.get(str(index), 0) + quantity
            Cart().add_item(product, quantity)   # quantity must be valid and in stock
            Cart().add_item(product, new_total)  # the combined amount must be in stock too

            saved[str(index)] = new_total
            request.session["cart"] = saved
            messages.success(request, f"Added {quantity} x {product.name}.")
        except (InvalidQuantityError, OutOfStockError) as error:
            messages.error(request, str(error))
        except ValueError:
            messages.error(request, "Quantity must be a whole number.")
        except (KeyError, IndexError):
            messages.error(request, "Invalid product selected.")
    return redirect("catalog")


def update_item(request):
    if request.method == "POST":
        try:
            index = int(request.POST["product"])
            quantity = int(request.POST["quantity"])
            product = get_catalog()[index]

            saved = request.session.get("cart", {})
            if quantity == 0:
                saved.pop(str(index), None)
                messages.success(request, f"Removed {product.name}.")
            else:
                Cart().add_item(product, quantity)  # the class checks the quantity
                saved[str(index)] = quantity
                messages.success(request, f"Updated {product.name} to {quantity}.")
            request.session["cart"] = saved
        except (InvalidQuantityError, OutOfStockError) as error:
            messages.error(request, str(error))
        except ValueError:
            messages.error(request, "Quantity must be a whole number.")
        except (KeyError, IndexError):
            messages.error(request, "Invalid product selected.")
    return redirect("catalog")


def set_customer(request):
    if request.method == "POST":
        request.session["customer_name"] = request.POST.get("name", "").strip()
        if request.POST.get("customer_type") == "discount":
            request.session["customer_type"] = "discount"
        else:
            request.session["customer_type"] = "regular"
        messages.success(request, "Customer updated.")
    return redirect("catalog")


def clear_cart(request):
    request.session["cart"] = {}
    return redirect("catalog")


def checkout_view(request):
    if request.method != "POST":
        return redirect("catalog")

    cart = build_cart(request.session)
    if not cart.items:
        messages.error(request, "Your order is empty.")
        return redirect("catalog")

    checkout = Checkout(cart, build_customer(request.session))
    try:
        payment = float(request.POST.get("payment", ""))
        if not math.isfinite(payment):   # blocks odd inputs like nan or inf
            raise ValueError
        checkout.pay(payment)            # the class checks the payment
    except ValueError:
        messages.error(request, "Payment must be a number.")
        return redirect("catalog")
    except InsufficientPaymentError as error:
        messages.error(request, str(error))
        return redirect("catalog")
    except OutOfStockError as error:
        messages.error(request, str(error))
        return redirect("catalog")

    history.record(checkout)  # keep the completed sale in the history

    # Sale complete: empty the order and reset the customer
    for key in ("cart", "customer_name", "customer_type"):
        request.session.pop(key, None)

    context = page_context(request)
    context["receipt"] = checkout  # the completed sale, shown as the receipt
    context["barcode_svg"] = BarcodeGenerator.svg(checkout.barcode)
    return render(request, "pos/catalog.html", context)


def sales_page(request):
    return render(request, "pos/sales.html", {
        "store_name": STORE_NAME,
        "sales": history.sales,
        "count": history.count,
        "revenue": history.total_revenue(),
    })


def scan_barcode(request):
    if request.method == "POST":
        try:
            index, product = find_product_by_barcode(request.POST.get("barcode", ""))

            saved = request.session.get("cart", {})
            new_total = saved.get(str(index), 0) + 1
            Cart().add_item(product, new_total)   # checks stock for the new total

            saved[str(index)] = new_total
            request.session["cart"] = saved
            messages.success(request, f"Scanned {product.name}.")
        except (InvalidBarcodeError, UnknownBarcodeError, OutOfStockError) as error:
            messages.error(request, str(error))
    return redirect("catalog")