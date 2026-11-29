import requests as rqsts
import json
from django.shortcuts import get_object_or_404 , render
from django.conf import settings
from orders.models import Order
from django.http import HttpResponse

# Create your views here.

def payment_process(request):
	# Get order id from session to pay
	ordr_id = request.session.get('order_id')
	ordr_obj = get_object_or_404(Order, id= ordr_id) # Get  the order object

	toman_ttl_prc = ordr_obj.get_total_price()
	# FAT MODEL but thin view  :شعار  ,
	rial_ttl_prc = toman_ttl_prc * 10
	
	zarinpal_rqst_url = "https://payment.zarinpal.com/pg/v4/payment/request.json"
	
	"""در مرحله اول پذیرندگان باید پارامترهای موجود در جدول زیر را ،
	با توجه به نوع داده‌ها و نام فیلد، با متدPOSTبه آدرس مشخص شده ارسال نمایند."""
	rqst_data_payload = {
    "merchant_id": settings.ZARINPAL_MERCHANT_ID,  #  کد ۳۶ کاراکتری اختصاصی پذیرنده که از فایل .env میاید
    "amount": rial_ttl_prc,  #  مبلغ تراکنش  به ریال
    "referrer_id": "xxxx",
	
	# توضیحات مربوط به تراکنش
    "description": f"#{ordr_id}: This Transaction is for {ordr_obj.user.first_name} {ordr_obj.user.last_name} .",
	
	# صفحه بازگشت مشتری، پس از انجام عمل پرداخت
	"callback_url" :"127.0.0.1:8000" , # "http://shoppingyar.com/verify_payment/callback"
		"metadata": {
        "mobile": "09376688245",
        "email": "sabermodirian@gmail.com",
        },
	}   # تبدیل به جیسون و ارسال
	
	rqst_headers = {
		"Content-Type" : "application/json" , #درخواستمو با جیسون میفرستم
		"Accept" : "application/json" ,         #جوابمو با جیسون بهم بده
	}
	
	try :
		response = rqsts.post(
			url = zarinpal_rqst_url,
			json = rqst_data_payload ,
			# json_data= json.dumps(rqst_data_payload),
			headers = rqst_headers ,
			timeout = 30
		)
		return HttpResponse(response.text , content_type = 'application/json')
	except rqsts.RequestException as exc:
		return HttpResponse(
			f'خطا در ارتباط با درگاه: {exc}' ,
			status = 502 ,
		)
		
		
	
	
	
	
	