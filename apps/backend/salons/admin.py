from django.contrib import admin

from .models import Salon, SalonPhoto, SalonStaff


class SalonStaffInline(admin.TabularInline):
    model = SalonStaff
    extra = 1
    raw_id_fields = ('staff',)


class SalonPhotoInline(admin.TabularInline):
    model = SalonPhoto
    extra = 1


@admin.register(Salon)
class SalonAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'owner', 'is_active', 'created_at')
    search_fields = ('name', 'city', 'owner__user__phone_number')
    list_filter = ('is_active', 'city')
    raw_id_fields = ('owner',)
    inlines = [SalonPhotoInline, SalonStaffInline]


@admin.register(SalonStaff)
class SalonStaffAdmin(admin.ModelAdmin):
    list_display = ('staff', 'salon', 'is_active', 'joined_at')
    search_fields = ('staff__user__phone_number', 'salon__name')
    list_filter = ('is_active',)
    raw_id_fields = ('salon', 'staff')


@admin.register(SalonPhoto)
class SalonPhotoAdmin(admin.ModelAdmin):
    list_display = ('salon', 'is_cover', 'created_at')
    list_filter = ('is_cover',)
