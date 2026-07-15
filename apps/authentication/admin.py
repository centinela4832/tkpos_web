from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import UserProfile


class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'get_rol', 'is_staff', 'is_active')

    def get_rol(self, obj):
        try:
            return obj.profile.get_rol_display()
        except:
            return '-'
    get_rol.short_description = 'Rol'
    get_rol.admin_order_field = 'profile__rol'


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'rol', 'puede_vender')
    list_filter = ('rol', 'puede_vender')
    search_fields = ('user__username', 'user__email')
    list_editable = ('rol', 'puede_vender')


admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)
