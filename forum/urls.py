from django.urls import path
from . import views

app_name = 'forum'

urlpatterns = [
    path('', views.forum_home, name='home'),
    path('category/<slug:slug>/', views.category_threads, name='category'),
    path('thread/<int:pk>/', views.thread_detail, name='thread_detail'),
    path('thread/create/', views.thread_create, name='thread_create'),
    path('thread/<int:pk>/upvote/', views.upvote_thread, name='upvote'),
    path('flag/<str:content_type>/<int:pk>/', views.flag_content, name='flag'),
    path('search/', views.search_threads, name='search'),
]
