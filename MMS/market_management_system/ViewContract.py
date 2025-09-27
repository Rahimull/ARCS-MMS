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
from django.core.exceptions import ValidationError # type: ignore
from django.core import serializers # type: ignore
from django.views.generic import ListView,CreateView # type: ignore
from django.urls import reverse # type: ignore





def contract_active(request):
    contract_active_list = ShopSelection.objects.filter(status=True)
    context ={
        'contract_active_list':contract_active_list,
    }
    return render(request,'contract_active.html',context)


@csrf_exempt  
def add_contract_rent(request):
    dateNow = datetime.now().date()
    if request.method == 'POST':
        contractId = request.POST.getlist('contractId[]')
        contractDate = request.POST.get('date')
        if contractDate:
            dateNow = datetime.strptime(contractDate,'%Y-%m-%d').date()
        now_added = []
        existed = []
        for id,value in enumerate(contractId):
            print("id : ", id, value)
            contractObj  = ShopSelection.objects.get(id=value)
            
            badgetObj = Badget.objects.filter(shopSelection=contractObj,createdAt__year=dateNow.year,createdAt__month=dateNow.month)
            if not badgetObj:
                shopRent = int(contractObj.shopRent)
                now_added_badgetObj = Badget.objects.create(shopSelection=contractObj,price=shopRent,createdAt=dateNow)
                now_added_badgetObj.save()
                contractObj.shopRest += shopRent
                contractObj.save()
                now_added.append(contractObj.id)
            else:
                existed.append(contractObj.id)
        return JsonResponse({'status': 'success', 'now_added': now_added,'existed':existed,'date':dateNow})
    return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=400)


