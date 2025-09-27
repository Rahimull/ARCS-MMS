from django.shortcuts import render
from django.http import HttpResponse, HttpResponseRedirect
from django.contrib.auth import login,logout
from market_management_system.EmailBackEnd import EmailBackEnd
from django.contrib import messages
# Create your views here.


def loginPage(request):
    return render(request,'common/login.html')

def doLogin(request):
    if request.method != "POST":
        return HttpResponse("<h3>میتود غلط دی</h3>")

    else:
        users = EmailBackEnd.authenticate(request,request.POST.get('username'),request.POST.get('password'))
        if users != None:
            login(request,users)
            if users.userType == '1':
                return HttpResponseRedirect('/home')
            elif users.userType == '2':
                return HttpResponseRedirect('/home')
            elif users.userType == '3':
                return HttpResponseRedirect('/shopKeeperHome')
            else:
                return HttpResponseRedirect('/')
        else:
            messages.error(request, "کارن نوم یا پاسورد غلط دی")
            return HttpResponseRedirect('/')
        
            
        
def getUserDetails(request):
    if request.user !=None:
        return HttpResponse('User : '+request.user.username + 'User Type : '+str(request.user.userType))
    else:
        return HttpResponse("Please Login First")

def logoutUser(request):
    logout(request)
    return HttpResponseRedirect('/')

        