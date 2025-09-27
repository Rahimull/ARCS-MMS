from django.db import models # type: ignore

# Create your models here.
from django.db import models   # type: ignore
from django.contrib.auth.models import AbstractUser  # type: ignore
from django.db.models.signals import post_save   # type: ignore
from django.dispatch import receiver  # type: ignore
from django.db.models import Q, Count, F  # type: ignore
from datetime import datetime  # type: ignore
from django.db.models.functions import ExtractYear  # type: ignore
from django.core.exceptions import ValidationError  # type: ignore
from django.utils import timezone # type: ignore


# Create your models here.
class SearchManager(models.Manager):
    def search(self,fields,query,year=None):
        search_query = Q()
        for field in fields:
            search_query |=Q(**{f"{field}__icontains": query})
        if year:
            search_query &= Q(createdAt__year=year)
        return self.filter(search_query)
    
    def searchByDate(self,fields,start,end):
        return self.filter(Q(f"{fields}__range=[{start},{end}]"))
    
    def categorize_by_year(self):
        return (
            self.annotate(year=ExtractYear('createdAt'))
            .values('year')
            .annotate(count=Count('id'))
            .distinct()
            .order_by('year')
        )
    



class CustomUser(AbstractUser):
    userTypeData = ((1,"Adminstrator"),(2,"Manager"),(3,"Shop Keeper"))
    GENDER = ((0,"مذکر"),(1,"مونث"))
    gender=models.BooleanField(choices=GENDER,default=0)
    userType = models.CharField(default=1,max_length=2,choices=userTypeData)
    address=models.CharField(max_length=100)
    nId=models.CharField(max_length=50)
    status=models.BooleanField(default=False)
    img=models.ImageField(upload_to='images/', null=True)
    phone=models.CharField(max_length=15)


class AdminHOD(models.Model):
    admin=models.OneToOneField(CustomUser,models.CASCADE)
    createdAt=models.DateTimeField(auto_now_add=True,null=True,blank=True)
    updatedAt=models.DateTimeField(auto_now=True,null=True,blank=True)
    objects=models.Manager()

class Manager(models.Model):
    admin=models.OneToOneField(CustomUser,models.CASCADE)
    createdAt=models.DateTimeField(auto_now_add=True,null=True,blank=True)
    updatedAt=models.DateTimeField(auto_now=True,null=True,blank=True)
    objects=models.Manager()

class ShopKeeper(models.Model):
    admin=models.OneToOneField(CustomUser,models.CASCADE, related_name='shopKeeper')
    n_scan_photo=models.ImageField(upload_to='images/', null=True)
    advanceMony=models.FloatField(default=0)
    rest=models.FloatField(default=0)
    entredPrice=models.FloatField(default=0)
    createdAt=models.DateField(auto_now=True)
    updatedAt=models.DateTimeField(auto_now=True,null=True,blank=True)
    objects=models.Manager()

    def save(self,*args,**kwargs):
        self.advanceMony = round(self.advanceMony,2)
        self.rest = round(self.rest,2)
        self.entredPrice = round(self.entredPrice,2)
        super().save(*args,**kwargs)


class Market(models.Model):
    name=models.CharField(max_length=100)
    floorNumbers=models.IntegerField(default=1)
    shopNumbers=models.CharField(max_length=100)
    location=models.CharField(max_length=150)
    status=models.BooleanField(default=False)
    createdAt=models.DateField(auto_now_add=True,null=True,blank=True)
    updatedAt=models.DateField(auto_now_add=True,null=True,blank=True)
    objects=models.Manager()
    searchManager = SearchManager()

class Shop(models.Model):
    shopNumber=models.IntegerField(default=1)
    floorNumber=models.IntegerField(default=1)
    status=models.BooleanField(default=False)
    market=models.ForeignKey(Market,on_delete=models.DO_NOTHING)
    createdAt=models.DateField(auto_now_add=True,null=True,blank=True)
    updatedAt=models.DateField(auto_now_add=True,null=True,blank=True)
    objects=models.Manager()
    searchShop = SearchManager()
    class Meta:
        unique_together = ('shopNumber', 'market')

    def save(self, *args, **kwargs):
        if not self.pk:
            if Shop.objects.filter(shopNumber=self.shopNumber,market=self.market,status=True).exists():
                raise ValidationError(f'The Combination of shop number "{self.shopNumber}" and Market "{self.market.name}" already exists. ')
        super().save(*args, **kwargs)
    def __str__(self):
        return f" د مارکیټ نوم :  {self.market.name}, او دوکان نمبر :  {self.shopNumber}"

class ShopSelection(models.Model):
    shopId = models.ForeignKey(Shop,on_delete=models.DO_NOTHING)
    shoperId = models.ForeignKey(ShopKeeper,on_delete=models.DO_NOTHING,related_name='shop_selection')
    shopRent = models.FloatField(default=0)
    shopRest=models.FloatField(default=0)
    advanceMony = models.FloatField(default=0)
    entredPrice=models.FloatField(default=0)
    status = models.BooleanField(default=False)
    createdAt = models.DateField(auto_now_add=True)
    updatedAt = models.DateField(auto_now=True)
    objects=models.Manager()

    def save(self, *args, **kwargs):
        self.shopRent = round(self.shopRent,2)
        self.shopRest = round(self.shopRest,2)
        self.advanceMony = round(self.advanceMony,2)
        self.entredPrice = round(self.entredPrice,2)
        if not self.pk:
            if ShopSelection.objects.filter(shopId=self.shopId,status=True).exists():
                raise ValidationError(f' د {self.shopId}-م نمبر دوکان بل کس تا ورکړل شوې دې !!!!')
        super(ShopSelection, self).save(*args, **kwargs)

class ShopOutSelection(models.Model):
    shopSelection = models.ForeignKey(ShopSelection,on_delete=models.DO_NOTHING,related_name='ShopOutSelection')
    remainingMony = models.FloatField(default=0)
    createdAt = models.DateField(auto_now_add=True)
    updatedAt = models.DateField(auto_now=True)
    objects=models.Manager()

class Expensive(models.Model):
    user = models.ForeignKey(CustomUser,on_delete=models.CASCADE)
    amount = models.CharField(max_length=100)
    cost = models.IntegerField()
    expensiveType = models.CharField(max_length=150)
    description = models.TextField(null=True,blank=True)
    createdAt = models.DateField(auto_now_add=True)
    updatedAt = models.DateField(auto_now_add=True)
    objects =models.Manager()


class Badget(models.Model):
    entredPrice=models.FloatField(default=0)
    price=models.FloatField(default=0)
    shopSelection=models.ForeignKey(ShopSelection,on_delete=models.DO_NOTHING,related_name='badget')
    state=models.CharField(max_length=10,default='continue')
    createdAt=models.DateField(blank=True,null=True,default=timezone.now)
    updatedAt=models.DateField(auto_now=True,null=True,blank=True)
    objects=models.Manager()
    Search = SearchManager()

    def save(self, *args, **kwargs):
        self.price = round(self.price,2)
        self.entredPrice = round(self.entredPrice,2)
        super(Badget, self).save(*args, **kwargs)

    def __str__(self):
        return f'{self.price}'


class ShopKeeperLeaveReport(models.Model):
    userId = models.ForeignKey(CustomUser,on_delete=models.CASCADE)
    message=models.CharField(max_length=150)
    messageStatus=models.IntegerField(default=0)
    createdAt = models.DateField(auto_now_add=True,null=True,blank=True)
    updatedAt = models.DateField(auto_now=True,null=True,blank=True)
    objects = models.Manager()






@receiver(post_save,sender=CustomUser)
def CreateUserProfile(sender,instance,created,**kwargs):
    if created:
        if instance.userType==1:
            AdminHOD.objects.create(admin=instance)
        if instance.userType==2:
            Manager.objects.create(admin=instance)
        if instance.userType==3:
            ShopKeeper.objects.create(admin=instance)

@receiver(post_save,sender=CustomUser)
def saveUserProfile(sender,instance,**kwargs):
    if instance.userType==1:
        instance.adminhod.save()
    if instance.userType==2:
        instance.manager.save()
    if instance.userType==3:
        instance.shopKeeper.save()





