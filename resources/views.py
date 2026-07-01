from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Resource, ResourceLog
from .forms import ResourceForm, UpdateStockForm


def resource_list(request):
    resources = Resource.objects.all()

    # Stock status counts
    total = resources.count()
    ok_count = sum(1 for r in resources if r.stock_status == 'ok')
    low_count = sum(1 for r in resources if r.stock_status == 'low')
    out_count = sum(1 for r in resources if r.stock_status == 'out')

    context = {
        'resources': resources,
        'total': total,
        'ok_count': ok_count,
        'low_count': low_count,
        'out_count': out_count,
    }
    return render(request, 'resources/resource_list.html', context)


def add_resource(request):
    if request.method == 'POST':
        form = ResourceForm(request.POST)
        if form.is_valid():
            resource = form.save()

            # create log
            ResourceLog.objects.create(
                resource=resource,
                action='add',
                quantity_changed=resource.quantity,
                reason='Initial stock added',
                updated_by='Admin'
            )

            messages.success(
                request,
                f"✅ {resource.get_resource_type_display()} added!"
            )
            return redirect('resource_list')
    else:
        form = ResourceForm()

    return render(request, 'resources/add_resource.html', {'form': form})


def update_stock(request, pk):
    resource = get_object_or_404(Resource, pk=pk)

    if request.method == 'POST':
        form = UpdateStockForm(request.POST)
        if form.is_valid():
            action = form.cleaned_data['action']
            qty = form.cleaned_data['quantity']
            reason = form.cleaned_data['reason']
            updated_by = form.cleaned_data['updated_by']

            # add updated stock
            if action == 'add':
                resource.quantity += qty
                msg = f"✅ {qty} units added!"
            else:
                if qty > resource.quantity:
                    messages.error(
                        request,
                        "❌ Out of stock! Please check the available quantity"
                    )
                    return redirect('update_stock', pk=pk)
                resource.quantity -= qty
                msg = f"✅ {qty} units removed!"

            resource.save()

            # create log
            ResourceLog.objects.create(
                resource=resource,
                action=action,
                quantity_changed=qty,
                reason=reason,
                updated_by=updated_by
            )

            messages.success(request, msg)
            return redirect('resource_list')
    else:
        form = UpdateStockForm()

    context = {'resource': resource, 'form': form}
    return render(request, 'resources/update_stock.html', context)


def resource_log(request, pk):
    resource = get_object_or_404(Resource, pk=pk)
    logs = ResourceLog.objects.filter(resource=resource)
    return render(request, 'resources/resource_log.html', {
        'resource': resource,
        'logs': logs
    })