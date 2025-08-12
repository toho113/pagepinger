from django.contrib import admin
from .models import Query, NotificationSetting

@admin.register(Query)
class QueryAdmin(admin.ModelAdmin):
    list_display = ('url', 'regex', 'is_active', 'last_checked', 'last_result')
    list_filter = ('is_active', 'last_result')
    search_fields = ('url', 'regex')

@admin.register(NotificationSetting)
class NotificationSettingAdmin(admin.ModelAdmin):
    list_display = ('query', 'method', 'target', 'is_enabled')
    list_filter = ('method', 'is_enabled')
    search_fields = ('target',)