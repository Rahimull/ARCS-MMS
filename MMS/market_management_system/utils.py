from django.apps import apps  # type: ignore
from django.core.exceptions import ObjectDoesNotExist # type: ignore
from django.db.models import Q # type: ignore

def check_field_exists(module, field_name, value):
    try:
        model = apps.get_model('market_management_system', module)  # Adjust 'myapp' accordingly
        return model.objects.filter(**{f"{field_name}__icontains": value}).exists()
    except LookupError:
        return False
    

