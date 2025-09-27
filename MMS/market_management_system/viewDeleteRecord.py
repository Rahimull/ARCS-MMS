from django.shortcuts import render, redirect, get_object_or_404 # type: ignore
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse # type: ignore
from . models import *
from django.contrib import messages # type: ignore
import json
from django.views.decorators.csrf import csrf_exempt # type: ignore
from datetime import datetime,date
from django.db.models import Count # type: ignore
from django.core.paginator import Paginator # type: ignore
from django.template.loader import render_to_string # type: ignore
from django.apps import apps   # type: ignore


@csrf_exempt
def delete_record(request):
    if request.method == 'POST':
        modelId = request.POST.get('modelId')
        model = request.POST.get('model')
        if modelId and model:
            try:
                modelObj = apps.get_model('market_management_system',model)
                instance = get_object_or_404(modelObj,id=modelId)
                instance.delete()
                return HttpResponse('OK')
            except Exception as e:
                return HttpResponse(f"ERROR: {str(e)}")
        else:
            return HttpResponse("ERROR: No ID provided")
    else:
        return HttpResponse("ERROR: Invalid request method")