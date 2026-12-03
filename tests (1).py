from products import Product, InvalidPriceError, OutOfStockError, get_catalog, find_product_by_barcode
from barcodes import Barcode, BarcodeGenerator
from cart import Cart, InvalidQuantityError
from customers import RegularCustomer, DiscountCustomer
from checkout import Checkout, InsufficientPaymentError
from sales import SalesHistory, IncompleteSaleError


def over_stock():
    Cart().add_item(Product("Rice", 55, stock=5), 6)


def stock_after_sale():
    rice = Product("Rice", 55, stock=10)
    cart = Cart()
    cart.add_item(rice, 3)
    Checkout(cart, RegularCustomer("Ana")).pay(165)
    return f"stock={rice.stock}"


def stock_after_failed_payment():
    rice = Product("Rice", 55, stock=10)
    cart = Cart()
    cart.add_item(rice, 3)
    try:
        Checkout(cart, RegularCustomer("Ana")).pay(100)
    except InsufficientPaymentError:
        pass
    return f"stock={rice.stock}"


def paid_checkout(name, price, quantity):
    cart = Cart()
    cart.add_item(Product(name, price), quantity)
    checkout = Checkout(cart, RegularCustomer("Ana"))
    checkout.pay(price * quantity)
    return checkout


def consecutive_numbers():
    first = paid_checkout("Rice", 55, 1)
    second = paid_checkout("Soap", 30, 1)
    return f"consecutive={second.transaction_number == first.transaction_number + 1}"


def history_totals():
    history = SalesHistory()
    history.record(paid_checkout("Rice", 55, 2))
    history.record(paid_checkout("Soap", 30, 1))
    return f"count={history.count}, revenue={history.total_revenue()}"


def record_unpaid_sale():
    cart = Cart()
    cart.add_item(Product("Rice", 55), 1)
    SalesHistory().record(Checkout(cart, RegularCustomer("Ana")))


def run_test(number, name, test_input, expected, function):
    """Runs one test and prints Input, Expected, Actual, and Result."""
    try:
        actual = function()
    except Exception as error:
        actual = f"{type(error).__name__}: {error}"
    result = "PASS" if str(actual) == str(expected) else "FAIL"
    print(f"Test {number}: {name}")
    print(f"  Input:    {test_input}")
    print(f"  Expected: {expected}")
    print(f"  Actual:   {actual}")
    print(f"  Result:   {result}\n")


def make_cart():
    cart = Cart()
    cart.add_item(Product("Rice", 55), 2)
    cart.add_item(Product("Soap", 30), 3)
    return cart


def normal_checkout():
    checkout = Checkout(make_cart(), DiscountCustomer("Ben"))
    checkout.pay(200)
    return f"total={checkout.total()}, change={checkout.change}"


def zero_quantity():
    Cart().add_item(Product("Rice", 55), 0)


def negative_price():
    Product("Candy", -5)


def exact_payment():
    checkout = Checkout(make_cart(), RegularCustomer("Ana"))
    checkout.pay(200)
    return f"total={checkout.total()}, change={checkout.change}"


def compare_customers():
    subtotal = make_cart().grand_total()
    regular = RegularCustomer("Ana").calculate_discount(subtotal)
    discounted = DiscountCustomer("Ben").calculate_discount(subtotal)
    return f"Regular={regular}, Discount={discounted}"


def low_payment():
    Checkout(make_cart(), RegularCustomer("Ana")).pay(100)


def known_check_digit():
    return f"check_digit={Barcode.check_digit('400638133393')}"


def scan_known_product():
    position, product = find_product_by_barcode(get_catalog()[0].barcode)
    return product.name


def scan_unknown_barcode():
    find_product_by_barcode(Barcode.make("200999999999"))


def scan_bad_check_digit():
    find_product_by_barcode("2000000000010")


def barcode_bits():
    bits = BarcodeGenerator.bits("2010000000014")
    return f"length={len(bits)}, start={bits[:3]}, end={bits[-3:]}, middle={bits[45:50]}"


def transaction_barcode():
    checkout = Checkout(Cart(), RegularCustomer("Ana"))
    checkout.transaction_number = 1
    return checkout.barcode


def draw_bad_barcode():
    BarcodeGenerator.svg("123")


def vat_breakdown():
    cart = Cart()
    cart.add_item(Product("Item", 112), 1)
    checkout = Checkout(cart, RegularCustomer("Ana"))
    return f"vatable={checkout.vatable_sales()}, vat={checkout.vat_amount()}"


def count_items():
    cart = make_cart()
    return f"pieces={cart.item_count}, lines={len(cart.items)}"


def vat_with_discount():
    checkout = Checkout(make_cart(), DiscountCustomer("Ben"))
    parts = checkout.vatable_sales() + checkout.vat_amount()
    return f"adds_up={round(parts, 2) == checkout.total()}"


run_test(1, "Normal operation",
         "2 Rice + 3 Soap, DiscountCustomer pays P200",
         "total=180.0, change=20.0", normal_checkout)

run_test(2, "Invalid input (quantity)",
         "Add Rice with quantity 0",
         "InvalidQuantityError: Quantity must be at least 1.", zero_quantity)

run_test(3, "Invalid input (price)",
         "Create Candy with price -5",
         "InvalidPriceError: Price must be greater than zero.", negative_price)

run_test(4, "Boundary (exact payment)",
         "RegularCustomer pays exactly P200 for a P200 total",
         "total=200, change=0", exact_payment)

run_test(5, "Polymorphism",
         "Same P200 subtotal for RegularCustomer and DiscountCustomer",
         "Regular=0, Discount=20.0", compare_customers)

run_test(6, "Exception handling",
         "RegularCustomer pays P100 for a P200 total",
         "InsufficientPaymentError: Payment of P100 is not enough. Total is P200.",
         low_payment)
run_test(7, "Out of stock",
         "Add 6 Rice when only 5 are in stock",
         "OutOfStockError: Only 5 Rice left in stock.", over_stock)

run_test(8, "Stock reduced after a sale",
         "Buy 3 Rice (stock 10), pay exactly P165",
         "stock=7", stock_after_sale)

run_test(9, "Rejected payment keeps stock",
         "Buy 3 Rice (stock 10), pay only P100",
         "stock=10", stock_after_failed_payment)
run_test(10, "Transaction numbers",
         "Complete two sales in a row",
         "consecutive=True", consecutive_numbers)

run_test(11, "Sales history totals",
         "Record a P110 sale and a P30 sale",
         "count=2, revenue=140", history_totals)

run_test(12, "Unfinished sale rejected",
         "Record a sale that was never paid",
         "IncompleteSaleError: Only completed sales can be recorded.",
         record_unpaid_sale)

run_test(13, "Barcode check digit",
         "Check digit for the sample code 400638133393",
         "check_digit=1", known_check_digit)

run_test(14, "Scan a known barcode",
         "Look up the first product's barcode",
         "Rice (1 kg)", scan_known_product)

run_test(15, "Unknown barcode",
         "Scan a valid code that no product has",
         f"UnknownBarcodeError: No product has the barcode {Barcode.make('200999999999')}.",
         scan_unknown_barcode)

run_test(16, "Wrong check digit",
         "Scan 2000000000010 (last digit should be 5)",
         "InvalidBarcodeError: Barcode check digit is wrong.", scan_bad_check_digit)

run_test(17, "Barcode drawing",
         "Draw 2010000000014 and check its 95 bars and guard patterns",
         "length=95, start=101, end=101, middle=01010", barcode_bits)

run_test(18, "Transaction barcode",
         "Transaction number 1",
         "2010000000014", transaction_barcode)

run_test(19, "Bad barcode rejected",
         "Draw the code 123",
         "InvalidBarcodeError: Barcode must be exactly 13 digits.", draw_bad_barcode)

run_test(20, "VAT breakdown",
         "A P112 total that already includes 12% VAT",
         "vatable=100.0, vat=12.0", vat_breakdown)

run_test(21, "Number of items",
         "2 Rice + 3 Soap",
         "pieces=5, lines=2", count_items)

run_test(22, "VAT with a discount",
         "Discount customer pays for 2 Rice + 3 Soap",
         "adds_up=True", vat_with_discount)