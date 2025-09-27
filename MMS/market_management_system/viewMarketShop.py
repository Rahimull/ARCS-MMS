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
from django.db import IntegrityError # type: ignore




def marketManage(request,pk=None):
    query = request.GET.get('q')
    search = Market.searchManager.search(['name','location', 'id'],f'{query}') if query else Market.objects.all()
    paginator = Paginator(search,10)
    getPageNum = request.GET.get('page')
    marketList = paginator.get_page(getPageNum)
    context = {
        'marketList': marketList,
        }
    if request.method == 'POST' or pk:
        name=request.POST.get('name')
        floorNumbers=request.POST.get('floorNumbers')
        shopNumbers=request.POST.get('shopNumbers')
        location=request.POST.get('location')
        status= 'status' in request.POST
        statusObj = False
        if status:
            statusObj=True
        if pk==None:
            try:
                marketOjb = Market(name=name,location=location,shopNumbers=shopNumbers,floorNumbers=floorNumbers,status=statusObj)
                marketOjb.save()
                messages.success(request, "مارکیټ ذخیره شو")
                return HttpResponseRedirect('/marketManage')
            except:
                messages.error(request, "مارکیټ ذخیره نشو")
                return HttpResponseRedirect('/marketManage')
        elif pk:
            marketEdit = get_object_or_404(Market, pk=pk)
            if name and location:
                marketEdit.name = name
                marketEdit.floorNumbers = floorNumbers
                marketEdit.shopNumbers = shopNumbers
                marketEdit.location = location
                marketEdit.status=statusObj
                marketEdit.save()
                messages.success(request, "مارکیټ اپدیت شو")
                return HttpResponseRedirect('/marketManage')
        else:
            marketEdit = None
        context['marketEdit'] = marketEdit
        context['pk'] = pk
    return render(request,'marketManage.html',context)



def shopManage(request,pk=None):
    query = request.GET.get('q')
    search = Shop.searchShop.search(['shopNumber','market__name','status', 'id'],f'{query}') if query else Shop.objects.all()
    shopObj = Shop.objects.all()
    marketList = Market.objects.all()
    paginator = Paginator(search,100)
    getPageNum = request.GET.get('page')
    shopList = paginator.get_page(getPageNum)
    context = {
        'shopList': shopList,
        'marketList': marketList,
        }
    if request.method == 'POST' or pk !=None:
        shopNumber=request.POST.get('shopNumber')
        floor_numbers=request.POST.get('floor_numbers')
        marketId=request.POST.get('marketId')
        if pk==None:
            marketObj = Market.objects.get(id=marketId)
            marketShopNumbers = int(marketObj.shopNumbers)
            if int(shopNumber) <= marketShopNumbers:
                try:
                    shopObj = Shop.objects.create(shopNumber=shopNumber,floorNumber=floor_numbers,market=marketObj)
                    shopObj.save()
                    messages.success(request, "دوکان ذخیره شو")
                    return HttpResponseRedirect('/shopManage')
                except IntegrityError:
                    messages.error(request, f"دوکان نمبر '{shopNumber}' د مارکیټ '{marketObj.name}' کې موجود دی!")
                    return HttpResponseRedirect('/shopManage')
                except ValidationError as e:
                    messages.error(request, "دوکان ذخیره نشو"+ str(e))
                    return HttpResponseRedirect('/shopManage')
            else:
                messages.error(request, "دوکان نمبر به مارکیټ کې موجود ندې!!!")
                return HttpResponseRedirect('/shopManage')
        elif pk:
            shopEdit = get_object_or_404(Shop, pk=pk)
            
            if shopNumber and floor_numbers:
                marketObj = Market.objects.get(id=marketId)
                if shopNumber <= marketObj.shopNumbers:
                    try:
                        shopEdit.shopNumber = shopNumber
                        shopEdit.floorNumber = floor_numbers
                        shopEdit.market = marketObj
                        shopEdit.save()
                        messages.success(request, "دوکان اپدیت شو")
                        return HttpResponseRedirect('/shopManage')
                    except:
                        messages.error(request, "دوکان اصلاح نشو" + str(ValidationError))
                        return HttpResponseRedirect('/shopManage')
                else:
                    messages.error(request, "دوکان نمبر به مارکیټ کې موجود ندې!!!")
                    return HttpResponseRedirect('/shopManage')
        else:
            shopEdit = None
        context['shopEdit'] = shopEdit
        context['pk'] = pk
    return render(request,'shopManage.html',context)


class shopSelectionListVies(ListView):
    model=ShopSelection
    template_name='shopSelectionList.html'
    context_object_name='shopSelectionList'

#  START ADD Or EDIT the ShopSelection
def shopSelection(request):
    shoperList = ShopKeeper.objects.all()
    marketList =  Market.objects.all()
    context = {
        'shoperList':shoperList,
        'marketList':marketList,
    }
    if request.method == 'POST':
        shoperId = request.POST.get('shoperId')
        shopId = request.POST.get('shopId')
        advanceMony = float(request.POST.get('advanceMony'))
        shopRent=float(request.POST.get('shopRent'))
        

        #  حساب کردن پول قرارداد از روز شروع قرارداد تا به اول تاریخ ماه
        date = datetime.now().date()
        today = date.strftime('%d')
        shopRentCalculate = (int(shopRent) / 30) * (30 - int(today))
        try:
            shopObj = Shop.objects.get(id=shopId)
            
            

            shoperObj = ShopKeeper.objects.get(id=shoperId)
            shoperObj.advanceMony +=int(advanceMony)
            shoperObj.rest += shopRentCalculate
            

            shopSelectionObj = ShopSelection(status=True,shopId=shopObj,shoperId=shoperObj,advanceMony=advanceMony,shopRent=shopRent,shopRest=shopRentCalculate)
            shopSelectionObj.save()
            shopObj.status = True
            shopObj.save()

            badgetObj = Badget(price=shopRentCalculate,shopSelection=shopSelectionObj,state='start')
            badgetObj.save()
            shoperObj.save()

            messages.success(request, 'دوکان په کرایه ورکړل شو. ')
            return HttpResponseRedirect('/shopSelection')
        except ValidationError as e:
            messages.error(request,str(e))
            return HttpResponseRedirect('/shopSelection')
    return render(request,'shopSelection.html',context)
#  END ADD the ShopSelection


#  START  EDIT the ShopSelection
def shopSelectionEdit(request,pk=None):
    shoperList = ShopKeeper.objects.all()
    marketList =  Market.objects.all()
    context = {
        'shoperList':shoperList,
        'marketList':marketList,
    }
    if request.method == 'POST' or pk:
        shoperId = request.POST.get('shoperId')
        shopId = request.POST.get('shopId')
        advanceMony = request.POST.get('advanceMony')
        shopRent=request.POST.get('shopRent')
        date = datetime.now().date()
        today = date.strftime('%d')
        # shopRentCalculate = (shopRent / 30) * (30 - int(today))

        if pk == None:
            try:
                
                shopObj = Shop.objects.get(id=shopId)
                shopRentCalculate = (shopObj.rent / 30) * (30 - int(today))
                shoperObj = ShopKeeper.objects.get(id=shoperId)

                shopSelectionObj = ShopSelection(shopId=shopObj,shoperId=shoperObj,advanceMony=advanceMony,shopRent=shopRent,rest=shopRentCalculate)
                shopSelectionObj.save()
                
                shopObj.status = True
                shoperObj.advanceMony +=int(advanceMony)
                shoperObj.rest += shopRentCalculate

                badgetObj = Badget(price=shopRentCalculate,shopSelection=shopSelectionObj,state='start')
                shopObj.save()
                shoperObj.save()

                badgetObj.save()
                
                messages.success(request, 'دوکان په کرایه ورکړل شو. ')
                return HttpResponseRedirect('/shopSelection')
            except ValidationError as e:
                messages.error(request,str(e))
                return HttpResponseRedirect('/shopSelection')
        
        elif pk:
            shop_s_edit = get_object_or_404(ShopSelection, pk=pk)
            if shoperId and shopId:
                try:
                    shoperOjb = ShopKeeper.objects.get(id=shoperId)
                    shopObj = Shop.objects.get(id=shopId)
                    shop_s_edit.shopId = shopObj
                    shop_s_edit.shoperId = shoperOjb
                    shop_s_edit.save()
                    messages.success(request, "دوکان اپدیت شو")
                    return HttpResponseRedirect(reverse('shopSelectionEdit',args=[pk]))
                except ValidationError as e:
                    messages.success(request, str(e))
                    return HttpResponseRedirect(reverse('shopSelectionEdit',args=[pk]))
        else:
            shop_s_edit = None
        context['shop_s_edit'] = shop_s_edit
        context['pk'] = pk

    return render(request,'shopSelection.html',context)
#  END EDIT the ShopSelection

#  start the Shop Keepr  loading to front-end for assing shop to shoper
def get_shoper_info_for_shopSelection(request):
    print(request.GET)
    if request.GET:
        shoperId = request.GET.get('id')
        try:
            shoperObj = ShopKeeper.objects.get(id=shoperId)
            data = {
                'id': shoperObj.id,
                'fullname': shoperObj.admin.first_name +" " + shoperObj.admin.last_name,
                'nId': shoperObj.admin.nId,
                'img': shoperObj.admin.img.url if shoperObj.admin.img.url else None,
                'n_scan_photo': shoperObj.n_scan_photo.url if shoperObj.n_scan_photo.url else None,
            }
            return JsonResponse(data)
        except ShopKeeper.DoesNotExist:
            return JsonResponse({'error':'Shoper Is not Existe'}, status=404)
    return JsonResponse({'error':'Invalid Request'}, status=400)
#  End the Shop Keepr  loading to front-end for assing shop to shoper


#  start the Shop loading to front-end for show the shop information to assing a shoper
def get_shop_info_shopSelection(request):
    if request.GET:
        marketId = request.GET.get('marketId')
        try:
            shopInMarket = Shop.objects.filter(market=marketId,status=False).values()
            return JsonResponse(list(shopInMarket), safe=False)
            
        except Shop.DoesNotExist:
            return JsonResponse({'error':'Shop Dosn"t exist'})
    return JsonResponse({'error': 'Invalid Requist'})
#  End the Shop loading to front-end for show the shop information to assing a shoper




#  start the market floor loading to front-end for create the shop
@csrf_exempt
def get_market_for_shop(request):
    if request.method == "GET":
        id = request.GET.get('id')
        marketObj = Market.objects.filter(id=id).values('floorNumbers')
        data = ''
        for i in marketObj:
            data = dict(i)
        return JsonResponse({'data':data})
    return JsonResponse({'error': 'Invalid request'}, status=400)
#  End of the market floor loading to front-end for create the shop

def shopOutSelection(request,pk=None): 
    shopSelectionObj = ShopSelection.objects.get(id=pk)
    day = datetime.now().strftime('%d')
    
    print(request.POST)
    
    if request.method == 'POST' and pk:
        date = request.POST.get('date')
        if date:
            date_now,month,day = date.split('-')
        # try:
        rent = (shopSelectionObj.shopRent / 30) * int(day)
        shopOutSelectionObj = ShopOutSelection(shopSelection=shopSelectionObj)
        shopSelectionObj.status = False
        shopSelectionObj.shopRest += rent
        shopSelectionObj.shoperId.rest += rent
        

        badgetObj = Badget(shopSelection=shopSelectionObj,price=rent,state='End')
        shopObj = Shop.objects.get(id=shopSelectionObj.shopId.id)
        shopObj.status = False
        shopObj.save()
        shopOutSelectionObj.save()
        shopSelectionObj.save()
        badgetObj.save()
        
        messages.success(request,'د دوکان قرارداد ختم شو.')
        return HttpResponseRedirect(reverse('shopOutSelection',args=[pk]))
        # except:
        #     messages.error(request,'د دوکان قرارداد ختمولو کې مشکل دې.')
        #     return HttpResponseRedirect(reverse('shopOutSelection',args=[pk]))
    context = {
        "shopOutSelectionObj":shopSelectionObj,
       
    } 
    return render(request,'shopOutSelection.html',context)



def shopOutSelectionList(request):
    shopOutList = ShopOutSelection.objects.all()
    context={
        'shopOutList':shopOutList,
    }
    return render(request,'shopOutSelectionList.html',context)


def balance_rest_advance(request,pk):
    shopOutObj=ShopOutSelection.objects.get(id=pk)
    shopSelecteBadgeList = Badget.objects.filter(shopSelection__id=shopOutObj.shopSelection.id)
    
    context={
        'shopOutObj':shopOutObj,
        'shopSelecteBadgeList':shopSelecteBadgeList
    }
    return render(request,'balance_rest_advance.html',context)

def balance_shopRest(request,pk):
    if request.method == "POST":
        shopRest = request.POST.get('shopRest')
        try:
            shopSelectionId = get_object_or_404(ShopOutSelection,pk=pk)
            
            shopSelectionId.shopSelection.shopRest -=float(shopRest)
            shopSelectionId.shopSelection.save()
            messages.success(request,f'{shopRest} افغانې : بقایه رسید شو..')
            return HttpResponseRedirect(reverse('balance_rest_advance',args=[pk]))
        except:
            messages.error(request,'بقایه رسید نشو!!!! ')
            return HttpResponseRedirect(reverse('balance_rest_advance',args=[pk]))
def balance_advance(request,pk):
    if request.method == "POST":
        shopAdvance = request.POST.get('shopAdvance')
        try:
            shopSelectionObj = get_object_or_404(ShopOutSelection,pk=pk)
            if shopSelectionObj.shopSelection.shopRest < 1:
                shopSelectionObj.shopSelection.advanceMony -=float(shopAdvance)
                shopSelectionObj.shopSelection.save()
                messages.success(request,f'{shopAdvance} افغانې : اډوانس دوکاندارته بیرته ورکړل شو..')
                return HttpResponseRedirect(reverse('balance_rest_advance',args=[pk]))
            else:
                messages.error(request,f'{shopSelectionObj.shopSelection.shopRest} اففانی د دوکان بقایه پاتې دې لومړې بقایه تحویل کړې!!!')
                return HttpResponseRedirect(reverse('balance_rest_advance',args=[pk]))

        except:
            messages.error(request,'د اډوانس بیرته ورکولوکې مشکل جوړ شو!!!')
            return HttpResponseRedirect(reverse('balance_rest_advance',args=[pk]))

