from django.contrib.auth.models import AbstractUser
from django.db import models

class Department(models.TextChoices):
    HR = "HR", "HR"
    FINANCE = "FINANCE", "FINANCE"
    ACCOUNTS = "ACCOUNTS", "ACCOUNTS"
    IT = "IT", "IT"
    BRANCH = "BRANCH", "BRANCH"
    PUBLIC = "PUBLIC", "PUBLIC"

class User(AbstractUser):
    department = models.CharField(max_length=32, choices=Department.choices, default=Department.PUBLIC)
    is_department_admin = models.BooleanField(default=False)

    def can_query_domain(self, domain: str) -> bool:
        if self.is_superuser:
            return True
        if domain == "policy":
            return True
        if domain == "hr":
            return self.department in [Department.HR, Department.IT]
        if domain in ["loan", "savings", "dw"]:
            return self.department in [Department.FINANCE, Department.ACCOUNTS, Department.IT, Department.BRANCH]
        return False
