from urllib.parse import quote
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from store.models import Product
from .models import CartItem, Order, OrderItem


@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    qty = int(request.POST.get('quantity', 1))
    qty = max(1, min(qty, max(1, product.stock)))

    item, created = CartItem.objects.get_or_create(user=request.user, product=product)
    if not created:
        item.quantity = min(product.stock, item.quantity + qty)
    else:
        item.quantity = qty
    item.save()

    messages.success(request, f'Đã thêm "{product.name}" vào giỏ hàng.')
    if request.POST.get('action') == 'buy_now':
        return redirect('orders:cart_detail')
    return redirect('store:product_detail', slug=product.slug)


@login_required
def cart_detail(request):
    items = CartItem.objects.filter(user=request.user).select_related('product')
    total = sum(i.subtotal for i in items)
    return render(request, 'orders/cart.html', {'items': items, 'total': total})


@login_required
def remove_cart_item(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, user=request.user)
    item.delete()
    return redirect('orders:cart_detail')


@login_required
def checkout(request):
    items = CartItem.objects.filter(user=request.user).select_related('product')
    if not items.exists():
        messages.warning(request, 'Giỏ hàng của bạn đang trống.')
        return redirect('store:home')

    total = sum(i.subtotal for i in items)
    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip() or request.user.username
        phone = request.POST.get('phone', '').strip()
        address = request.POST.get('address', '').strip()

        order = Order.objects.create(
            user=request.user,
            full_name=full_name,
            phone=phone,
            address=address,
            total_amount=total,
            status='pending',
        )
        for item in items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price,
            )
            item.product.stock = max(0, item.product.stock - item.quantity)
            item.product.sold_count += item.quantity
            item.product.save()

        items.delete()
        messages.success(request, f'Đặt hàng thành công! Mã đơn #{order.id}.')
        return redirect('orders:my_orders')

    return render(request, 'orders/checkout.html', {'items': items, 'total': total})


@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).prefetch_related('items__product')
    return render(request, 'orders/my_orders.html', {'orders': orders})


@login_required
def order_tracking_view(request, order_code):
    order = get_object_or_404(Order, order_code=order_code, user=request.user)
    items = order.items.all()

    status_steps = [
        {
            'key': 'pending',
            'title': 'Đơn hàng đã đặt',
            'desc': 'Hệ thống đã tiếp nhận đơn hàng và giữ tồn kho cho bạn.',
            'location': 'Hệ thống UFC Shop Online',
            'done': order.status in ['pending', 'confirmed', 'shipping', 'completed'],
        },
        {
            'key': 'confirmed',
            'title': 'Shop đang chuẩn bị hàng',
            'desc': 'Nhân viên kho UFC Shop đã xác nhận, đóng gói dụng cụ và bàn giao đơn vị vận chuyển.',
            'location': 'Kho tổng UFC Shop — Đà Nẵng',
            'done': order.status in ['confirmed', 'shipping', 'completed'],
        },
        {
            'key': 'shipping',
            'title': 'Đang giao hàng',
            'desc': 'Bưu tá đang trên đường giao kiện hàng tới địa chỉ của bạn. Vui lòng chú ý điện thoại.',
            'location': f'Đang trung chuyển tới: {order.address}',
            'done': order.status in ['shipping', 'completed'],
        },
        {
            'key': 'completed',
            'title': 'Giao hàng thành công',
            'desc': 'Kiện hàng đã được giao thành công tới người nhận.',
            'location': order.address,
            'done': order.status == 'completed',
        },
    ]

    # Tạo link ảnh VietQR động chứa chính xác số tiền và mã đơn hàng
    amount = int(order.total_amount)
    add_info = quote(f"THANH TOAN {order.order_code}")
    account_name = quote("NGUYEN DUC DUNG")
    vietqr_url = (
        f"https://img.vietqr.io/image/MB-0905123456-compact2.png"
        f"?amount={amount}&addInfo={add_info}&accountName={account_name}"
    )

    return render(request, 'orders/tracking.html', {
        'order': order,
        'items': items,
        'status_steps': status_steps,
        'vietqr_url': vietqr_url,
    })
