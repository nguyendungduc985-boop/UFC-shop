from django.core.management.base import BaseCommand
from django.utils.text import slugify
from django.apps import apps
from store.models import Category, Product

class Command(BaseCommand):
    help = 'Nạp 20 sản phẩm UFC / Võ thuật / Gym với 20 ảnh riêng biệt'

    def handle(self, *args, **kwargs):
        categories_data = [
            ('Găng Tay Thi Đấu', 'gang-tay-thi-dau'),
            ('Đồ Bảo Hộ Võ Thuật', 'do-bao-ho-vo-thuat'),
            ('Trang Phục Tập Luyện', 'trang-phuc-tap-luyen'),
            ('Bao Cát & Đích Đấm', 'bao-cat-dich-dam'),
            ('Phụ Kiện & Thể Lực', 'phu-kien-the-luc'),
        ]
        cats = {}
        for name, slug in categories_data:
            cat, _ = Category.objects.get_or_create(slug=slug, defaults={'name': name})
            cats[slug] = cat

        products_data = [
            ('Găng Tay MMA UFC Official Fight Gloves', 'gang-tay-thi-dau', 1850000, 2200000, 25, 142,
             'https://images.unsplash.com/photo-1549719386-74dfcbf7dbed?auto=format&fit=crop&w=800&q=80',
             'Găng thi đấu hở ngón chuẩn lồng bát giác UFC, da tổng hợp cao cấp, đệm gel chống sốc khớp ngón tay.',
             ['S', 'M', 'L', 'XL'], ['Đen']),
            ('Găng Boxing Venum Challenger 3.0', 'gang-tay-thi-dau', 1490000, 1790000, 30, 98,
             'https://images.unsplash.com/photo-1591117207239-788bf8de6c3b?auto=format&fit=crop&w=800&q=80',
             'Găng đấm bốc 3 lớp đệm mút mật độ cao, thoáng khí lòng bàn tay, bảo vệ cổ tay tối đa khi sparring.',
             ['10oz', '12oz', '14oz', '16oz'], ['Đen/Vàng', 'Đỏ/Đen']),
            ('Găng Muay Thái Fairtex BGV1 Da Thật', 'gang-tay-thi-dau', 2350000, 2650000, 18, 76,
             'https://images.unsplash.com/photo-1615117972428-28de67cda58a?auto=format&fit=crop&w=800&q=80',
             'Thủ công từ Thái Lan bằng da bò nguyên tấm, form ôm gọn tay chuyên trị đòn chỏ và clinch.',
             ['10oz', '12oz', '14oz'], ['Đen', 'Trắng', 'Xanh Navy']),
            ('Găng Đấm Bao Cát Everlast Pro Style', 'gang-tay-thi-dau', 890000, 1150000, 40, 210,
             'https://images.unsplash.com/photo-1583473848882-f9a5bc7fd2ee?auto=format&fit=crop&w=800&q=80',
             'Găng chuyên dụng đánh bao nặng, khóa dán cổ tay bản rộng chống lật cổ tay.',
             ['M', 'L', 'XL'], ['Đen', 'Đỏ']),

            ('Mũ Bảo Hộ Đầu Boxing & MMA RDX Kara', 'do-bao-ho-vo-thuat', 1250000, 1500000, 22, 64,
             'https://images.unsplash.com/photo-1517438322307-e67111335449?auto=format&fit=crop&w=800&q=80',
             'Bảo vệ toàn diện vùng thái dương, gò má và cằm với lớp lót gel triệt tiêu xung lực.',
             ['M', 'L'], ['Đen', 'Đỏ']),
            ('Giáp Bảo Hộ Ống Quyển Venum Kontact', 'do-bao-ho-vo-thuat', 1390000, 1650000, 28, 89,
             'https://images.unsplash.com/photo-1599058917212-d750089bc07e?auto=format&fit=crop&w=800&q=80',
             'Bảo vệ ống đồng và mu bàn chân khi đá thấp (low-kick), dây đai Velcro kép không xê dịch.',
             ['S', 'M', 'L', 'XL'], ['Đen', 'Trắng/Đen']),
            ('Bảo Hộ Răng 2 Lớp Gel UFC Mouthguard', 'do-bao-ho-vo-thuat', 290000, 380000, 60, 315,
             'https://images.unsplash.com/photo-1579758629938-03607ccdbaba?auto=format&fit=crop&w=800&q=80',
             'Đúc theo khuôn răng bằng nước nóng, rãnh thở thông minh giúp hít thở sâu ngay cả khi ngậm chặt.',
             ['Free Size'], ['Đen', 'Trong Suốt', 'Đỏ']),
            ('Băng Bảo Vệ Khớp Gối & Cổ Chân MMA', 'do-bao-ho-vo-thuat', 350000, 450000, 45, 130,
             'https://images.unsplash.com/photo-1571019614242-c5c5dee9f50b?auto=format&fit=crop&w=800&q=80',
             'Vải co giãn 4 chiều giữ ấm khớp gối, giảm chấn thương khi vật (takedown) và di chuyển tốc độ cao.',
             ['M', 'L'], ['Đen']),

            ('Quần Short MMA UFC Venum Fight Week', 'trang-phuc-tap-luyen', 950000, 1200000, 35, 184,
             'https://images.unsplash.com/photo-1517836357463-d25dfeac3438?auto=format&fit=crop&w=800&q=80',
             'Vải microfiber siêu nhẹ xẻ tà cao giúp tung cú đá cao (high-kick) không vướng víu.',
             ['S', 'M', 'L', 'XL'], ['Đen/Vàng', 'Đen/Đỏ']),
            ('Áo Rashguard Dài Tay Nén Cơ BJJ & MMA', 'trang-phuc-tap-luyen', 780000, 950000, 40, 152,
             'https://images.unsplash.com/photo-1581009146145-b5ef050c2e1e?auto=format&fit=crop&w=800&q=80',
             'Công nghệ vải nén giữ nhiệt cơ bắp, chống trầy xước da khi tập địa chiến (grappling).',
             ['S', 'M', 'L', 'XL'], ['Đen', 'Xám Titan']),
            ('Quần Muay Thái Satin Thêu Rồng Truyền Thống', 'trang-phuc-tap-luyen', 620000, 790000, 32, 119,
             'https://images.unsplash.com/photo-1526506118085-60ce8714f8c5?auto=format&fit=crop&w=800&q=80',
             'Chất liệu lụa satin bóng mượt, đai lưng thun 8 đường chỉ chắc chắn.',
             ['M', 'L', 'XL'], ['Đỏ/Vàng', 'Đen/Trắng']),
            ('Áo Hoodie Tập Luyện UFC Performance', 'trang-phuc-tap-luyen', 1150000, 1450000, 20, 67,
             'https://images.unsplash.com/photo-1556821840-3a63f95609a7?auto=format&fit=crop&w=800&q=80',
             'Áo khoác ép cân và giữ ấm trước giờ lên đài, chất nỉ thoáng mồ hôi.',
             ['M', 'L', 'XL'], ['Đen', 'Xám']),

            ('Bao Cát Treo Hạng Nặng 1m5 Da PU 4 Lớp', 'bao-cat-dich-dam', 2190000, 2690000, 12, 54,
             'https://images.unsplash.com/photo-1517438476312-10d79c077509?auto=format&fit=crop&w=800&q=80',
             'Bao cát nhồi sẵn trọng lượng 45kg kèm xích treo xoay 360 độ chống xoắn dây.',
             ['1m5 - 45kg', '1m8 - 60kg'], ['Đen']),
            ('Đích Đá Cong Muay Thái Pad Đôi Chuyên Nghiệp', 'bao-cat-dich-dam', 1190000, 1450000, 20, 81,
             'https://images.unsplash.com/photo-1552072092-7f9b8d63efcb?auto=format&fit=crop&w=800&q=80',
             'Đệm mút dày 10cm chịu lực đá tống và lên gối cực nặng, tay cầm tán đinh thép.',
             ['1 Cặp'], ['Đen/Đỏ']),
            ('Lăm Pơ Đấm Bốc Cong Focus Mitts Siêu Nhẹ', 'bao-cat-dich-dam', 790000, 980000, 26, 108,
             'https://images.unsplash.com/photo-1595078475328-1ab05d0a6a0e?auto=format&fit=crop&w=800&q=80',
             'Thiết kế lòng bàn tay có bóng đệm hỗ trợ HLV bắt đòn phản xạ tốc độ cao.',
             ['1 Cặp'], ['Đen/Vàng']),
            ('Bóng Phản Xạ 2 Đầu Dây Đàn Hồi Boxing', 'bao-cat-dich-dam', 490000, 650000, 35, 145,
             'https://images.unsplash.com/photo-1574680096145-d05b474e2155?auto=format&fit=crop&w=800&q=80',
             'Luyện độ chính xác, nhịp điệu và phản xạ né đòn ngay tại nhà.',
             ['Standard'], ['Đỏ/Đen']),

            ('Băng Quấn Tay Cotton Co Giãn 4.5m UFC', 'phu-kien-the-luc', 180000, 250000, 80, 420,
             'https://images.unsplash.com/photo-1590556409324-aa1d726e5c3c?auto=format&fit=crop&w=800&q=80',
             'Bản rộng 5cm dài 4.5m có vòng xỏ ngón cái và khóa dán Velcro bảo vệ xương bàn tay.',
             ['4.5m'], ['Đen', 'Đỏ', 'Trắng', 'Vàng']),
            ('Dây Nhảy Tốc Độ Lõi Thép Bạc Đạn Boxing', 'phu-kien-the-luc', 260000, 340000, 55, 265,
             'https://images.unsplash.com/photo-1598289431512-b97b0917affc?auto=format&fit=crop&w=800&q=80',
             'Tay cầm nhôm CNC chống trượt, vòng bi xoay mượt hỗ trợ nhảy double-under cardio.',
             ['3m'], ['Đen', 'Bạc']),
            ('Tạ Ấm Gang Đúc Kettlebell Tập Core & Lực Đấm', 'phu-kien-the-luc', 690000, 850000, 24, 92,
             'https://images.unsplash.com/photo-1517963879433-6ad2b056d712?auto=format&fit=crop&w=800&q=80',
             'Sơn tĩnh điện nhám bám tay, rèn sức mạnh bùng nổ hông và vai cho võ sĩ.',
             ['8kg', '12kg', '16kg'], ['Đen Nhám']),
            ('Con Lăn Tập Cơ Bụng 4 Bánh Tự Hồi Lực', 'phu-kien-the-luc', 390000, 520000, 38, 178,
             'https://images.unsplash.com/photo-1540497077202-7c8a3999166f?auto=format&fit=crop&w=800&q=80',
             'Lò xo trợ lực tự thu về, đệm khuỷu tay dày giúp siết cơ bụng 6 múi chịu đòn.',
             ['Standard'], ['Đen/Đỏ']),
        ]

        # Tự tìm model biến thể nếu có trong app store (ví dụ Variant / ProductVariant)
        variant_model = None
        for m in apps.get_app_config('store').get_models():
            if m not in (Category, Product):
                variant_model = m
                break

        p_fields = [f.name for f in Product._meta.fields]
        created_count = 0

        for idx, (name, cat_slug, price, orig_price, stock, sold, img_url, desc, sizes, colors) in enumerate(products_data, 1):
            slug = slugify(name)
            defaults = {
                'category': cats[cat_slug],
                'name': name,
                'price': price,
                'stock': stock,
                'description': desc,
            }
            if 'original_price' in p_fields:
                defaults['original_price'] = orig_price
            if 'sold_count' in p_fields:
                defaults['sold_count'] = sold
            if 'image_url' in p_fields:
                defaults['image_url'] = img_url
            if 'image' in p_fields and 'image_url' not in p_fields:
                defaults['image'] = img_url
            if 'is_flash_sale' in p_fields:
                defaults['is_flash_sale'] = (idx % 3 == 0)
            if 'sizes' in p_fields:
                defaults['sizes'] = ','.join(sizes)
            if 'colors' in p_fields:
                defaults['colors'] = ','.join(colors)

            product, created = Product.objects.update_or_create(slug=slug, defaults=defaults)
            if created:
                created_count += 1

            if variant_model is not None:
                v_fields = [f.name for f in variant_model._meta.fields]
                fk_name = next((f.name for f in variant_model._meta.fields if f.related_model == Product), None)
                if fk_name and not variant_model.objects.filter(**{fk_name: product}).exists():
                    for s in sizes:
                        for c in colors[:2]:
                            v_kwargs = {fk_name: product}
                            if 'size' in v_fields:
                                v_kwargs['size'] = s
                            if 'color' in v_fields:
                                v_kwargs['color'] = c
                            if 'stock' in v_fields:
                                v_kwargs['stock'] = max(5, stock // (len(sizes) * len(colors[:2])))
                            variant_model.objects.create(**v_kwargs)

        self.stdout.write(self.style.SUCCESS(f'Hoàn tất: Hiện có {Product.objects.count()} sản phẩm (thêm mới {created_count} món) với 20 ảnh riêng!'))
