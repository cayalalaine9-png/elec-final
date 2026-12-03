class Customer: #inheritance
    """Parent class. Every customer type shares this structure."""
    def __init__(self, name):
        self.name = name            

    def calculate_discount(self, subtotal):
        return 0


class RegularCustomer(Customer):
    """Child class: pays full price."""
    def calculate_discount(self, subtotal):
        return 0 


class DiscountCustomer(Customer):
    """Child class: gets 10% off."""
    DISCOUNT_RATE = 0.10

    def calculate_discount(self, subtotal):
        return subtotal * self.DISCOUNT_RATE 


# Test: same method, different results (polymorphism)
if __name__ == "__main__": 
    customers = [RegularCustomer("Ana"), DiscountCustomer("Ben")]
    for customer in customers:
        print(customer.name, "discount:", customer.calculate_discount(200))