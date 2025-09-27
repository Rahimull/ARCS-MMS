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





def home(request):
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
    
    context={
        'yearBadget':yearBadget,
        'monthBadget':monthBadget,
        'yearExpensive':yearExpensive,
        'monthExpensive':monthExpensive,
        'badgetMonthName':badgetMonthName,
        'badgetMonthPrice':badgetMonthPrice,
        'expensiveMonthPrice':expensiveMonthPrice,
    }

    return render(request,'common/base.html',context)





def userAdd(request):
    if request.method=='POST':
        firstName=request.POST.get('firstName')
        lastName=request.POST.get('lastName')
        username=request.POST.get('username')
        password=request.POST.get('password')
        email=request.POST.get('email')
        try:
            userObj = CustomUser.objects.create_user(first_name=firstName,last_name=lastName,email=email,username=username,password=password)
            userObj.save()
            messages.success(request, "نوی کارن جوړه شو")
            return HttpResponseRedirect('/userAdd')
        except:
            messages.error(request, "کارن جوړ نشو")
            return HttpResponseRedirect('/userAdd')
    return render(request,'userAddEdit.html')

def userManage(request):
    userList = CustomUser.objects.all()
    context = {'userList':userList}
    return render(request,'userManage.html',context)

def userEdit(request,pk=None):
    userList = CustomUser.objects.get(id=pk)
    if pk and request.method == 'POST':
        firstName=request.POST.get('firstName')
        lastName=request.POST.get('lastName')
        username=request.POST.get('username')
        email=request.POST.get('email')
        password=request.POST.get('password')
        id = request.POST.get('id')
        userObj = CustomUser.objects.get(id=id)
        if userObj:
            userObj.first_name = firstName
            userObj.last_name = lastName
            userObj.username = username
            userObj.email = email
            if password != '' or password !=None:
                userObj.set_password(password)
            userObj.save()
            messages.success(request, "Successfully Update user")
            return HttpResponseRedirect('/userEdit/'+ id)
            
            

    context = {'userList':userList}
    return render(request,'userAddEdit.html',context)




def expensiveManage(request,pk=None):
    expensiveObj = Expensive.objects.all()
    paginator = Paginator(expensiveObj,5)
    getPageNum = request.GET.get('page')
    expensiveList = paginator.get_page(getPageNum)
    if request.method == 'POST' and pk==None:
        user = request.user
        amount = request.POST.get('amount')
        cost = request.POST.get('cost')
        expensiveType = request.POST.get('expensiveType')
        description = request.POST.get('description')
        try:
            obj = Expensive(user=user,amount=amount,cost=cost,expensiveType=expensiveType,description=description)
            obj.save()
            messages.success(request, "مصارف اضافه شو")
            return HttpResponseRedirect('/expensiveManage')
        except:
            messages.error(request, "مصارف اضافه نشو")
            return HttpResponseRedirect('/expensiveManage')
    context = {
        'expensiveList': expensiveList,
        }

    if pk:
        expensiveEditObj = get_object_or_404(Expensive, pk=pk)
        amount = request.POST.get('amount')
        cost = request.POST.get('cost')
        expensiveType = request.POST.get('expensiveType')
        description = request.POST.get('description')
        if amount and cost and expensiveType:
            expensiveEditObj.amount = amount
            expensiveEditObj.cost = cost
            expensiveEditObj.expensiveType = expensiveType
            expensiveEditObj.description = description
            expensiveEditObj.save()
            messages.success(request, "مصارف اصلاح شو")
            return HttpResponseRedirect('/expensiveManage')
    else:
        expensiveEditObj = None
    context['expensiveEditObj'] = expensiveEditObj
    context['pk'] = pk
    return render(request,'expensiveManage.html',context)

@csrf_exempt
def expensiveDelete(request):
    expensiveId = request.POST.get('expId')
    if expensiveId:
        Expensive.objects.get(id=expensiveId).delete()
        return HttpResponse('OK')
    else:
        return HttpResponse("ERROR")




def badgetManage(request,pk=None):
    # filter the Badget tabel by Month and Year
    # badgetObj = Badget.objects.all()
    query = request.GET.get('q')
    searchSelect = request.GET.get('searchSelect')
    start = request.GET.get('start')
    end = request.GET.get('end')
    badgetObj = Badget.Search.search(['ShopKeeperId__admin__first_name','ShopKeeperId__admin__last_name'],f"{query}") if query else Badget.objects.all()
    if searchSelect:
        if searchSelect == 'shopInfo':
            badgetObj = Badget.Search.search(['ShopKeeperId__shop__shopNumber'],f"{query}") if query else Badget.objects.all()
    
        elif searchSelect == 'advance':
            badgetObj = Badget.Search.search(['ShopKeeperId__advance'],f"{query}") if query else Badget.objects.all()
    
        elif searchSelect == 'rest':
            badgetObj = Badget.Search.search(['ShopKeeperId__rest'],f"{query}") if query else Badget.objects.all()
    
    if end:
        startDate = Badget.objects.first()
        badgetObj = Badget.objects.filter(createdAt__range=[start,end]) if start else Badget.objects.filter(createdAt__range=[startDate.createdAt,end])

    # get All Shopkeeper 
    shopKeeperList = CustomUser.objects.filter(status=True,userType=3)

    # get All Shop
    shopList = Shop.objects.all()

    # Pagination By the Filtred by month and yaer Badget Table
    paginator = Paginator(badgetObj,100)
    getPageNum = request.GET.get('page')
    badgetList = paginator.get_page(getPageNum)

   
    context = {
        'badgetList': badgetList,
        'shopKeeperList': shopKeeperList,
        'shopList': shopList,
        }
    return render(request,'badgetManage.html',context)

@csrf_exempt
def badgetSave(request):
    if request.method =='POST':
        id = request.POST.get('id')
        price = request.POST.get('price')
        try:
            badgetObj = Badget.objects.get(id=id)
            shoperObj = ShopKeeper.objects.get(id=badgetObj.shopSelection.shoperId.id)
            shopSelectionObj = ShopSelection.objects.get(badget=badgetObj)
            
            price = float(price)
            if badgetObj.price >= price:
                badgetObj.entredPrice += price
                badgetObj.price -= price
                
                shoperObj.rest -= price
                shoperObj.entredPrice += price
                shopSelectionObj.shopRest -= price
                shopSelectionObj.entredPrice +=price
                shopSelectionObj.save()
                shoperObj.save()
                badgetObj.save()
            return HttpResponse('OK')
        except:
            return HttpResponse('ERROR')



def shopKeeperLeaveReportManage(request,pk=None):
    shooerMessageObj = ShopKeeperLeaveReport.objects.all()
    paginator = Paginator(shooerMessageObj,100)
    getPageNum = request.GET.get('page')
    shooerMessageList = paginator.get_page(getPageNum)
    context = {
        'shooerMessageList': shooerMessageList,
        }
    return render(request,'shopKeeperLeaveReport.html',context)


@csrf_exempt
def shoperMsgResponse(request):
    status = request.POST.get('status')
    id = request.POST.get('id')
    if status and id:
        shoperMRObj = ShopKeeperLeaveReport.objects.get(id=id)
        shoperMRObj.messageStatus=status
        shoperMRObj.save()
        return HttpResponse('OK')
    else:
        return HttpResponse("ERROR")
    

@csrf_exempt
def shopKeeperLeaveReportDelete(request):
    shopKLRID = request.POST.get('shopKLRID')
    if shopKLRID:
        ShopKeeperLeaveReport.objects.get(id=shopKLRID).delete()
        return HttpResponse('OK')
    else:
        return HttpResponse("ERROR")


from collections import defaultdict
def shoperRentList(request):
    categorized_badgets = Badget.Search.categorize_by_year()
    query = request.GET.get('q')
    selectedYear = request.GET.get('selectedYear')
    year = datetime.now().year
    if selectedYear:
        year = selectedYear
    field = ['ShopKeeperId__admin__first_name','ShopKeeperId__shop__market__name', 'ShopKeeperId__shop__shopNumber']
    
    data = Badget.Search.search(field,query,year) if query else Badget.objects.filter(createdAt__year=year)
    shopKeeper_prices = {}
    total_price = {}
    total_belance={}
    for item in data.values():
        shopKeeper_id = item['shopSelection_id']
        price = item['entredPrice']
        belance = item['price']
        year = f'{item['createdAt']}'

        if shopKeeper_id not in shopKeeper_prices:
            shopKeeper_prices[shopKeeper_id]=[]
            total_price[shopKeeper_id]=0
            total_belance[shopKeeper_id]=0
        total_price[shopKeeper_id] +=price
        total_belance[shopKeeper_id] +=belance
        shopKeeper_prices[shopKeeper_id].append(price)
        shopKeeper_prices[shopKeeper_id].append(belance)
        shopKeeper_prices[shopKeeper_id].append(year)
    for shoper in shopKeeper_prices:
        shoperObj = ShopSelection.objects.get(id=shoper)
        fname = shoperObj.shoperId.admin.first_name
        lname = shoperObj.shoperId.admin.last_name
        shop = f"{shoperObj.shopId.market.name}  {shoperObj.shopId.shopNumber}"
        shopKeeper_prices[shoper].insert(0,fname)
        shopKeeper_prices[shoper].insert(1,lname)
        shopKeeper_prices[shoper].insert(2,shop)
    
    context ={
        'shopKeeper_prices':shopKeeper_prices,
        'total_price':dict(total_price),
        'total_belance':dict(total_belance),
        'categorized_badgets':categorized_badgets,
    }
    return render(request,'shoperRentList.html',context)

def contract_active(request):
    shopKeeperList = ShopKeeper.objects.all()
    context ={
        'shopKeeperList':shopKeeperList,
    }
    return render(request,'shopActiveDeactive.html',context)


    





