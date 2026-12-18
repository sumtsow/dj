from django import template

register = template.Library()

@register.filter(name='modulo')
def modulo(num, val):
    return num % val

@register.filter(name='getItem')
def getItem(d, key):
    return d.get(key, "")

#@register.filter(name='get_mark')
#def get_mark(param):
#    return __self__.filter(lesson_id=param.lid, cadet_id=param.cid)