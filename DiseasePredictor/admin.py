from django.contrib import admin
from Accounts.models import Predicted_Diseases


@admin.register(Predicted_Diseases)
class PredictedDiseasesAdmin(admin.ModelAdmin):
    """
    Admin configuration for the Predicted_Diseases model.
    This allows viewing the last prediction result in the admin panel.
    """
    list_display = ('id', 'consult_doctor', 'diseases')
    readonly_fields = ('diseases', 'diseases_prob', 'consult_doctor')

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return True