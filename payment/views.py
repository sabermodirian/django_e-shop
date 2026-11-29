from django.shortcuts import get_object_or_404 , render

from orders.models import Order


# Create your views here.

def payment_process(request):
	# Get order id from session to pay
	ordr_id = request.session.get('order_id')
		# Get  the order object
	ordr_obj = get_object_or_404(Order, id= ordr_id)
	
	toman_total_price = ordr_obj.get_total_price()
	# FAT MODEL but thin view شعار ,
	rial_total_price = toman_total_price * 10
	
	
	