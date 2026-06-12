# orders_deliveries/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils import timezone
from .models import Order, DeliveryTask, LinkProfile
from users.models import User # For type checking if needed
from decimal import Decimal

# Helper function to check if user is a 'link'
def is_link(user):
    return user.is_authenticated and user.user_type == 'link'

@login_required
@user_passes_test(is_link, login_url='/login/') # Ensure only Link users can access
def link_dashboard(request):
    link_profile = get_object_or_404(LinkProfile, user=request.user)

    # Available tasks (unassigned, or assigned but not completed)
    # For hot meals: Order status 'ready' or 'out_for_delivery'
    # For bulk buys: Order status 'fulfilled' and awaiting pickup
    
    # New orders needing delivery (status = pending/preparing, no task yet)
    # For hot meals, orders generally move to 'ready' then a task is created.
    # For bulk, the pool is fulfilled, then an order is created, then a task.

    # Let's simplify: Available tasks are those with status 'assigned' but no link,
    # or 'assigned' to the current link, but not completed.
    
    # Get tasks that are either unassigned or assigned to current link and not complete
    available_tasks = DeliveryTask.objects.filter(assigned_link__isnull=True).order_by('assigned_at')
    my_active_tasks = DeliveryTask.objects.filter(assigned_link=link_profile, status__in=['assigned', 'picked_up', 'in_transit']).order_by('-assigned_at')
    my_completed_tasks = DeliveryTask.objects.filter(assigned_link=link_profile, status='completed').order_by('-completed_at')

    context = {
        'link_profile': link_profile,
        'available_tasks': available_tasks,
        'my_active_tasks': my_active_tasks,
        'my_completed_tasks': my_completed_tasks,
    }
    return render(request, 'orders_deliveries/link_dashboard.html', context)

@login_required
@user_passes_test(is_link, login_url='/login/')
def link_accept_task(request, pk):
    task = get_object_or_404(DeliveryTask, pk=pk)
    link_profile = get_object_or_404(LinkProfile, user=request.user)

    if request.method == 'POST':
        if task.assigned_link is None: # Only accept if unassigned
            task.assigned_link = link_profile
            task.status = 'assigned'
            task.assigned_at = timezone.now()
            task.save()

            # Update the associated order's status
            if task.order.order_type == 'meal' and task.order.status == 'ready':
                task.order.status = 'out_for_delivery'
                task.order.save()
            
            messages.success(request, f"You have accepted delivery task for Order #{task.order.id}.")
        else:
            messages.error(request, "This task has already been assigned to someone else.")
        return redirect('link_dashboard')
    return redirect('link_dashboard') # Redirect if not a POST request

@login_required
@user_passes_test(is_link, login_url='/login/')
def link_pickup_task(request, pk):
    task = get_object_or_404(DeliveryTask, pk=pk)
    link_profile = get_object_or_404(LinkProfile, user=request.user)

    if request.method == 'POST':
        if task.assigned_link == link_profile and task.status == 'assigned':
            task.status = 'picked_up'
            task.picked_up_at = timezone.now()
            task.save()

            # Update the associated order's status
            if task.order.order_type == 'bulk' and task.order.status == 'pending': # Bulk order might be pending until picked up
                task.order.status = 'out_for_delivery'
                task.order.save()
            elif task.order.order_type == 'meal' and task.order.status == 'out_for_delivery': # Already set, but ensure
                pass # Keep as is
            else:
                 task.order.status = 'out_for_delivery' # Catch-all for other cases
                 task.order.save()

            messages.success(request, f"Task #{task.order.id} marked as picked up.")
        else:
            messages.error(request, "You cannot pick up this task.")
        return redirect('link_dashboard')
    return redirect('link_dashboard')

@login_required
@user_passes_test(is_link, login_url='/login/')
def link_complete_task(request, pk):
    task = get_object_or_404(DeliveryTask, pk=pk)
    link_profile = get_object_or_404(LinkProfile, user=request.user)

    if request.method == 'POST':
        if task.assigned_link == link_profile and task.status in ['picked_up', 'in_transit']:
            task.status = 'completed'
            task.completed_at = timezone.now()
            task.save()

            # Update the associated order's status
            task.order.status = 'delivered'
            task.order.delivered_at = timezone.now()
            task.order.save()

            messages.success(request, f"Delivery task for Order #{task.order.id} completed! Earnings: &#8358;{task.f:.2f}.")
        else:
            messages.error(request, "You cannot complete this task.")
        return redirect('link_dashboard')
    return redirect('link_dashboard')

# Utility function for admin to create delivery tasks from orders (e.g., when meal is ready)
# This might be an admin action or a separate background process.
# For now, we'll manually create tasks in admin for testing.
def create_delivery_task_for_order(order):
    # Example logic: if order needs delivery and no task exists
    if not hasattr(order, 'delivery_task'):
        DeliveryTask.objects.create(
            order=order,
            pickup_location=order.vendor.name if order.order_type == 'meal' else 'Intercept Warehouse', # Simplified
            delivery_location=order.delivery_address,
            fee=Decimal('500.00'), # Flat fee as discussed
            status='assigned', # Initially assigned, awaiting a Link to accept
            # assigned_link will be null initially
        )
        return True
    return False