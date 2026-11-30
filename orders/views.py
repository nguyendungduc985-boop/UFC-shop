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
