from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils import timezone
from django.db.models import Sum
from .models import Farmers, Admin, Product, MarketStatus, Purchase, Message, Fertilizer, FertilizerPurchase, Seed, SeedPurchase, Plant, PlantPurchase, FarmSupplyPurchase
from decimal import Decimal


# HOME
def home(request):
    return render(request, 'home.html')


# FARMER LOGIN
def login_view(request):
    error = None

    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        farmer = Farmers.objects.filter(email=email, password=password).first()

        if farmer:
            request.session['farmer_id'] = farmer.id
            return redirect('dashboard')
        else:
            error = "Invalid email or password"

    return render(request, 'login.html', {'error': error})


# REGISTER
def register(request):
    error = None

    if request.method == 'POST':
        if Farmers.objects.filter(email=request.POST.get('email')).exists():
            error = "Farmer already exists"
        else:
            Farmers.objects.create(
                name=request.POST.get('name'),
                email=request.POST.get('email'),
                password=request.POST.get('password'),
                phone=request.POST.get('phone'),
                place=request.POST.get('place'),
                address=request.POST.get('address'),
                join_date=timezone.now()
            )
            return redirect('login')

    return render(request, 'register.html', {'error': error})


# DASHBOARD
def dashboard(request):
    farmer_id = request.session.get('farmer_id')
    if not farmer_id:
        return redirect('login')

    farmer = Farmers.objects.get(id=farmer_id)
    market_status = get_market_status()
    
    total_earnings = Purchase.objects.filter(farmer=farmer).aggregate(Sum('farmer_amount'))['farmer_amount__sum'] or 0
    total_fertilizer_purchases = FertilizerPurchase.objects.filter(farmer=farmer).aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    total_seed_purchases = SeedPurchase.objects.filter(farmer=farmer).aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    total_plant_purchases = PlantPurchase.objects.filter(farmer=farmer).aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    
    amount_spent_on_farm_supplies = total_fertilizer_purchases + total_seed_purchases + total_plant_purchases
    current_balance = total_earnings - amount_spent_on_farm_supplies
    unread_messages = Message.objects.filter(receiver=farmer, is_read=False).count()

    return render(request, 'dashboard.html', {
        'farmer': farmer,
        'market_status': market_status,
        'total_earnings': total_earnings,
        'total_fertilizer_purchases': total_fertilizer_purchases,
        'total_seed_purchases': total_seed_purchases,
        'total_plant_purchases': total_plant_purchases,
        'amount_spent_on_farm_supplies': amount_spent_on_farm_supplies,
        'current_balance': current_balance,
        'unread_messages': unread_messages
    })


def get_market_status():
    status, _ = MarketStatus.objects.get_or_create(
        id=1,
        defaults={'is_open': False}
    )
    return status


def add_product(request):
    farmer_id = request.session.get('farmer_id')
    if not farmer_id:
        return redirect('login')

    farmer = Farmers.objects.get(id=farmer_id)
    market_status = get_market_status()
    error = None

    if request.method == 'POST':
        if not market_status.is_open:
            error = "Market is currently closed. You cannot add products at this time."
        else:
            Product.objects.create(
                farmer=farmer,
                name=request.POST.get('name', '').strip(),
                description=request.POST.get('description', '').strip(),
                price=request.POST.get('price') or 0,
                unit=request.POST.get('unit', '').strip(),
                category=request.POST.get('category', '').strip(),
                quantity=request.POST.get('quantity') or 0,
                image=request.FILES.get('image'),
                is_available=True
            )
            return redirect('dashboard')

    return render(request, 'add_product.html', {
        'farmer': farmer,
        'market_status': market_status,
        'error': error
    })


def view_products(request):
    farmer_id = request.session.get('farmer_id')
    if not farmer_id:
        return redirect('login')

    farmer = Farmers.objects.get(id=farmer_id)
    products = Product.objects.filter(farmer=farmer).order_by('-created_at')

    return render(request, 'view_products.html', {
        'farmer': farmer,
        'products': products
    })


def explore_products(request):
    market_status = get_market_status()
    if market_status.is_open:
        products = Product.objects.select_related('farmer').filter(is_available=True)
    else:
        products = None
    
    return render(request, 'explore.html', {
        'market_status': market_status,
        'products': products
    })


# LOGOUT
def logout_view(request):
    request.session.flush()
    return redirect('home')


def farmer_profile(request):
    farmer_id = request.session.get('farmer_id')
    if not farmer_id:
        return redirect('login')
    
    farmer = Farmers.objects.get(id=farmer_id)
    return render(request, 'farmer_profile.html', {'farmer': farmer})


def edit_profile(request):
    farmer_id = request.session.get('farmer_id')
    if not farmer_id:
        return redirect('login')
    
    farmer = Farmers.objects.get(id=farmer_id)
    if request.method == 'POST':
        farmer.name = request.POST.get('name')
        farmer.email = request.POST.get('email')
        farmer.phone = request.POST.get('phone')
        farmer.place = request.POST.get('place')
        farmer.address = request.POST.get('address')
        farmer.save()
        messages.success(request, 'Profile updated successfully.')
        return redirect('farmer_profile')
    
    return render(request, 'edit_profile.html', {'farmer': farmer})


def change_password(request):
    farmer_id = request.session.get('farmer_id')
    if not farmer_id:
        return redirect('login')
    
    farmer = Farmers.objects.get(id=farmer_id)
    
    if request.method == 'POST':
        current_password = request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        
        if current_password != farmer.password:
            messages.error(request, 'Current password is incorrect.')
            return redirect('change_password')
            
        if new_password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return redirect('change_password')
            
        farmer.password = new_password
        farmer.save()
        messages.success(request, 'Password changed successfully.')
        return redirect('farmer_profile')
        
    return render(request, 'change_password.html', {'farmer': farmer})


# MESSAGES
from django.db.models import Q

def farmers_list(request):
    farmer_id = request.session.get('farmer_id')
    if not farmer_id:
        return redirect('login')

    current_farmer = Farmers.objects.get(id=farmer_id)
    other_farmers = Farmers.objects.exclude(id=farmer_id)

    return render(request, 'farmers_list.html', {
        'farmer': current_farmer,
        'farmers': other_farmers
    })


def chat(request, other_farmer_id):
    farmer_id = request.session.get('farmer_id')
    if not farmer_id:
        return redirect('login')

    current_farmer = Farmers.objects.get(id=farmer_id)
    other_farmer = Farmers.objects.get(id=other_farmer_id)

    # Mark unread messages from this other farmer as read
    Message.objects.filter(sender=other_farmer, receiver=current_farmer, is_read=False).update(is_read=True)

    if request.method == 'POST':
        message_text = request.POST.get('message', '').strip()
        if message_text:
            Message.objects.create(
                sender=current_farmer,
                receiver=other_farmer,
                message=message_text
            )
            return redirect('chat', other_farmer_id=other_farmer_id)

    # Fetch chat history
    chat_history = Message.objects.filter(
        Q(sender=current_farmer, receiver=other_farmer) | 
        Q(sender=other_farmer, receiver=current_farmer)
    ).order_by('timestamp')

    return render(request, 'chat.html', {
        'farmer': current_farmer,
        'other_farmer': other_farmer,
        'chat_history': chat_history
    })


# ADMIN LOGIN
def admin_login(request):
    error = None

    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')

        admin = Admin.objects.filter(email=email, password=password).first()

        if admin:
            request.session['admin_id'] = admin.id
            return redirect('admin_dashboard')
        else:
            error = "Invalid email or password"

    return render(request, 'admin_login.html', {'error': error})


# ADMIN DASHBOARD
def admin_dashboard(request):
    admin_id = request.session.get('admin_id')

    if not admin_id:
        return redirect('admin_login')

    admin = Admin.objects.get(id=admin_id)
    market_status = get_market_status()

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'open':
            market_status.is_open = True
            market_status.save()
        elif action == 'close':
            market_status.is_open = False
            market_status.save()
        return redirect('admin_dashboard')

    product_revenue = Purchase.objects.aggregate(Sum('admin_amount'))['admin_amount__sum'] or 0
    
    fertilizer_revenue = FertilizerPurchase.objects.aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    seed_revenue = SeedPurchase.objects.aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    plant_revenue = PlantPurchase.objects.aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    
    farm_supplies_revenue = fertilizer_revenue + seed_revenue + plant_revenue
    overall_revenue = product_revenue + farm_supplies_revenue
    
    total_farmers = Farmers.objects.count()
    total_products = Product.objects.count()
    total_orders = Purchase.objects.count()

    return render(request, 'admin_dashboard.html', {
        'admin': admin,
        'market_status': market_status,
        'total_farmers': total_farmers,
        'total_products': total_products,
        'total_orders': total_orders,
        'product_revenue': product_revenue,
        'farm_supplies_revenue': farm_supplies_revenue,
        'overall_revenue': overall_revenue
    })


# ADMIN LOGOUT
def admin_logout(request):
    request.session.flush()
    return redirect('home')


# FARMER LIST (FIXED)
def admin_farmers(request):
    admin_id = request.session.get('admin_id')

    if not admin_id:
        return redirect('admin_login')

    farmers = Farmers.objects.all()

    return render(request, 'admin_farmers.html', {
        'farmers': farmers
    })


def about(request):
    return render(request, 'about.html')


def purchase(request, product_id):
    market_status = get_market_status()
    if not market_status.is_open:
        return redirect('explore_products')

    product = Product.objects.get(id=product_id)
    error = None

    if request.method == 'POST':
        customer_name = request.POST.get('customer_name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        quantity_to_buy = int(request.POST.get('quantity'))

        if quantity_to_buy > product.quantity:
            error = "Insufficient stock available."
        else:
            total_amount = product.price * quantity_to_buy
            farmer_amount = total_amount * Decimal('0.80')
            admin_amount = total_amount * Decimal('0.20')

            purchase = Purchase.objects.create(
                customer_name=customer_name,
                phone=phone,
                address=address,
                product=product,
                farmer=product.farmer,
                quantity=quantity_to_buy,
                unit=product.unit,
                price_per_unit=product.price,
                total_amount=total_amount,
                farmer_amount=farmer_amount,
                admin_amount=admin_amount
            )

            product.quantity -= quantity_to_buy
            if product.quantity == 0:
                product.is_available = False
            product.save()

            request.session['last_purchase_id'] = purchase.id

            return redirect('purchase_success')

    return render(request, 'purchase.html', {
        'product': product,
        'error': error
    })


def purchase_success(request):
    purchase_id = request.session.get('last_purchase_id')
    context = {}
    if purchase_id:
        try:
            purchase_obj = Purchase.objects.get(id=purchase_id)
            context = {
                'customer_name': purchase_obj.customer_name,
                'product': purchase_obj.product,
                'quantity': purchase_obj.quantity,
                'price_per_unit': purchase_obj.price_per_unit,
                'total_amount': purchase_obj.total_amount,
                'farmer_amount': purchase_obj.farmer_amount,
                'admin_amount': purchase_obj.admin_amount
            }
        except Purchase.DoesNotExist:
            pass
    return render(request, 'purchase_success.html', context)


def admin_products(request):
    admin_id = request.session.get('admin_id')
    if not admin_id:
        return redirect('admin_login')
    products = Product.objects.select_related('farmer').all()
    return render(request, 'admin_products.html', {'products': products})


def admin_purchases(request):
    admin_id = request.session.get('admin_id')
    if not admin_id:
        return redirect('admin_login')
    purchases = Purchase.objects.select_related('product', 'farmer').all().order_by('-purchase_date')
    total_revenue = Purchase.objects.aggregate(Sum('admin_amount'))['admin_amount__sum'] or 0
    return render(request, 'admin_purchases.html', {
        'purchases': purchases,
        'total_revenue': total_revenue
    })


def farmer_purchase_history(request):
    farmer_id = request.session.get('farmer_id')
    if not farmer_id:
        return redirect('login')

    farmer = Farmers.objects.get(id=farmer_id)
    purchases = Purchase.objects.filter(farmer=farmer).select_related('product').order_by('-purchase_date')
    total_earnings = purchases.aggregate(Sum('farmer_amount'))['farmer_amount__sum'] or 0

    return render(request, 'farmer_purchase_history.html', {
        'farmer': farmer,
        'purchases': purchases,
        'total_earnings': total_earnings
    })


# FARM SUPPLIES ADMIN VIEWS
def admin_farm_supplies(request):
    admin_id = request.session.get('admin_id')
    if not admin_id:
        return redirect('admin_login')
    
    fertilizers = Fertilizer.objects.all().order_by('-created_at')
    seeds = Seed.objects.all().order_by('-created_at')
    plants = Plant.objects.all().order_by('-created_at')
    
    return render(request, 'admin_farm_supplies.html', {
        'fertilizers': fertilizers,
        'seeds': seeds,
        'plants': plants
    })

def admin_add_supply(request, item_type):
    admin_id = request.session.get('admin_id')
    if not admin_id:
        return redirect('admin_login')
        
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        price = request.POST.get('price')
        quantity_available = request.POST.get('quantity_available')
        is_available = request.POST.get('is_available') == 'on'
        image = request.FILES.get('image')
        
        if item_type == 'fertilizer':
            unit = request.POST.get('unit')
            Fertilizer.objects.create(name=name, description=description, price_per_kg=price, quantity_available=quantity_available, unit=unit, is_available=is_available, image=image)
        elif item_type == 'seed':
            unit = request.POST.get('unit')
            seed_type = request.POST.get('seed_type')
            Seed.objects.create(name=name, description=description, price=price, quantity_available=quantity_available, unit=unit, seed_type=seed_type, is_available=is_available, image=image)
        elif item_type == 'plant':
            plant_category = request.POST.get('plant_category')
            Plant.objects.create(name=name, description=description, price=price, quantity_available=quantity_available, plant_category=plant_category, is_available=is_available, image=image)
            
        return redirect('admin_farm_supplies')
        
    return render(request, 'admin_add_supply.html', {'item_type': item_type})

def admin_edit_supply(request, item_type, item_id):
    admin_id = request.session.get('admin_id')
    if not admin_id:
        return redirect('admin_login')
        
    if item_type == 'fertilizer':
        item = Fertilizer.objects.get(id=item_id)
    elif item_type == 'seed':
        item = Seed.objects.get(id=item_id)
    elif item_type == 'plant':
        item = Plant.objects.get(id=item_id)
    
    if request.method == 'POST':
        item.name = request.POST.get('name')
        item.description = request.POST.get('description')
        if item_type == 'fertilizer':
            item.price_per_kg = request.POST.get('price')
            item.unit = request.POST.get('unit')
        elif item_type == 'seed':
            item.price = request.POST.get('price')
            item.unit = request.POST.get('unit')
            item.seed_type = request.POST.get('seed_type')
        elif item_type == 'plant':
            item.price = request.POST.get('price')
            item.plant_category = request.POST.get('plant_category')
            
        item.quantity_available = request.POST.get('quantity_available')
        item.is_available = request.POST.get('is_available') == 'on'
        if request.FILES.get('image'):
            item.image = request.FILES.get('image')
        item.save()
        return redirect('admin_farm_supplies')
        
    return render(request, 'admin_edit_supply.html', {'item': item, 'item_type': item_type})

def admin_delete_supply(request, item_type, item_id):
    admin_id = request.session.get('admin_id')
    if not admin_id:
        return redirect('admin_login')
        
    if item_type == 'fertilizer':
        Fertilizer.objects.get(id=item_id).delete()
    elif item_type == 'seed':
        Seed.objects.get(id=item_id).delete()
    elif item_type == 'plant':
        Plant.objects.get(id=item_id).delete()
        
    return redirect('admin_farm_supplies')

def admin_farm_supply_history(request):
    admin_id = request.session.get('admin_id')
    if not admin_id:
        return redirect('admin_login')
        
    purchases = FarmSupplyPurchase.objects.select_related('farmer').all().order_by('-purchase_date')
    
    return render(request, 'admin_farm_supply_history.html', {'purchases': purchases})


# FARM SUPPLIES FARMER VIEWS
def farm_supplies_list(request):
    farmer_id = request.session.get('farmer_id')
    if not farmer_id:
        return redirect('login')
        
    farmer = Farmers.objects.get(id=farmer_id)
    fertilizers = Fertilizer.objects.filter(is_available=True, quantity_available__gt=0).order_by('-created_at')
    seeds = Seed.objects.filter(is_available=True, quantity_available__gt=0).order_by('-created_at')
    plants = Plant.objects.filter(is_available=True, quantity_available__gt=0).order_by('-created_at')
    
    return render(request, 'farm_supplies_list.html', {
        'farmer': farmer,
        'fertilizers': fertilizers,
        'seeds': seeds,
        'plants': plants
    })

def buy_farm_supply(request, item_type, item_id):
    farmer_id = request.session.get('farmer_id')
    if not farmer_id:
        return redirect('login')
        
    farmer = Farmers.objects.get(id=farmer_id)
    
    if item_type == 'fertilizer':
        item = Fertilizer.objects.get(id=item_id)
        item_price = item.price_per_kg
    elif item_type == 'seed':
        item = Seed.objects.get(id=item_id)
        item_price = item.price
    elif item_type == 'plant':
        item = Plant.objects.get(id=item_id)
        item_price = item.price
        
    total_earnings = Purchase.objects.filter(farmer=farmer).aggregate(Sum('farmer_amount'))['farmer_amount__sum'] or Decimal('0.00')
    fert_spent = FertilizerPurchase.objects.filter(farmer=farmer).aggregate(Sum('total_amount'))['total_amount__sum'] or Decimal('0.00')
    seed_spent = SeedPurchase.objects.filter(farmer=farmer).aggregate(Sum('total_amount'))['total_amount__sum'] or Decimal('0.00')
    plant_spent = PlantPurchase.objects.filter(farmer=farmer).aggregate(Sum('total_amount'))['total_amount__sum'] or Decimal('0.00')
    
    amount_spent_on_supplies = fert_spent + seed_spent + plant_spent
    current_balance = total_earnings - amount_spent_on_supplies
    
    error = None
    
    if request.method == 'POST':
        quantity_to_buy = int(request.POST.get('quantity', 0))
        
        if quantity_to_buy <= 0:
            error = "Invalid quantity."
        elif quantity_to_buy > item.quantity_available:
            error = f"Only {item.quantity_available} available."
        else:
            total_amount = item_price * Decimal(quantity_to_buy)
            if current_balance < total_amount:
                error = "Insufficient balance."
            else:
                if item_type == 'fertilizer':
                    FertilizerPurchase.objects.create(farmer=farmer, fertilizer=item, quantity=quantity_to_buy, price_per_kg=item_price, total_amount=total_amount)
                elif item_type == 'seed':
                    SeedPurchase.objects.create(farmer=farmer, seed=item, quantity=quantity_to_buy, price_per_unit=item_price, total_amount=total_amount)
                elif item_type == 'plant':
                    PlantPurchase.objects.create(farmer=farmer, plant=item, quantity=quantity_to_buy, price_per_unit=item_price, total_amount=total_amount)
                
                purchase = FarmSupplyPurchase.objects.create(
                    farmer=farmer,
                    item_name=item.name,
                    item_type=item_type,
                    quantity=quantity_to_buy,
                    price_per_unit=item_price,
                    total_amount=total_amount
                )
                
                item.quantity_available -= quantity_to_buy
                item.save()
                
                request.session['last_supply_purchase_id'] = purchase.id
                return redirect('farm_supply_purchase_success')
                
    return render(request, 'buy_farm_supply.html', {
        'farmer': farmer,
        'item': item,
        'item_type': item_type,
        'item_price': item_price,
        'current_balance': current_balance,
        'error': error
    })

def farm_supply_purchase_success(request):
    farmer_id = request.session.get('farmer_id')
    if not farmer_id:
        return redirect('login')
        
    purchase_id = request.session.get('last_supply_purchase_id')
    context = {}
    
    if purchase_id:
        try:
            farmer = Farmers.objects.get(id=farmer_id)
            purchase_obj = FarmSupplyPurchase.objects.get(id=purchase_id)
            
            total_earnings = Purchase.objects.filter(farmer=farmer).aggregate(Sum('farmer_amount'))['farmer_amount__sum'] or Decimal('0.00')
            fert_spent = FertilizerPurchase.objects.filter(farmer=farmer).aggregate(Sum('total_amount'))['total_amount__sum'] or Decimal('0.00')
            seed_spent = SeedPurchase.objects.filter(farmer=farmer).aggregate(Sum('total_amount'))['total_amount__sum'] or Decimal('0.00')
            plant_spent = PlantPurchase.objects.filter(farmer=farmer).aggregate(Sum('total_amount'))['total_amount__sum'] or Decimal('0.00')
            current_balance = total_earnings - (fert_spent + seed_spent + plant_spent)
            
            context = {
                'farmer': farmer,
                'item_name': purchase_obj.item_name,
                'item_type': purchase_obj.item_type.capitalize() if purchase_obj.item_type else '',
                'quantity': purchase_obj.quantity,
                'price_per_unit': purchase_obj.price_per_unit,
                'total_amount': purchase_obj.total_amount,
                'current_balance': current_balance
            }
        except Exception:
            pass
            
    return render(request, 'farm_supply_purchase_success.html', context)

def farmer_farm_supply_history(request):
    farmer_id = request.session.get('farmer_id')
    if not farmer_id:
        return redirect('login')
        
    farmer = Farmers.objects.get(id=farmer_id)
    purchases = FarmSupplyPurchase.objects.filter(farmer=farmer).order_by('-purchase_date')
    
    return render(request, 'farmer_farm_supply_history.html', {
        'farmer': farmer,
        'purchases': purchases
    })