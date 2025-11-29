from django.db import models
from django.utils import timezone
import json

class Task(models.Model):
    title = models.CharField(max_length=200)
    due_date = models.DateField()
    estimated_hours = models.FloatField()
    importance = models.IntegerField()  # 1-10 scale
    dependencies = models.JSONField(default=list)  # list of task IDs
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.title} (Importance: {self.importance}, Due: {self.due_date})"
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'due_date': self.due_date.isoformat(),
            'estimated_hours': self.estimated_hours,
            'importance': self.importance,
            'dependencies': self.dependencies
        }