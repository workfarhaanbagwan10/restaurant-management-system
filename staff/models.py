from django.db import models
from django.contrib.auth.models import User

class StaffProfile(models.Model):
    ROLE_CHOICES = [
        ('manager', 'Manager'),
        ('chef', 'Chef'),
        ('waiter', 'Waiter'),
        ('host', 'Host'),
        ('cashier', 'Cashier'),
        ('cleaner', 'Cleaner'),
    ]
    
    SHIFT_CHOICES = [
        ('morning', 'Morning (6AM-2PM)'),
        ('afternoon', 'Afternoon (2PM-10PM)'),
        ('evening', 'Evening (6PM-2AM)'),
        ('full_day', 'Full Day'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    employee_id = models.CharField(max_length=20, unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    phone = models.CharField(max_length=20)
    address = models.TextField()
    hire_date = models.DateField()
    salary = models.DecimalField(max_digits=8, decimal_places=2)
    shift = models.CharField(max_length=20, choices=SHIFT_CHOICES)
    is_active = models.BooleanField(default=True)
    emergency_contact = models.CharField(max_length=100, blank=True)
    emergency_phone = models.CharField(max_length=20, blank=True)
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.role}"

class StaffSchedule(models.Model):
    staff = models.ForeignKey(StaffProfile, on_delete=models.CASCADE, related_name='schedules')
    date = models.DateField()
    shift = models.CharField(max_length=20)
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_present = models.BooleanField(default=False)
    check_in = models.TimeField(null=True, blank=True)
    check_out = models.TimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.staff.user.get_full_name()} - {self.date}"

class StaffPerformance(models.Model):
    staff = models.ForeignKey(StaffProfile, on_delete=models.CASCADE, related_name='performance_reviews')
    review_date = models.DateField(auto_now_add=True)
    reviewer = models.ForeignKey(StaffProfile, on_delete=models.SET_NULL, null=True, related_name='reviews_given')
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    attendance_score = models.IntegerField(default=5)
    punctuality_score = models.IntegerField(default=5)
    teamwork_score = models.IntegerField(default=5)
    customer_service_score = models.IntegerField(default=5)
    efficiency_score = models.IntegerField(default=5)
    comments = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.staff.user.get_full_name()} - {self.review_date}"
    
    @property
    def average_score(self):
        return (self.rating + self.attendance_score + self.punctuality_score + 
                self.teamwork_score + self.customer_service_score + self.efficiency_score) / 6
