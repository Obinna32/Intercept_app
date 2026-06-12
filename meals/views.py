# meals/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Meal, MealCategory
from vendors.models import Vendor
from orders_deliveries.models import Order, OrderItem # For creating actual orders
from users.models import HealthProfile, User # For Therapeutic Wallet
from decimal import Decimal
import json # For handling JSONField tags

@login_required
def vendor_list(request):
    # Filter vendors based on the student's university if available in their profile
    user_university = None
    if hasattr(request.user, 'student_profile'):
        user_university = request.user.student_profile.university

    if user_university:
        vendors = Vendor.objects.filter(is_verified=True, university=user_university).order_by('name')
        messages.info(request, f"Showing vendors for {user_university}.")
    else:
        vendors = Vendor.objects.filter(is_verified=True).order_by('name')
        messages.warning(request, "Your university is not set. Showing all verified vendors.")

    return render(request, 'meals/vendor_list.html', {'vendors': vendors})

@login_required
def vendor_menu(request, pk):
    vendor = get_object_or_404(Vendor, pk=pk)
    meals = Meal.objects.filter(vendor=vendor, is_available=True).order_by('category__name', 'name')
    
    # Group meals by category for display
    grouped_meals = {}
    for meal in meals:
        category_name = meal.category.name if meal.category else "Uncategorized"
        if category_name not in grouped_meals:
            grouped_meals[category_name] = []
        grouped_meals[category_name].append(meal)

    return render(request, 'meals/vendor_menu.html', {'vendor': vendor, 'grouped_meals': grouped_meals})

@login_required
def add_to_order(request, meal_id):
    meal = get_object_or_404(Meal, pk=meal_id)
    
    # Use session to manage a temporary cart
    cart = request.session.get('cart', {})
    
    # Cart structure: {meal_id: {'quantity': X, 'price': Y, 'vendor_id': Z, 'vendor_name': A, 'meal_name': B}}
    str_meal_id = str(meal.id) # Session keys must be strings

    if str_meal_id in cart:
        cart[str_meal_id]['quantity'] += 1
    else:
        # Ensure all items in a cart are from the same vendor
        if cart and str(meal.vendor.id) != cart[list(cart.keys())[0]]['vendor_id']:
            messages.error(request, "You can only order from one vendor at a time. Please clear your cart or finish your current order.")
            return redirect('vendor_menu', pk=meal.vendor.id)

        cart[str_meal_id] = {
            'meal_id': meal.id,
            'name': meal.name,
            'price': float(meal.intercept_price),
            'quantity': 1,
            'vendor_id': meal.vendor.id,
            'vendor_name': meal.vendor.name,
            'image_url': meal.image.url if meal.image else None,
            'tags': meal.tags, # Store tags for therapeutic wallet
        }
    
    request.session['cart'] = cart
    messages.success(request, f"{meal.name} added to cart.")
    return redirect('vendor_menu', pk=meal.vendor.id)

@login_required
def remove_from_cart(request, meal_id):
    str_meal_id = str(meal_id)
    cart = request.session.get('cart', {})

    if str_meal_id in cart:
        item_name = cart[str_meal_id]['name']
        del cart[str_meal_id]
        request.session['cart'] = cart
        messages.info(request, f"{item_name} removed from cart.")
    
    return redirect('view_cart')

@login_required
def update_cart_item(request, meal_id):
    str_meal_id = str(meal_id)
    cart = request.session.get('cart', {})

    if str_meal_id in cart and request.method == 'POST':
        try:
            quantity = int(request.POST.get('quantity'))
            if quantity > 0:
                cart[str_meal_id]['quantity'] = quantity
                messages.success(request, f"Quantity updated for {cart[str_meal_id]['name']}.")
            else:
                del cart[str_meal_id] # Remove if quantity is 0
                messages.info(request, f"{cart[str_meal_id]['name']} removed from cart.")

            request.session['cart'] = cart
        except ValueError:
            messages.error(request, "Invalid quantity.")
    
    return redirect('view_cart')


@login_required
def view_cart(request):
    cart = request.session.get('cart', {})
    total_price = Decimal(0)
    cart_items = []

    # Therapeutic Wallet logic
    user_health_profile = None
    health_warnings = []
    if hasattr(request.user, 'health_profile'):
        user_health_profile = request.user.health_profile

    if user_health_profile:
        for item_id, item_data in cart.items():
            meal_warnings = []
            meal_tags = item_data.get('tags', []) # Should be a list of tags
            
            # Check for specific conditions
            if user_health_profile.has_diabetes and 'high_sugar' in meal_tags:
                meal_warnings.append("High sugar content (avoid for diabetes).")
            if user_health_profile.has_peptic_ulcer and 'spicy' in meal_tags:
                meal_warnings.append("Spicy food (avoid for peptic ulcer).")
            if user_health_profile.is_lactose_intolerant and 'lactose' in meal_tags:
                meal_warnings.append("Contains lactose (avoid for intolerance).")
            
            # Add more conditions here as needed, matching tags to health conditions
            # Example for other_conditions (would require more advanced NLP for parsing text)
            # if 'nuts' in user_health_profile.allergies.lower() and 'nuts' in [t.lower() for t in meal_tags]:
            #     meal_warnings.append("Contains nuts (allergy risk).")
            # Add more conditions as needed based on tags and profile
            # Example for general allergies/conditions if we parse them:
            # for allergy in user_health_profile.allergies.split(', '):
            #     if allergy and allergy.lower() in [tag.lower() for tag in meal_tags]:
            #         meal_warnings.append(f"Contains {allergy} (allergy risk).")


            if meal_warnings:
                health_warnings.append({
                    'meal_name': item_data['name'],
                    'warnings': meal_warnings,
                    # Add suggestion logic here later. For now, just warnings.
                })
            
            # Reconstruct cart item with Decimal for total price calculation
            item_data['price'] = Decimal(str(item_data['price'])) # Convert back to Decimal
            item_data['subtotal'] = item_data['price'] * item_data['quantity']
            total_price += item_data['subtotal']
            cart_items.append(item_data)
    else:
        # If no health profile, just calculate total
        for item_id, item_data in cart.items():
            item_data['price'] = Decimal(str(item_data['price']))
            item_data['subtotal'] = item_data['price'] * item_data['quantity']
            total_price += item_data['subtotal']
            cart_items.append(item_data)

    # Get vendor from the first item in cart (all items should be from same vendor)
    current_vendor = None
    if cart_items:
        vendor_id = cart_items[0]['vendor_id']
        current_vendor = get_object_or_404(Vendor, pk=vendor_id)

    context = {
        'cart_items': cart_items,
        'total_price': total_price,
        'health_warnings': health_warnings,
        'current_vendor': current_vendor,
    }
    return render(request, 'meals/cart.html', context)


@login_required
def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        messages.error(request, "Your cart is empty.")
        return redirect('view_cart')
    
    # Ensure user is a student
    if request.user.user_type != 'student':
        messages.error(request, "Only student accounts can place meal orders.")
        return redirect('home')

    # Get the vendor from the first item in the cart
    first_item_vendor_id = cart[list(cart.keys())[0]]['vendor_id']
    vendor = get_object_or_404(Vendor, pk=first_item_vendor_id)

    # Calculate total amount
    total_amount = Decimal(0)
    for item_id, item_data in cart.items():
        total_amount += Decimal(str(item_data['price'])) * item_data['quantity']
    
    # Get student's delivery address (assuming it's stored in StudentProfile or collected in a form)
    # For simplicity, let's use a dummy or student_profile's university for now.
    # A real implementation would have a form here to collect delivery address.
    delivery_address = "Unknown Campus Location"
    if hasattr(request.user, 'student_profile'):
        delivery_address = request.user.student_profile.university + " Campus" # Placeholder
    
    if request.method == 'POST':
        # This is where OPay payment would be initiated.
        # We'll simulate success for this basic build.

        # --- OPay Integration Placeholder ---
        opay_transaction_id = "OPAY_MEAL_TRX_" + str(request.user.id) + "_" + str(Order.objects.count() + 1)
        # ------------------------------------

        try:
            # Create the Order
            order = Order.objects.create(
                user=request.user,
                order_type='meal',
                vendor=vendor,
                total_amount=total_amount,
                delivery_address=delivery_address,
                status='pending',
                opay_transaction_id=opay_transaction_id,
            )

            # Create OrderItems from cart
            for item_id, item_data in cart.items():
                meal = get_object_or_404(Meal, pk=item_data['meal_id'])
                OrderItem.objects.create(
                    order=order,
                    meal=meal,
                    quantity=item_data['quantity'],
                    price_at_order=Decimal(str(item_data['price'])),
                )
            
            # Clear the cart after successful order
            request.session['cart'] = {} 
            messages.success(request, f"Order #{order.id} placed successfully! Your meal is being prepared by {vendor.name}.")
            # Redirect to order history or a confirmation page
            return redirect('order_history') # Will implement this next
        except Exception as e:
            messages.error(request, f"An error occurred during checkout: {e}")
            return redirect('view_cart')
    
    # For GET request, display checkout summary (which will be rendered by the template)
    context = {
        'cart_items': request.session.get('cart', {}).values(),
        'total_price': total_amount,
        'vendor': vendor,
        'delivery_address': delivery_address,
    }
    return render(request, 'meals/checkout.html', context)


@login_required
def order_history(request):
    # Retrieve all orders for the current user, ordered by most recent
    orders = Order.objects.filter(user=request.user, order_type='meal').order_by('-placed_at')
    
    # You might want to prefetch related items to avoid N+1 queries in template
    # orders = Order.objects.filter(user=request.user, order_type='meal').prefetch_related('items__meal').order_by('-placed_at')

    context = {
        'orders': orders,
    }
    return render(request, 'meals/order_history.html', context)