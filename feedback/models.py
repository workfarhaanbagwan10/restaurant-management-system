from django.db import models
from django.contrib.auth.models import User
from orders.models import Order
from customers.models import Customer
from menu.models import MenuItem
from staff.models import StaffProfile

class Rating(models.Model):
    RATING_TYPES = [
        ('restaurant', 'Restaurant Overall'),
        ('order', 'Order Experience'),
        ('menu_item', 'Menu Item'),
        ('staff', 'Staff Service'),
    ]
    
    rating_type = models.CharField(max_length=20, choices=RATING_TYPES)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    score = models.IntegerField(choices=[(i, i) for i in range(1, 6)])  # 1-5 stars
    title = models.CharField(max_length=100, blank=True)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Optional related objects
    order = models.ForeignKey(Order, on_delete=models.CASCADE, null=True, blank=True)
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE, null=True, blank=True)
    staff = models.ForeignKey(StaffProfile, on_delete=models.CASCADE, null=True, blank=True)
    
    def __str__(self):
        return f"{self.get_rating_type_display()} - {self.score}/5 by {self.customer.full_name}"

class Feedback(models.Model):
    FEEDBACK_TYPES = [
        ('complaint', 'Complaint'),
        ('suggestion', 'Suggestion'),
        ('compliment', 'Compliment'),
        ('general', 'General Feedback'),
    ]
    
    STATUS_CHOICES = [
        ('new', 'New'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ]
    
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, null=True, blank=True)
    feedback_type = models.CharField(max_length=20, choices=FEEDBACK_TYPES)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    priority = models.CharField(max_length=10, choices=[
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ], default='medium')
    
    # Management fields
    assigned_to = models.ForeignKey(StaffProfile, on_delete=models.SET_NULL, null=True, blank=True)
    response = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.feedback_type.title()}: {self.subject}"

class FeedbackResponse(models.Model):
    feedback = models.ForeignKey(Feedback, on_delete=models.CASCADE, related_name='responses')
    staff = models.ForeignKey(StaffProfile, on_delete=models.CASCADE)
    message = models.TextField()
    is_public = models.BooleanField(default=False)  # Whether customer can see this response
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Response to {self.feedback.subject} by {self.staff.user.get_full_name()}"

class Review(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    order = models.OneToOneField(Order, on_delete=models.CASCADE)
    overall_rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    food_quality = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    service_quality = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    ambiance = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    value_for_money = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    comments = models.TextField(blank=True)
    would_recommend = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Review for Order {self.order.order_number} by {self.customer.full_name}"
    
    @property
    def average_rating(self):
        ratings = [self.overall_rating, self.food_quality, self.service_quality, 
                  self.ambiance, self.value_for_money]
        return sum(ratings) / len(ratings)

class Survey(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.title

class SurveyQuestion(models.Model):
    QUESTION_TYPES = [
        ('rating', 'Rating Scale'),
        ('multiple_choice', 'Multiple Choice'),
        ('text', 'Text Answer'),
        ('yes_no', 'Yes/No'),
    ]
    
    survey = models.ForeignKey(Survey, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    question_type = models.CharField(max_length=20, choices=QUESTION_TYPES)
    is_required = models.BooleanField(default=True)
    order = models.IntegerField(default=0)
    
    def __str__(self):
        return f"{self.question_text[:50]}..."

class SurveyResponse(models.Model):
    survey = models.ForeignKey(Survey, on_delete=models.CASCADE)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    completed_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.customer.full_name} - {self.survey.title}"

class SurveyAnswer(models.Model):
    response = models.ForeignKey(SurveyResponse, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(SurveyQuestion, on_delete=models.CASCADE)
    answer_text = models.TextField(blank=True)
    rating_value = models.IntegerField(null=True, blank=True)
    
    def __str__(self):
        return f"Answer to {self.question.question_text[:30]}..."
