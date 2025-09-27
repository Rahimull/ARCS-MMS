from django.http import HttpResponseRedirect #type: ignore
from django.urls import reverse #type: ignore
from django.utils.deprecation import MiddlewareMixin  #type: ignore



class LoginCheckMiddleWare(MiddlewareMixin):

    def process_view(self,request,view_func,view_args,view_kwargs):
        modulename = view_func.__module__
        user = request.user
        if user.is_authenticated:
            if user.userType == '1' or user.userType == '2':
                if modulename == 'market_management_system.views' or modulename == 'django.views.static':
                    pass
                elif modulename == 'market_management_system.viewLogin' or modulename == 'django.views.static':
                    pass
                elif modulename == 'market_management_system.viewMarketShop' or modulename == 'django.views.static':
                    pass
                elif modulename == 'market_management_system.viewAdminHOD' or modulename == 'django.views.static':
                    pass
                elif modulename == 'market_management_system.viewDeleteRecord' or modulename == 'django.views.static':
                    pass
                elif modulename == 'market_management_system.ViewContract' or modulename == 'django.views.static':
                    pass
                else:
                    return HttpResponseRedirect(reverse('home'))
            elif user.userType == '3':
                if modulename == 'market_management_system.shoperView' or modulename == 'django.views.static':
                    pass
                elif modulename == 'market_management_system.viewLogin' or modulename == 'django.views.static':
                    pass
                else:
                    return HttpResponseRedirect(reverse('shopKeeperHome'))
            else: 
                return HttpResponseRedirect(reverse("loginPage"))  
        else:
             if request.path == reverse("doLogin") or request.path == reverse('loginPage'):
                  pass
             else:
                return HttpResponseRedirect(reverse('loginPage'))
                  
         

