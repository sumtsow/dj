from django import template

register = template.Library()

@register.filter(name='modulo')
def modulo(num, val):
    return num % val

@register.filter(name='getItem')
def getItem(d, key):
    return d.get(key, "")

@register.filter(name='count')
def count(lst):
    return len(lst)

@register.filter(name='count_by_cid')
def count_by_cid(items, val):
    if not items:
        return 0
    return sum(1 for item in items if isinstance(item, dict) and item.get('cid') == val)