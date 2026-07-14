from rest_framework import serializers
from .models import Article

class ArticleSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.get_full_name', read_only=True)
    
    class Meta:
        model = Article
        fields = ['id', 'title', 'slug', 'category', 'excerpt', 'content', 'image',
                  'author', 'author_name', 'status', 'published_at', 'scheduled_at',
                  'meta_title', 'meta_description', 'created_at', 'updated_at']
        read_only_fields = ['id', 'slug', 'published_at', 'created_at', 'updated_at']