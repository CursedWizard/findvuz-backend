from django.contrib import admin
from universities.models import BugReport, SpecializationTemplate, Subject,City,EducationType,SpecType,Specialization,University,User
from universities.models import ShowcaseUniversity
from universities.models.programs import Program, ProgramTemplate

# Register your models here.
admin.site.register(City)
admin.site.register(EducationType)
admin.site.register(SpecType)
admin.site.register(ShowcaseUniversity)
admin.site.register(ProgramTemplate)

class ProgramAdmin(admin.ModelAdmin):
    readonly_fields = ('id',)
    search_fields = ['id','university__vuz_title']
    raw_id_fields = ("city", "university", "program_template", "required_subjects", "spec")

class SubjectAdmin(admin.ModelAdmin):
    readonly_fields = ('id',)

class UserAdmin(admin.ModelAdmin):
    raw_id_fields = ("favourite_universities", "favourite_specs", "favourite_programs")

class BugReportAdmin(admin.ModelAdmin):
    raw_id_fields = ("vuz", "spec", "program")

class VuzAdmin(admin.ModelAdmin):
    readonly_fields = ('id',)
    search_fields = ['id','vuz_title']
    raw_id_fields = ("subject_combinations",)

class SpecializationAdmin(admin.ModelAdmin):

    def save_model(self, request, obj, form, change):
        current_spec = Specialization.objects.get(id=obj.id)

        old_budget_seats = current_spec.spec_budget_seats
        new_budget_seats = obj.spec_budget_seats
        current_spec.university.vuz_budget_seats += (
            new_budget_seats - old_budget_seats)

        old_paid_seats = current_spec.spec_paid_seats
        new_paid_seats = obj.spec_paid_seats
        current_spec.university.vuz_paid_seats += (
            new_paid_seats - old_paid_seats)

        current_spec.university.save()

        super().save_model(request, obj, form, change)

    readonly_fields = ('id',)
    search_fields = ['id', 'university__vuz_title']

    raw_id_fields = ("city", "university", "spec_template", "required_subjects")

admin.site.register(User, UserAdmin)
admin.site.register(SpecializationTemplate)
admin.site.register(University, VuzAdmin)
admin.site.register(Specialization, SpecializationAdmin)
admin.site.register(BugReport, BugReportAdmin)
admin.site.register(Subject, SubjectAdmin)
admin.site.register(Program, ProgramAdmin)

