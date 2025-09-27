from django import template # type: ignore
from market_management_system.models import CustomUser # type: ignore
from django.apps import apps  # type: ignore
register = template.Library()

@register.filter
def subtract(value,arg):
    return value - arg

@register.filter
def dict_key(dictionary, key):
    return dictionary.get(key, [])

@register.filter
def ValidationFun(module_name,args):
    field,value = args.split(",")

    module = apps.get('market_management_system',module_name)
    if not hasattr(module):
        return False
    field_value = getattr(module,field,None)
    if value.strip() and field_value:
        return True
    return False
    


