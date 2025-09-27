from django.urls import path  # type: ignore
from . import views, viewLogin,viewAdminHOD, shoperView
from . viewAdminHOD import managerListView,shopKeeperListView
from . viewMarketShop import shopSelectionListVies
from . import viewDeleteRecord, viewMarketShop, ViewContract


urlpatterns = [
    path('',viewLogin.loginPage, name='loginPage'),
    path('doLogin',viewLogin.doLogin, name='doLogin'),
    path('getUserDetails',viewLogin.getUserDetails, name='getUserDetails'),
    path('logoutUser',viewLogin.logoutUser, name='logoutUser'),

    path('home', views.home, name='home'),

    path('marketManage', viewMarketShop.marketManage, name='marketManage'),
    path('marketManage/<int:pk>', viewMarketShop.marketManage, name='marketEdit'),
    path('get_market_for_shop', viewMarketShop.get_market_for_shop, name='get_market_for_shop'),

    path('shopManage', viewMarketShop.shopManage, name='shopManage'),
    path('shopManage/<int:pk>', viewMarketShop.shopManage, name='shopEdit'),


    path('shopSelection', viewMarketShop.shopSelection, name='shopSelection'),
    path('shopSelection/<int:pk>', viewMarketShop.shopSelection, name='shopSelectionEdit'),
    path('shopSelectionList', shopSelectionListVies.as_view(), name='shopSelectionList'),
    path('get_shoper_info_for_shopSelection', viewMarketShop.get_shoper_info_for_shopSelection, name='get_shoper_info_for_shopSelection'),
    path('get_shop_info_shopSelection', viewMarketShop.get_shop_info_shopSelection, name='get_shop_info_shopSelection'),
    
    path('shopOutSelection/<int:pk>', viewMarketShop.shopOutSelection, name='shopOutSelection'),
    path('shopOutSelectionList', viewMarketShop.shopOutSelectionList, name='shopOutSelectionList'),
    path('balance_rest_advance/<int:pk>', viewMarketShop.balance_rest_advance, name='balance_rest_advance'),
    path('balance_advance/<int:pk>', viewMarketShop.balance_advance, name='balance_advance'),
    path('balance_shopRest/<int:pk>', viewMarketShop.balance_shopRest, name='balance_shopRest'),

    path('contract_active', ViewContract.contract_active, name='contract_active'),
    path('add_contract_rent', ViewContract.add_contract_rent, name='add_contract_rent'),




    path('badgetManage', views.badgetManage, name='badgetManage'),
    path('badgetSave', views.badgetSave, name='badgetSave'),
    path('badgetManage/<int:pk>', views.badgetManage, name='badgetEdit'),
    

    path('managerAdd', viewAdminHOD.managerAdd, name='managerAdd'),
    path('managerList', managerListView.as_view(), name='managerList'),
    path('managerEdit/<int:pk>', viewAdminHOD.managerEdit, name='managerEdit'),
    
    path('shopKeeperAdd', viewAdminHOD.shopKeeperAdd, name='shopKeeperAdd'),
    path('shopKeeperList', shopKeeperListView.as_view(), name='shopKeeperList'),
    path('shopKeeperEdit/<int:pk>', viewAdminHOD.shopKeeperEdit, name='shopKeeperEdit'),

    path('expensiveManage', views.expensiveManage, name='expensiveManage'),
    path('expensiveDelete', views.expensiveDelete, name='expensiveDelete'),
    path('expensiveManage/<int:pk>', views.expensiveManage, name='expensiveEdit'),

    path('shopKeeperLeaveReportManage', views.shopKeeperLeaveReportManage, name='shopKeeperLeaveReportManage'),
    path('shoperMsgResponse', views.shoperMsgResponse, name='shoperMsgResponse'),
    path('shopKeeperLeaveReportDelete', views.shopKeeperLeaveReportDelete, name='shopKeeperLeaveReportDelete'),
    
    path('shoperRentList', views.shoperRentList, name='shoperRentList'),
    


    path('shopKeeperHome', shoperView.shopKeeperHome, name='shopKeeperHome'),
    path('shopKeeperProfile', shoperView.shopKeeperProfile, name='shopKeeperProfile'),
    path('shopKeeperImg', shoperView.shopKeeperImg, name='shopKeeperImg'),
    path('shopKeeperChangePassowrd', shoperView.shopKeeperChangePassowrd, name='shopKeeperChangePassowrd'),
    path('shopKeeperInfoChange', shoperView.shopKeeperInfoChange, name='shopKeeperInfoChange'),
    path('shoperMessage', shoperView.shoperMessage, name='shoperMessage'),
    path('shoperMessage/<int:pk>', shoperView.shoperMessage, name='shoperMessageEdit'),



    path('check_custom_field/', viewAdminHOD.check_custom_field, name='check_custom_field'),
    path('delete_record', viewDeleteRecord.delete_record, name='delete_record'),
]
