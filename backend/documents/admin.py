from django.contrib import admin
from .models import Document, Chunk

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'source_type', 'processed', 'uploaded_at')
    list_filter = ('source_type', 'processed')
    search_fields = ('title', 'content')
    readonly_fields = ('uploaded_at',)

@admin.register(Chunk)
class ChunkAdmin(admin.ModelAdmin):
    list_display = ('id', 'document', 'chunk_index')
    list_filter = ('document',)
    search_fields = ('content',)
    raw_id_fields = ('document',)