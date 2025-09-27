from django.shortcuts import render, redirect, get_object_or_404 # type: ignore
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse # type: ignore
from django.urls import reverse # type: ignore
from . models import *
from django.views.generic import ListView,CreateView # type: ignore
from django.contrib import messages #type: ignore
from django.contrib.auth import authenticate, update_session_auth_hash   # type: ignore
from django.views.decorators.csrf import csrf_exempt #type: ignore
from datetime import datetime, timedelta
from django.db.models import Count  #type: ignore
from django.core.paginator import Paginator  #type: ignore
from django.template.loader import render_to_string  #type: ignore


# Shop Keeper ADD FUNCTION
def shopKeeperHome(request):
    thisYear = datetime.now().year
    thisMonth = datetime.now().month
    thisDay = datetime.now().date()

    # the Badget section
    yearBObje = Badget.objects.filter(createdAt__year=thisYear)
    yearBadget = 0
    for _price in yearBObje:
        yearBadget += _price.price

    monthBObj = Badget.objects.filter(createdAt__year=thisYear,createdAt__month=thisMonth)
    monthBadget=0
    for price in monthBObj:
        monthBadget += price.price

    # the expinsive section
    yearEObj = Expensive.objects.filter(createdAt__year=thisYear)
    yearExpensive = 0
    for price in yearEObj:
        yearExpensive += int(price.amount) * int(price.cost)

    monthEObj = Expensive.objects.filter(createdAt__year=thisYear,createdAt__month=thisMonth)
    monthExpensive=0
    for price in monthEObj:
        monthExpensive += int(price.amount) * int(price.cost)

    
    badgetMonthName = ['حمل','ثور','جوزه','سرطان','اسد','سنبله','میزان','عقرب','قوس','جدی','دلوا','حوت']
    badgetMonthPrice = [0,0,0,0,0,0,0,0,0,0,0,0]
    expensiveMonthPrice = [0,0,0,0,0,0,0,0,0,0,0,0]

    for num,month in enumerate(badgetMonthName):
        for badg in Badget.objects.filter(createdAt__year=thisYear,createdAt__month=num):
            badgetMonthPrice[num-1] += badg.price
        
        for exp in Expensive.objects.filter(createdAt__year=thisYear,createdAt__month=num):
            expensiveMonthPrice[num-1] += int(exp.cost) * int(exp.amount)


    userObj = request.user
    shoperObj = ShopKeeper.objects.get(admin=userObj)
    badgetObj = Badget.objects.filter(ShopKeeperId=shoperObj)
    
    context={
        'yearBadget':yearBadget,
        'monthBadget':monthBadget,
        'yearExpensive':yearExpensive,
        'monthExpensive':monthExpensive,
        'badgetMonthName':badgetMonthName,
        'badgetMonthPrice':badgetMonthPrice,
        'expensiveMonthPrice':expensiveMonthPrice,
        'badgetObj':badgetObj,
    }

    return render(request,'shopKeeper/shoperBase.html',context)


def shopKeeperProfile(request,pk=None):
    userObj = request.user
    shoperObj = ShopKeeper.objects.get(admin=userObj)
    badgetObj = Badget.objects.filter(ShopKeeperId=shoperObj)
    context = {
        'badgetObj':badgetObj
    }
    return render(request,'shopKeeper/shopKeeperProfile.html',context)


def shopKeeperImg(request):
    if request.method == 'POST':
        img = request.FILES.get('img')
        userId = request.user.id

        try:
            shoperObj = CustomUser.objects.get(id=userId)
            if img:
                shoperObj.img = img
                shoperObj.save()
        except:
            return None

        return HttpResponseRedirect(reverse('shopKeeperHome'))
    
def shopKeeperChangePassowrd(request):
    if request.method == 'POST':
        oldPassword = request.POST.get('oldPassword')
        newPassword = request.POST.get('newPassword')
        confirmPassword = request.POST.get('confirmPassword')
        try:
            user = authenticate(username=request.user.username,password=oldPassword)
            if user != None:
                if newPassword == confirmPassword:
                    user.set_password(newPassword)
                    user.save()
                    update_session_auth_hash(request,user)
                    return HttpResponseRedirect(reverse('shopKeeperHome'))
        except:
            return HttpResponse("Erorr to change the Password")
    return HttpResponse("Erorr To Attempt the Change Password")

def shopKeeperInfoChange(request):
    if request.method == 'POST':
        firstName = request.POST.get('firstName')
        lastName = request.POST.get('lastName')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        nId = request.POST.get('nId')
        try:
            shoperObj = CustomUser.objects.get(id=request.user.id)
            shoperObj.first_name = firstName
            shoperObj.last_name = lastName
            shoperObj.phone = phone
            shoperObj.address = address
            shoperObj.nId = nId
            shoperObj.save()
            return HttpResponseRedirect(reverse('shopKeeperHome'))
        except:
            return HttpResponse("Erorr to changing the shper Information")
    return HttpResponse("The Request Method Error!!!!")

def shoperMessage(request,pk=None):
    shoperUserObj = CustomUser.objects.get(id=request.user.id)
    shoperMessage = ShopKeeperLeaveReport.objects.filter(userId=shoperUserObj)
    context = {'shoperMessage':shoperMessage}
    if request.method == 'POST' or pk:
        msg=request.POST.get('msg')
        if pk == None:
            try:
                
                messageObj = ShopKeeperLeaveReport.objects.create(message=msg,userId=shoperUserObj)
                messageObj.save()
                messages.success(request, "پیغام ارسال شو")
                return HttpResponseRedirect('/shoperMessage')
            except:
                messages.success(request, "پیغام ارسال نشو")
                return HttpResponseRedirect('/shoperMessage')
        
        elif pk:
            messageEdit = get_object_or_404(ShopKeeperLeaveReport,pk=pk)
            if msg:
                messageEdit.message=msg
                messageEdit.save()
                messages.success(request, "پیغام اصلاح شو")
                return HttpResponseRedirect('/shoperMessage')
        else:
            messageEdit=None
        context['messageEdit']=messageEdit
    return render(request,'shopKeeper/shoperMessage.html', context)
        
    
