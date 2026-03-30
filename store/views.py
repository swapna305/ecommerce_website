from django.shortcuts import render, redirect
from .models import Product, Cart, Order
from .forms import ProductForm
from django.db.models import Q

# Home
def home(request):
    query = request.GET.get('q')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')

    products = Product.objects.all()

    # Search filter
    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )

    # Price filter
    if min_price:
        products = products.filter(price__gte=min_price)

    if max_price:
        products = products.filter(price__lte=max_price)

    return render(request, 'store/home.html', {
        'products': products,
        'query': query
    })
       
# Add Product
def add_product(request):
    form = ProductForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        form.save()
        return redirect('home')
    return render(request, 'store/add_product.html', {'form': form})

# Delete Product
def delete_product(request, id):
    product = Product.objects.get(id=id)
    product.delete()
    return redirect('home')

# Add to Cart
def add_to_cart(request, id):
    product = Product.objects.get(id=id)
    Cart.objects.create(product=product)
    return redirect('cart')

# Cart View
def cart(request):
    items = Cart.objects.all()
    total = sum(item.product.price * item.quantity for item in items)
    return render(request, 'store/cart.html', {'items': items, 'total': total})

# Increase Quantity
def increase_quantity(request, id):
    item = Cart.objects.get(id=id)
    item.quantity += 1
    item.save()
    return redirect('cart')

# Decrease Quantity
def decrease_quantity(request, id):
    item = Cart.objects.get(id=id)
    if item.quantity > 1:
        item.quantity -= 1
        item.save()
    return redirect('cart')

# Remove Item
def remove_item(request, id):
    item = Cart.objects.get(id=id)
    item.delete()
    return redirect('cart')

# Place Order
def place_order(request):
    items = Cart.objects.all()
    for item in items:
        Order.objects.create(product=item.product, quantity=item.quantity)
    items.delete()
    return render(request, 'store/order_success.html')