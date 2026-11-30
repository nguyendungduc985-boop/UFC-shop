from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('track/<str:order_code>/', views.order_tracking_view, name='order_tracking'),
    path('cart/', views.cart_detail, name='cart_detail'),
    path('add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('remove/<int:item_id>/', views.remove_cart_item, name='remove_cart_item'),
    path('checkout/', views.checkout, name='checkout'),
    path('my-orders/', views.my_orders, name='my_orders'),
]
