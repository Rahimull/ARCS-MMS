from django.shortcuts import render, redirect, get_object_or_404 # type: ignore
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse # type: ignore
from . models import *
from django.views.generic import ListView,CreateView # type: ignore
from django.contrib import messages #type: ignore
import json
from django.views.decorators.csrf import csrf_exempt #type: ignore
from datetime import datetime, timedelta
from django.db.models import Count  #type: ignore
from django.core.paginator import Paginator  #type: ignore
from django.template.loader import render_to_string  #type: ignore
from django.db.models import Q #type: ignore

#  ADD the MANAGER table function
def managerAdd(request):
    genderObj = CustomUser.GENDER
    context = {'genderObj':genderObj}
    if request.method == 'POST':
        firstName = request.POST.get('firstName')
        lastName = request.POST.get('lastName')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        address = request.POST.get('address')
        gender = request.POST.get('gender')
        nId = request.POST.get('nId')
        img = request.FILES.get('img')
        phone = request.POST.get('phone')
        userType = request.POST.get('userType')
        try:
            user = CustomUser.objects.create_user(gender=gender,address=address,nId=nId,img=img,phone=phone,username=username,password=password,email=email,first_name=firstName,last_name=lastName,userType=userType)
            user.save()
            messages.success(request, "Successfully Added Manager")
            return HttpResponseRedirect('/managerAdd')
        except:
            messages.error(request, "Failed to Add Manager")
            return HttpResponseRedirect('/managerAdd')
    return render(request,'managerAddEdit.html', context)

def managerEdit(request, pk=None):
    if pk:
        managerModel = get_object_or_404(CustomUser,pk=pk)
        firstName = request.POST.get('firstName')
        lastName = request.POST.get('lastName')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        address = request.POST.get('address')
        gender = request.POST.get('gender')
        nId = request.POST.get('nId')
        img = request.POST.get('img')
        phone = request.POST.get('phone')
        userType = request.POST.get('userType')
        if username:
            
            managerModel.first_name = firstName
            managerModel.last_name = lastName
            managerModel.username = username
            managerModel.email = email
            managerModel.address = address
            managerModel.gender = gender
            managerModel.nId = nId
            managerModel.phone = phone
            managerModel.userType = userType
            if password:
                managerModel.set_password(password)
            if img !=None and img !='':
                managerModel.img=img
            managerModel.save()
            messages.success(request, "Successfully Updated Staff")
            return HttpResponseRedirect('/managerList')

        
    else:
        managerModel = None
    genderObj = CustomUser.GENDER
    context = {'managerModel':managerModel,'genderObj':genderObj}
    return render(request,'managerAddEdit.html',context)

class managerListView(ListView):
    model=CustomUser
    template_name='managerList.html'
    context_object_name='managerObjList'

    def get_queryset(self):
        return CustomUser.objects.filter(Q(userType=2)| Q(userType=1))

    

# Shop Keeper ADD FUNCTION
def shopKeeperAdd(request):
    genderObj = CustomUser.GENDER
    shopObj=Shop.objects.filter(status=False)
    context = {
        'genderObj':genderObj,
        'shopObj':shopObj
        }
    if request.method == 'POST':
        firstName = request.POST.get('firstName')
        lastName = request.POST.get('lastName')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        address = request.POST.get('address')
        gender = request.POST.get('gender')
        nId = request.POST.get('nId')
        img = request.FILES.get('img')
        phone = request.POST.get('phone')
        n_scan_photo = request.FILES.get('n_scan_photo')
        # try:
        user = CustomUser.objects.create_user(gender=gender,address=address,nId=nId,img=img,phone=phone,username=username,password=password,email=email,first_name=firstName,last_name=lastName,userType=3)
        user.shopKeeper.n_scan_photo = n_scan_photo
        user.shopKeeper.advanceMony = 0
        user.shopKeeper.rest = 0
        user.shopKeeper.entredPrice = 0
        user.save()
        messages.success(request, "Successfully Added Shop Keeper")
        return HttpResponseRedirect('/shopKeeperAdd')
        # except:
        #     messages.error(request, "Failed to Add Shop Keeper")
        #     return HttpResponseRedirect('/shopKeeperAdd')
    return render(request,'shopKeeperAddEdit.html',context)

# Shop Keeper LIST FUNCTION
class shopKeeperListView(ListView):
    model=ShopKeeper
    template_name='shopKeeperList.html'
    context_object_name='shopKeeperList'
    

# START Shop Keeper UPDATE FUNCTION
def shopKeeperEdit(request,pk):
    if pk:
        shopKeeperModel = get_object_or_404(CustomUser,pk=pk)
        firstName = request.POST.get('firstName')
        lastName = request.POST.get('lastName')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        address = request.POST.get('address')
        gender = request.POST.get('gender')
        nId = request.POST.get('nId')
        img = request.FILES.get('img')
        n_scan_photo = request.FILES.get('n_scan_photo')
        phone = request.POST.get('phone')
        if username:
            shopKeeperModel.first_name = firstName
            shopKeeperModel.last_name = lastName
            shopKeeperModel.username = username
            shopKeeperModel.email = email
            shopKeeperModel.address = address
            shopKeeperModel.gender = gender
            shopKeeperModel.nId = nId
            shopKeeperModel.img = img
            shopKeeperModel.phone = phone
            if password:
                shopKeeperModel.set_password(password)
            if img:
                shopKeeperModel.img=img
            shopKeeperObj = ShopKeeper.objects.get(admin=pk)
            if n_scan_photo:
                shopKeeperObj.n_scan_photo=n_scan_photo           
            shopKeeperObj.save()
            shopKeeperModel.save()
            messages.success(request, "Successfully Updated Staff")
            return HttpResponseRedirect('/shopKeeperList')
    else:
        shopKeeperModel = None
    genderObj = CustomUser.GENDER
    context = {
        'shopKeeperModel':shopKeeperModel,
        'genderObj':genderObj,
        }
    return render(request, 'shopKeeperAddEdit.html',context)
# END Shop Keeper UPDATE FUNCTION

from .utils import check_field_exists

def check_custom_field(request):
    module = request.GET.get('module')
    field_name = request.GET.get('field_name')
    value = request.GET.get('value')
    exists = check_field_exists(module,field_name,value)
    return JsonResponse({'exists':exists})
    