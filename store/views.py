from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.db.models import Avg
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from .models import Category, Product, ProductReview


def home(request):
    categories = Category.objects.all()
    # Đúng 10 sản phẩm Flash Sale -> chia 2 hàng x 5 cột khít nhau, không còn khoảng trắng
    flash_sales = Product.objects.filter(is_flash_sale=True, stock__gt=0).order_by('-sold_count', '-id')[:10]

    products_qs = Product.objects.all()
    cat_slug = request.GET.get('category', '').strip()
    q = request.GET.get('q', '').strip()
    sort = request.GET.get('sort', 'popular').strip()

    if cat_slug:
        products_qs = products_qs.filter(category__slug=cat_slug)
    if q:
        products_qs = products_qs.filter(name__icontains=q)

    if sort == 'newest':
        products_qs = products_qs.order_by('-id')
    elif sort == 'price_asc':
        products_qs = products_qs.order_by('price')
    elif sort == 'price_desc':
        products_qs = products_qs.order_by('-price')
    else:
        products_qs = products_qs.order_by('-sold_count', '-id')

    # Phân trang 15 sản phẩm / trang (3 hàng x 5 cột) -> có các nút trang 1, 2, 3...
    paginator = Paginator(products_qs, 15)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    return render(request, 'store/home.html', {
        'categories': categories,
        'flash_sales': flash_sales,
        'products': page_obj,
        'page_obj': page_obj,
        'selected_category': cat_slug,
        'search_query': q,
        'current_sort': sort,
    })


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)

    if request.method == 'POST' and request.POST.get('action') == 'submit_review':
        if not request.user.is_authenticated:
            messages.warning(request, 'Vui lòng đăng nhập để gửi đánh giá sản phẩm.')
            return redirect(f"/accounts/login/?next={request.path}")

        try:
            rating = int(request.POST.get('rating', 5))
        except ValueError:
            rating = 5
        rating = max(1, min(5, rating))
        variant_info = request.POST.get('variant_info', 'Phân loại: Tiêu chuẩn').strip() or 'Phân loại: Tiêu chuẩn'
        comment = request.POST.get('comment', '').strip()

        if comment:
            ProductReview.objects.create(
                product=product,
                user=request.user,
                reviewer_name=request.user.get_full_name() or request.user.username,
                rating=rating,
                variant_info=variant_info,
                comment=comment,
            )
            messages.success(request, 'Cảm ơn bạn đã gửi đánh giá sản phẩm!')
        return redirect(f"{request.path}#reviews-section")

    reviews = product.reviews.all()
    avg_rating = reviews.aggregate(avg=Avg('rating'))['avg'] or 4.9
    related_products = Product.objects.filter(category=product.category).exclude(id=product.id)[:5]

    return render(request, 'store/product_detail.html', {
        'product': product,
        'reviews': reviews,
        'avg_rating': round(avg_rating, 1),
        'review_count': reviews.count(),
        'related_products': related_products,
    })


def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Chào mừng {user.username} gia nhập UFC Shop!')
            return redirect('store:home')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})
