from django import template

register = template.Library()

@register.filter

#def get_mark(param):
#    return __self__.filter(lesson_id=param.lid, cadet_id=param.cid)

def modulo(num, val):
    return num % val