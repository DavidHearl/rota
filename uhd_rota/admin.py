from django.contrib import admin
from .models import Clinic, Staff, TimetableEntry, AnnualLeave, StaffAssignment

admin.site.register(Clinic)
admin.site.register(Staff)
admin.site.register(TimetableEntry)
admin.site.register(AnnualLeave)
admin.site.register(StaffAssignment)
