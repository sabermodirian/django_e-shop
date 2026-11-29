from django.contrib import messages
from django.utils.translation import gettext as _
from products.models import Product
import copy

'''
بدان وآگاه باش که هربار که یک شیئ ازین کلاس Cart میسازیم
 یعنی یک سبد خرید برای آن کاربرخاص ایجاد میشود ولی
    تذکر: برای هر کاربر فقط یک سشن ایجاد میشود
 اگر حتی 1000 تا ریکویست هم برای هر سبد خرید یک کاربر
  بفرستیم همه در یک سشن قرار میگیرند
'''

class Cart:
    """🛒 Manage the user's shopping cart inside Django session."""
    
    def __init__(self, request):
	    # Initialize Cart class
        self.request = request
        self.session = request.session          # سشن واقعی همین کاربر را دریافت می‌کنیم.

        cart = self.session.get('cart_obj')  # اگر در session شیئ cart وجود داشت بریزش داخل متغیر cart
        
        if not cart:  # اگر شیئ cart در session مربوطه به این request کاربر وجود نداشت :
            self.session['cart_obj'] = {}  # بیا و یک cart در این session آمده از کاربر جدید بساز و فعلا خالی {} بگذار
            cart = self.session['cart_obj']  # حالا این cart خالی تازه ساخته شده در session رو بریزش در همون متغیر cart
            # cart = self.session['cart_obj'] = {}  ترکیب دوخط بالا و صحیح هم میباشد
            
        # 💡 حواست باشه این بخش به جای بلاک چندخطی (که وسط کد به عنوان کامنت اجرا می‌شد)
        # به صورت کامنت تک‌خطی یا با ایندنت درست قرار گرفت تا پایتون گیر نده:
        """
        cart = self.session.setdefault('cart_obj', {})  <-- معادل سه خط بالا در یک خط
        setdefault میگه:
        اگر 'cart_obj' توی session وجود داشت → همان را بده
        اگر نبود → بسازش با {} و همان را بده
        یعنی دقیقاً معادل همان سه خط بالاست.
        """
        self.cart = cart
        
    def add_prdct(self, product, quantity=1
                  , replace_current_quntt = False # وقتی که False باشد یعنی بعلاوه qntt قبلی مینماید
                  ,show_message=False, ):
	    """ Add the specified product to the Cart if it exists """
	    # اینجا متد اضافه‌کردن محصول رو جلو می‌بریم...
	    prdct_id = str(product.id)
	    
	    if prdct_id not in self.cart :  # محصول با شماره آِیدی (prdct_id) به تعداد quantity برای کاربر ذخیره میشود
		    self.cart[prdct_id] = {
			    'quantity' : 0}  # پس سبدخرید به صورت پیشفرض یک دیکشنریست که کلید آن (prdct_id) محصول(حتما باید پر شده باشد) و مقدارش به عنوان  (تعداد  quantity که میتواند خالی هم باشد) در نظر گرفته و ذخیره میشود
	       # را نمیتوانیم درینجا اضافه کنیم زیرا اگر قیمت تغییر کند همچنان با قیمت قدیم در سبد نمایان میشود و برای اینکار باید قیمت را در لحظه ی خرید به دیتابیس رفته و بیرون بکشیم و محاسبه و نمایش دهیم : price
	    if replace_current_quntt :
		    # اگر ازقبل محصول وجود داشت در سبد خرید پس تعداد جدید را با تعداددرخواستی قبلی جمع میکنیم

		    self.cart[prdct_id]['quantity'] = quantity  # وقتی که True باشد یعنی مساوی qntt قبلی مینماید
		    # اگرreplace_current_quntt مساوی True بود بیا در سبد خرید نیز این تعداد را مساوی همان تعداد خواسته شده در همان سبد خرید بگذار

	    else :
		    self.cart[prdct_id]['quantity'] += quantity  # وقتی که False باشد یعنی بعلاوه qntt قبلی مینماید
		    
		    # پیام در حالت عادی داخل این متد ساخته نمی‌شود؛
		    # زیرا این متد هم برای Add و هم برای Refresh استفاده می‌شود.
		    #
		    # اگر در بخش دیگری از پروژه لازم بود همین متد به‌تنهایی
		    # پیام بسازد، می‌توان show_message را True کرد.
		    if show_message :
			    messages.success(
				    self.request ,
				    _('Your product was added to the cart successfully!')
			    )
	    
	    # هر جا بعداً self.cart سبد خرید را تغییر دادی، این خط را فراموش نکن, و حتما session را آپدیت کن و حتما متد save را فراخوانی کن :
	    self.save()
    
    def remove_prdct(self , product) :
	    """Remove a product from the cart."""
	    prdct_id = str(product.id)
	    
	    if prdct_id in self.cart :
		    del self.cart[prdct_id]
		    
		    self.save()
		    
		    messages.success(
			    self.request ,
			    _("Product removed from cart successfully!")
		    )
    
    def save(self) :
	    """
		💾 ذخیره تغییرات سبد خرید در سشن
		هر جا self.cart تغییر کرد، این متد رو صدا می‌زنیم تا سشن ذخیره بشه.

		Save cart modifications to the session.
		"""
	    self.session.modified = True
    
    def __iter__(self) :
	    """
		🔄 قابلیت پیمایش (Iterate) روی سبد خرید
		محصولات واقعی رو از دیتابیس می‌کشه و با سبد خرید ترکیب می‌کنه.

		Make the cart iterable and attach actual Product objects to cart items.
		"""
	    prdct_ids = self.cart.keys()
	    products_objs = Product.objects.filter(id__in = prdct_ids)
	    
	    # یه کپی می‌گیریم تا موقع چرخش داده‌های اصلی سشن ناخواسته دستکاری نشن
	    cart_obj_cln = copy.deepcopy(self.cart)  # clone or copy of Cart's object
	    
	    for product in products_objs :
		    cart_obj_cln[str(product.id)]['prdct_yld_obj'] = product
	    
	    for item in cart_obj_cln.values() :
		    item['total_price'] = item['prdct_yld_obj'].price * item['quantity']
		    yield item  # Generator that generates these objects to use out(in templates and other foregin apps) :
		    # total_price ,prdct_yld_obj , quantity
    
    def __len__(self) :
	      """ در اینجا منظور از len تعداد هر محصول موجود در سبد خرید میباشد"""
	      # return len(self.cart.keys())  # از نظر تنوعی
	      return sum(item['quantity'] for item in self.cart.values()) # از نظر تعداد هر تنوع محصولی
    
    def is_empty(self) :
	    """
		بررسی می‌کند که آیا سبد خرید خالی است یا خیر.

		این متد نباید پیام بسازد؛ چون ممکن است
		در چند ویو یا چند قالب صدا زده شود.
		"""
	    return len(self.cart) == 0  #  return not bool(self.cart)

    
    def clear_cart(self) :
	    """ برای پاک کردن محصولات از سبد خرید"""
	    del self.session['cart_obj']
	    self.save()
    
    def get_total_price_prdcts(self) :
	    """
		💰 محاسبه مجموع کل قیمت محصولات در سبد خرید
		Calculate the total price of all items inside the cart.
		"""
	    # راه درست: استفاده از مقادیر ذخیره شده در سشن یا پیمایش روی کلاس
	    return sum(item['prdct_yld_obj'].price * item['quantity'] for item in self)
		
	 