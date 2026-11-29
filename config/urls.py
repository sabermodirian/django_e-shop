"""config URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings

from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include , path
from django.views.generic import TemplateView

# from django.conf.urls.static import static  # for ckeditor 5


urlpatterns = ([
	            path('admin/' , admin.site.urls) ,
                path('' , include('pages.urls')) ,
                # path('accounts/',include('django.contrib.auth.urls')),
                # path('accounts/',include('accounts.urls')),
                path("accounts/" , include("allauth.urls")) ,
                path("logged-out/" ,
                     TemplateView.as_view(template_name = "account/logged_out.html") ,
                     name = "logged_out") ,
                path("products/" , include('products.urls')) , # Cart  سبد خرید
                path("cart/" , include('cart.urls')) , # order سفارشات
                path('order/' , include('orders.urls')),
                # payment پرداخت
                path('payment/' , include('payment.urls')) ,
                
                # Rosetta (i18n)
                path('rosetta/' , include('rosetta.urls')) ,
                path("ckeditor5/" , include('django_ckeditor_5.urls')) ,
                # Define a constant in settings.py to specify the custom upload file view
                # CK_EDITOR_5_UPLOAD_FILE_VIEW_NAME = "custom_upload_file"
                # path("upload/", custom_upload_function, name="custom_upload_file"),
                
                ] + static(settings.MEDIA_URL , document_root = settings.MEDIA_ROOT))
