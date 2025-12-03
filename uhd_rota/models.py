from django.db import models

class Clinic(models.Model):
    name = models.CharField(max_length=100, unique=True)
    
    def __str__(self):
        return self.name

class Staff(models.Model):
    name = models.CharField(max_length=100)
    # Add more fields as needed, e.g., role, email, etc.
    
    def __str__(self):
        return self.name

class TimetableEntry(models.Model):
    SHIFT_CHOICES = [
        ('AM', 'AM'),
        ('PM', 'PM'),
    ]
    date = models.DateField()
    shift = models.CharField(max_length=2, choices=SHIFT_CHOICES)
    clinics = models.ManyToManyField(Clinic)
    
    def __str__(self):
        clinic_names = ', '.join(c.name for c in self.clinics.all())
        return f"{self.date} {self.shift}: {clinic_names}"

class AnnualLeave(models.Model):
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE)
    date = models.DateField()
    reason = models.CharField(max_length=200, blank=True)
    
    class Meta:
        unique_together = ('staff', 'date')
    
    def __str__(self):
        return f"{self.staff.name} - {self.date}: {self.reason}"

class StaffAssignment(models.Model):
    SHIFT_CHOICES = [
        ('AM', 'AM'),
        ('PM', 'PM'),
    ]
    date = models.DateField()
    shift = models.CharField(max_length=2, choices=SHIFT_CHOICES)
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE)
    clinic = models.ForeignKey(Clinic, on_delete=models.CASCADE)
    
    class Meta:
        unique_together = ('date', 'shift', 'staff')
    
    def __str__(self):
        return f"{self.staff.name} - {self.date} {self.shift}: {self.clinic.name}"
