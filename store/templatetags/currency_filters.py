from django import template

register = template.Library()


@register.filter(name='vnd')
def vnd(value):
    if value is None or value == '':
        return '0đ'
    try:
        num = int(float(value))
        return f"{num:,}".replace(",", ".") + "đ"
    except (ValueError, TypeError):
        return f"{value}đ"
