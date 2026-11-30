import json
from collections import defaultdict
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.utils.text import slugify
from django.db.models import Sum
from store.models import Category, Product
from .models import Order


@staff_member_required(login_url='/accounts/login/')
def admin_dashboard(request):
    # Đồng bộ tham số period ('day', 'month', 'year') để nút bấm Theo Tháng đổi sang màu cam chuẩn xác
    period = request.GET.get('period', 'day').strip().lower()
    if period not in ('day', 'month', 'year'):
        period = 'day'

    valid_orders = Order.objects.exclude(status='cancelled')
    total_revenue = valid_orders.aggregate(total=Sum('total_amount'))['total'] or 0
    total_orders = Order.objects.count()
    total_products = Product.objects.count()
    low_stock_count = Product.objects.filter(stock__lte=15).count()

    # Gom doanh thu theo Ngày / Tháng / Năm
    grouped = defaultdict(lambda: {'revenue': 0, 'orders': 0})
    for o in valid_orders.order_by('created_at'):
        local_dt = o.created_at
        if period == 'day':
            key = local_dt.strftime('%d/%m/%Y')
        elif period == 'month':
            key = local_dt.strftime('Tháng %m/%Y')
        else:
            key = local_dt.strftime('Năm %Y')
        grouped[key]['revenue'] += o.total_amount
        grouped[key]['orders'] += 1

    revenue_rows = [
        {'label': k, 'revenue': v['revenue'], 'orders': v['orders']}
        for k, v in grouped.items()
    ]

    chart_labels = [r['label'] for r in revenue_rows]
    chart_values = [r['revenue'] for r in revenue_rows]

    # Tỷ trọng doanh thu theo danh mục cho biểu đồ tròn (Pie Chart)
    cat_revenue = defaultdict(int)
    for o in valid_orders.prefetch_related('items__product__category'):
        for it in o.items.all():
            cat_revenue[it.product.category.name] += it.subtotal

    pie_labels = list(cat_revenue.keys()) or ['Chưa có doanh thu']
    pie_values = list(cat_revenue.values()) or [1]

    categories = Category.objects.all()
    products = Product.objects.select_related('category').order_by('stock', '-id')
    orders = Order.objects.prefetch_related('items__product').order_by('-created_at')[:30]

    return render(request, 'admin_panel/dashboard.html', {
        'period': period,
        'total_revenue': total_revenue,
        'total_orders': total_orders,
        'total_products': total_products,
        'low_stock_count': low_stock_count,
        'revenue_rows': revenue_rows,
        'chart_labels_json': json.dumps(chart_labels, ensure_ascii=False),
        'chart_values_json': json.dumps(chart_values),
        'pie_labels_json': json.dumps(pie_labels, ensure_ascii=False),
        'pie_values_json': json.dumps(pie_values),
        'categories': categories,
        'products': products,
        'orders': orders,
    })


@staff_member_required(login_url='/accounts/login/')
def admin_add_product(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        cat_id = request.POST.get('category_id')
        price = int(request.POST.get('price', 0) or 0)
        original_price = int(request.POST.get('original_price', 0) or 0) or None
        stock = int(request.POST.get('stock', 10) or 10)
        is_flash_sale = request.POST.get('is_flash_sale') == 'on'
        image_url = request.POST.get('image_url', '').strip()
        image_file = request.FILES.get('image')
        description = request.POST.get('description', '').strip()

        if name and cat_id:
            category = get_object_or_404(Category, id=cat_id)
            base_slug = slugify(name) or 'ufc-product'
            slug = base_slug
            counter = 1
            while Product.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1

            Product.objects.create(
                category=category,
                name=name,
                slug=slug,
                price=price,
                original_price=original_price,
                stock=stock,
                is_flash_sale=is_flash_sale,
                image_url=image_url,
                image=image_file,
                description=description,
            )
            messages.success(request, f'Đã thêm sản phẩm "{name}" lên kệ hàng UFC Shop!')
    return redirect('custom_admin_dashboard')


@staff_member_required(login_url='/accounts/login/')
def admin_restock_product(request, product_id):
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)
        add_qty = int(request.POST.get('add_stock', 0) or 0)
        if add_qty > 0:
            product.stock += add_qty
            product.save()
            messages.success(request, f'Đã nhập thêm +{add_qty} cho "{product.name}" (Tổng kho: {product.stock}).')
    return redirect('custom_admin_dashboard')


@staff_member_required(login_url='/accounts/login/')
def admin_update_order_status(request, order_id):
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id)
        new_status = request.POST.get('status')
        if new_status in dict(Order.STATUS_CHOICES):
            order.status = new_status
            order.save()
            messages.success(request, f'Đã cập nhật trạng thái đơn #{order.id}.')
    return redirect('custom_admin_dashboard')


from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
from store.models import Product as StoreProduct

@require_POST
def admin_delete_product(request, product_id):
    if not request.user.is_authenticated or not request.user.is_staff:
        from django.shortcuts import redirect
        return redirect('/login/?next=/admin/')
    from django.shortcuts import redirect
    from django.contrib import messages
    product = get_object_or_404(StoreProduct, id=product_id)
    name = product.name
    try:
        product.delete()
        messages.success(request, f"Đã xóa sản phẩm '{name}' khỏi kệ hàng.")
    except Exception:
        product.stock = 0
        product.save()
        messages.warning(request, f"Sản phẩm '{name}' đã có trong lịch sử đơn hàng nên được đưa tồn kho về 0.")
    return redirect('/admin/?tab=products')
