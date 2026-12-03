from django.urls import path
from . import views

urlpatterns = [
    path("", views.catalog, name="catalog"),
    path("add/", views.add_to_cart, name="add_to_cart"),
    path("update/", views.update_item, name="update_item"),
    path("customer/", views.set_customer, name="set_customer"),
    path("clear/", views.clear_cart, name="clear_cart"),
    path("checkout/", views.checkout_view, name="checkout"),
    path("sales/", views.sales_page, name="sales"),
    path("scan/", views.scan_barcode, name="scan_barcode"),
]