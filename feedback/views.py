from django.shortcuts import render
from .models import Rating, Feedback

def feedback_list(request):
    ratings = Rating.objects.all()
    feedbacks = Feedback.objects.all()
    return render(request, 'feedback/feedback_list.html', {'ratings': ratings, 'feedbacks': feedbacks})
