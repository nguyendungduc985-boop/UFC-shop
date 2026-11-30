import os
import json
import requests
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Q
from store.models import Product


def format_vnd(val):
    return f"{int(val):,}".replace(",", ".") + "đ"


@csrf_exempt
def chat_api(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    try:
        data = json.loads(request.body.decode('utf-8'))
    except Exception:
        data = {}

    user_message = (data.get('message') or '').strip()
    if not user_message:
        return JsonResponse({'reply': 'Chào võ sĩ! Bạn cần tư vấn găng MMA, găng Boxing, bao cát hay kiểm tra tồn kho món nào?'})

    # Tìm sản phẩm liên quan trong DB để AI báo giá & tồn kho chính xác
    keywords = [w for w in user_message.lower().split() if len(w) >= 2]
    q_filter = Q()
    for kw in keywords[:6]:
        q_filter |= Q(name__icontains=kw) | Q(category__name__icontains=kw)

    matched_products = list(Product.objects.filter(q_filter)[:5]) if keywords else []
    if not matched_products:
        matched_products = list(Product.objects.order_by('-sold_count')[:4])

    catalog_lines = [
        f"- {p.name} | Giá: {format_vnd(p.price)} | Kho còn: {p.stock} | Link: /product/{p.slug}/"
        for p in matched_products
    ]
    catalog_context = "\n".join(catalog_lines)

    api_key = os.getenv('GEMINI_API_KEY', '').strip()
    if api_key:
        system_prompt = (
            "Bạn là Trợ lý AI chuyên nghiệp của UFC Shop (chuyên dụng cụ MMA, Boxing, Muay Thái, Gym). "
            "Hãy trả lời ngắn gọn, thân thiện bằng tiếng Việt, gợi ý sản phẩm phù hợp, báo giá có dấu chấm (VD: 1.650.000đ) "
            "và tình trạng tồn kho dựa trên danh sách sản phẩm thực tế sau:\n"
            f"{catalog_context}"
        )
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
        payload = {
            "contents": [
                {"parts": [{"text": f"{system_prompt}\n\nKhách hỏi: {user_message}"}]}
            ]
        }
        try:
            resp = requests.post(url, json=payload, timeout=15)
            if resp.ok:
                candidates = resp.json().get('candidates') or []
                if candidates:
                    parts = candidates[0].get('content', {}).get('parts') or []
                    reply_text = "".join(part.get('text', '') for part in parts).strip()
                    if reply_text:
                        return JsonResponse({
                            'reply': reply_text,
                            'products': [
                                {'name': p.name, 'price': format_vnd(p.price), 'stock': p.stock, 'url': f'/product/{p.slug}/'}
                                for p in matched_products[:3]
                            ]
                        })
        except Exception:
            pass

    # Fallback thông minh khi chưa cấu hình GEMINI_API_KEY trong .env
    lines = ["Mình tìm thấy các sản phẩm phù hợp đang có sẵn tại UFC Shop:"]
    for p in matched_products[:3]:
        status_txt = f"Còn {p.stock} sản phẩm" if p.stock > 0 else "Tạm hết hàng"
        lines.append(f"• {p.name} — {format_vnd(p.price)} ({status_txt})")
    return JsonResponse({
        'reply': "\n".join(lines),
        'products': [
            {'name': p.name, 'price': format_vnd(p.price), 'stock': p.stock, 'url': f'/product/{p.slug}/'}
            for p in matched_products[:3]
        ]
    })
