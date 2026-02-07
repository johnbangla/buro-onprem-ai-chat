from django.db import models

class Table(models.Model):
    name = models.CharField(max_length=128, unique=True)   # e.g. SCOTT.LOAN_REGISTER
    domain = models.CharField(max_length=64, default="dw") # loan/savings/hr/dw
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Column(models.Model):
    table = models.ForeignKey(Table, on_delete=models.CASCADE, related_name="columns")
    name = models.CharField(max_length=128)               # e.g. BRANCH_CODE
    dtype = models.CharField(max_length=64, blank=True)   # e.g. NUMBER/VARCHAR2
    is_sensitive = models.BooleanField(default=False)
    description = models.TextField(blank=True)

    class Meta:
        unique_together = [("table", "name")]

    def __str__(self):
        return f"{self.table.name}.{self.name}"

class JoinRule(models.Model):
    left_table = models.ForeignKey(Table, on_delete=models.CASCADE, related_name="join_left")
    right_table = models.ForeignKey(Table, on_delete=models.CASCADE, related_name="join_right")
    left_column = models.CharField(max_length=128)
    right_column = models.CharField(max_length=128)
    join_type = models.CharField(max_length=16, default="INNER")  # INNER/LEFT
    note = models.TextField(blank=True)

    def __str__(self):
        return f"{self.left_table}({self.left_column}) -> {self.right_table}({self.right_column})"
