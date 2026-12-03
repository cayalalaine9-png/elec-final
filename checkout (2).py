from cart import Cart
from products import Product
from customers import RegularCustomer, DiscountCustomer 
from datetime import datetime
from barcodes import Barcode


class InsufficientPaymentError(Exception):
    """Raised when the payment is less than the total."""
    pass


class Checkout:
    _last_number = 0   # shared by all checkouts: the last transaction number used
    VAT_RATE = 0.12    # prices already include 12% VAT

    def __init__(self, cart, customer):
        self.cart = cart
        self.customer = customer
        self.amount_paid = 0
        self.change = 0
        self.transaction_number = None   # set only when the sale is completed
        self.completed_at = None

    @classmethod
    def _next_number(cls):
        cls._last_number += 1
        return cls._last_number

    @property
    def transaction_id(self):
        if self.transaction_number is None:
            return ""
        return f"TXN-{self.transaction_number:06d}"

    @property
    def barcode(self):
        """13-digit barcode for this sale: 201 + transaction number + check digit."""
        if self.transaction_number is None:
            return ""
        return Barcode.make("201" + f"{self.transaction_number:09d}")

    def subtotal(self):
        return self.cart.grand_total()

    def discount(self):
        # The customer object decides the discount (polymorphism)
        return self.customer.calculate_discount(self.subtotal())

    def total(self):
        return self.subtotal() - self.discount()

    def vatable_sales(self):
        """The sale amount before VAT. We take the VAT out of the total."""
        return round(self.total() / (1 + self.VAT_RATE), 2)

    def vat_amount(self):
        return round(self.total() - self.vatable_sales(), 2)

    def pay(self, amount):
        # 1. Make sure every item is still in stock before taking any money
        for item in self.cart.items:
            item.product.check_stock(item.quantity)

        # 2. Check the payment
        if amount < self.total():
            raise InsufficientPaymentError(
                f"Payment of P{amount} is not enough. Total is P{self.total()}."
            )
        self.amount_paid = amount
        self.change = amount - self.total()

        # 3. The sale is accepted, so take the items out of stock
        for item in self.cart.items:
            item.product.reduce_stock(item.quantity)

        # 4. Give the completed sale its number and time
        self.transaction_number = Checkout._next_number()
        self.completed_at = datetime.now()
        return self.change

    def receipt(self):
        lines = [f"Customer: {self.customer.name}"]
        for item in self.cart.items:
            lines.append(
                f"{item.product.name} x{item.quantity} = P{item.subtotal()}"
            )
        lines.append(f"Subtotal: P{self.subtotal()}")
        lines.append(f"Discount: P{self.discount()}")
        lines.append(f"Total: P{self.total()}")
        lines.append(f"Paid: P{self.amount_paid}")
        lines.append(f"Change: P{self.change}")
        return "\n".join(lines)


if __name__ == "__main__":
    cart = Cart()
    cart.add_item(Product("Rice", 55), 2)
    cart.add_item(Product("Soap", 30), 3)

    # Test 1: discount customer pays enough
    checkout = Checkout(cart, DiscountCustomer("Ben"))
    checkout.pay(200)
    print(checkout.receipt())

    # Test 2: payment too low
    print()
    try:
        Checkout(cart, RegularCustomer("Ana")).pay(100)
    except InsufficientPaymentError as error:
        print("Error:", error)