from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from orders import admin_views

urlpatterns = [
    # Khu quản trị riêng /admin/ theo yêu cầu
    path('admin/', admin_views.admin_dashboard, name='custom_admin_dashboard'),
    path('admin/products/add/', admin_views.admin_add_product, name='custom_admin_add_product'),
    path('admin/products/<int:product_id>/delete/', admin_views.admin_delete_product, name='admin_delete_product'),
    path('admin/products/<int:product_id>/restock/', admin_views.admin_restock_product, name='custom_admin_restock'),
    path('admin/orders/<int:order_id>/status/', admin_views.admin_update_order_status, name='custom_admin_order_status'),
    path('django-admin/', admin.site.urls),

    path('', include('store.urls')),
    path('orders/', include('orders.urls')),
    path('chat/', include('chat.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
