from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Category, Thread, Reply, Vote
from .forms import ThreadForm, ReplyForm

@login_required
def forum_home(request):
    categories = Category.objects.all()
    recent_threads = Thread.objects.filter(is_flagged=False)[:10]
    return render(request, 'forum/forum_home.html', {'categories': categories, 'recent_threads': recent_threads})

@login_required
def category_threads(request, slug):
    category = get_object_or_404(Category, slug=slug)
    threads = category.threads.filter(is_flagged=False)
    return render(request, 'forum/category_threads.html', {'category': category, 'threads': threads})

@login_required
def thread_detail(request, pk):
    thread = get_object_or_404(Thread, pk=pk)
    thread.views_count += 1
    thread.save(update_fields=['views_count'])
    replies = thread.replies.filter(is_flagged=False)
    if request.method == 'POST':
        form = ReplyForm(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.thread = thread
            reply.author = request.user
            reply.save()
            messages.success(request, 'Reply posted!')
            return redirect('forum:thread_detail', pk=pk)
    else:
        form = ReplyForm()
    return render(request, 'forum/thread_detail.html', {'thread': thread, 'replies': replies, 'form': form})

@login_required
def thread_create(request):
    if request.method == 'POST':
        form = ThreadForm(request.POST)
        if form.is_valid():
            t = form.save(commit=False)
            t.author = request.user
            t.save()
            messages.success(request, 'Thread created!')
            return redirect('forum:thread_detail', pk=t.pk)
    else:
        form = ThreadForm()
    return render(request, 'forum/thread_form.html', {'form': form})

@login_required
def upvote_thread(request, pk):
    thread = get_object_or_404(Thread, pk=pk)
    vote, created = Vote.objects.get_or_create(user=request.user, thread=thread, defaults={'vote_type': 'up'})
    if not created:
        vote.delete()
    return redirect('forum:thread_detail', pk=pk)

@login_required
def flag_content(request, content_type, pk):
    if content_type == 'thread':
        obj = get_object_or_404(Thread, pk=pk)
    else:
        obj = get_object_or_404(Reply, pk=pk)
    obj.is_flagged = True
    obj.save()
    messages.info(request, 'Content flagged for review.')
    return redirect(request.META.get('HTTP_REFERER', 'forum:home'))

@login_required
def search_threads(request):
    query = request.GET.get('q', '')
    threads = Thread.objects.filter(Q(title__icontains=query) | Q(content__icontains=query)) if query else Thread.objects.none()
    return render(request, 'forum/search_results.html', {'threads': threads, 'query': query})
