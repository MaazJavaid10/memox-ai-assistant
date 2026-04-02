from django.contrib import admin
from .models import Lead, ConversationTurn

@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ('id', 'external_id', 'created_at')
    search_fields = ('external_id',)
    readonly_fields = ('created_at',)

@admin.register(ConversationTurn)
class ConversationTurnAdmin(admin.ModelAdmin):
    list_display = ('id', 'lead', 'role', 'created_at')
    list_filter = ('role', 'created_at')
    search_fields = ('message',)
    raw_id_fields = ('lead',)