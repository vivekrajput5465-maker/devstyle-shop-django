from django.contrib import admin
from .models import Product, Order, OrderItem


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'stock', 'active')
    list_filter = ('category', 'active')
    search_fields = ('name', 'description')


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    readonly_fields = ('product', 'product_name', 'price', 'quantity')
    extra = 0
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'total', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('user__username', 'full_name')
    readonly_fields = ('user', 'full_name', 'phone', 'address', 'total', 'created_at')
    inlines = [OrderItemInline]

    def has_add_permission(self, request):
        return False

admin.site.site_header = 'DevStyle Shop Administration'
admin.site.site_title = 'DevStyle Admin'
