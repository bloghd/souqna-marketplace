from django.contrib import admin
from .models import Category, Listing, ListingImage

class ListingImageInline(admin.TabularInline):
    model = ListingImage
    extra = 1

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'icon')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ('title', 'price', 'category', 'seller', 'created_at', 'is_promoted')
    list_filter = ('category', 'condition', 'is_promoted', 'created_at')
    search_fields = ('title', 'description', 'location')
    inlines = [ListingImageInline]
    readonly_fields = ('slug', 'views', 'created_at', 'updated_at')
