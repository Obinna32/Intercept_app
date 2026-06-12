# bulk_buys/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import BulkProduct, BulkBuyPool, PoolContribution
from .forms import BulkPoolCreateForm, PoolContributionForm
from users.models import User # For type checking if needed
from decimal import Decimal
from django.utils import timezone

@login_required
def bulk_product_list(request):
    products = BulkProduct.objects.all().order_by('name')
    return render(request, 'bulk_buys/product_list.html', {'products': products})

@login_required
def bulk_pool_list(request):
    # Display active pools a student can join, and pools the current user created
    active_pools = BulkBuyPool.objects.filter(is_active=True, is_fulfilled=False).exclude(creator=request.user).order_by('-created_at')
    my_pools = BulkBuyPool.objects.filter(creator=request.user).order_by('-created_at')

    context = {
        'active_pools': active_pools,
        'my_pools': my_pools,
    }
    return render(request, 'bulk_buys/pool_list.html', context)

@login_required
def bulk_pool_create(request):
    # Only students can create pools (based on user_type)
    if request.user.user_type != 'student':
        messages.error(request, "Only student accounts can create bulk buy pools.")
        return redirect('bulk_pool_list') # Redirect to list if not a student

    if request.method == 'POST':
        form = BulkPoolCreateForm(request.POST)
        if form.is_valid():
            pool = form.save(commit=False)
            pool.creator = request.user
            # Calculate initial target amount based on product price
            product = pool.product
            pool.target_amount = product.current_wholesale_price_per_unit * pool.target_quantity
            pool.save()
            messages.success(request, f"Bulk Buy Pool for {pool.product.name} created successfully!")
            return redirect('bulk_pool_list') # Redirect to the list of pools
        else:
            for field in form:
                for error in field.errors:
                    messages.error(request, f"{field.label}: {error}")
            messages.error(request, "Error creating pool. Please check your input.")
    else:
        form = BulkPoolCreateForm()
    return render(request, 'bulk_buys/pool_create.html', {'form': form})

@login_required
def bulk_pool_detail(request, pk):
    pool = get_object_or_404(BulkBuyPool, pk=pk)
    
    # Prevent creator from contributing to their own pool via this path (they already "created" it)
    # Or allow, depending on business logic. For now, let's keep it separate.
    # if request.user == pool.creator:
    #     messages.info(request, "You are the creator of this pool.")
    #     # return redirect('bulk_pool_list') # Redirect if you want to strictly separate

    contributions = pool.contributions.all().order_by('-contributed_at')
    
    # Calculate remaining quantity and amount needed
    remaining_quantity = pool.target_quantity - pool.current_quantity
    remaining_amount = pool.target_amount - pool.current_amount

    context = {
        'pool': pool,
        'contributions': contributions,
        'remaining_quantity': remaining_quantity,
        'remaining_amount': remaining_amount,
        'contribution_form': PoolContributionForm(), # Pass an empty form for contribution
    }
    return render(request, 'bulk_buys/pool_detail.html', context)


@login_required
def bulk_pool_contribute(request, pk):
    pool = get_object_or_404(BulkBuyPool, pk=pk)

    # Basic validations
    if request.user.user_type != 'student':
        messages.error(request, "Only student accounts can contribute to bulk buy pools.")
        return redirect('bulk_pool_detail', pk=pk)
    
    if request.user == pool.creator:
        messages.warning(request, "You are the creator of this pool. You cannot contribute to your own pool using this method.")
        return redirect('bulk_pool_detail', pk=pk)

    if not pool.is_active or pool.is_fulfilled:
        messages.error(request, "This pool is not active or has already been fulfilled.")
        return redirect('bulk_pool_detail', pk=pk)

    if request.method == 'POST':
        form = PoolContributionForm(request.POST)
        if form.is_valid():
            quantity_to_contribute = form.cleaned_data['quantity_to_contribute']

            # Calculate the amount for this quantity based on the current product price
            product_price_per_unit = pool.product.current_wholesale_price_per_unit
            amount_for_contribution = quantity_to_contribute * product_price_per_unit

            # Check if contribution exceeds remaining quantity
            if quantity_to_contribute > (pool.target_quantity - pool.current_quantity):
                messages.error(request, "Your contribution quantity exceeds the remaining quantity needed for this pool.")
                return redirect('bulk_pool_detail', pk=pk)
            
            # --- OPay Integration Placeholder ---
            # In a real app, you would initiate an OPay payment here.
            # If payment is successful, then you proceed with saving the contribution.
            # For this basic build, we'll simulate success.
            opay_transaction_id = "OPAY_SIM_TRX_" + str(request.user.id) + "_" + str(pool.id) + "_" + str(PoolContribution.objects.count() + 1)
            # ------------------------------------

            # Create the PoolContribution
            PoolContribution.objects.create(
                pool=pool,
                contributor=request.user,
                quantity_contributed=quantity_to_contribute,
                amount_contributed=amount_for_contribution,
                transaction_id=opay_transaction_id, # Use simulated ID
            )

            # Update the BulkBuyPool's current totals
            pool.current_quantity += quantity_to_contribute
            pool.current_amount += amount_for_contribution

            # Check if the pool is now fulfilled
            if pool.current_quantity >= pool.target_quantity:
                pool.is_fulfilled = True
                pool.is_active = False # No more contributions once fulfilled
                pool.fulfilled_at = timezone.now()
                messages.success(request, f"Pool for {pool.product.name} has been fulfilled!")

            pool.save()
            messages.success(request, f"Successfully contributed {quantity_to_contribute} {pool.product.unit_of_measure} to the {pool.product.name} pool for &#8358;{amount_for_contribution:.2f}.")
            return redirect('bulk_pool_detail', pk=pk)
        else:
            for field in form:
                for error in field.errors:
                    messages.error(request, f"{field.label}: {error}")
            messages.error(request, "Error processing contribution. Please check your input.")
    
    # If GET request or form is invalid, redirect back to detail page with errors
    return redirect('bulk_pool_detail', pk=pk)