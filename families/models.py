"""
families/models.py
Family + FamilyMember models
"""
from django.db import models
from django.conf import settings


class Family(models.Model):
    """One family unit in the village."""

    head_user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='headed_family',
        help_text='Linked CustomUser account for this family head'
    )
    head_name    = models.CharField(max_length=150)
    phone        = models.CharField(max_length=15)
    email        = models.EmailField(blank=True)
    address      = models.TextField()
    village      = models.CharField(max_length=100, default='Gaav')
    ward_number  = models.PositiveSmallIntegerField(null=True, blank=True)
    ration_card  = models.CharField(max_length=50, blank=True, unique=True, null=True)
    aadhar_head  = models.CharField(max_length=12, blank=True, help_text='Aadhaar of family head (last 4 shown)')
    notes        = models.TextField(blank=True)
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)
    created_by   = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL, null=True,
        related_name='families_created'
    )

    class Meta:
        verbose_name        = 'Family'
        verbose_name_plural = 'Families'
        ordering            = ['head_name']

    def __str__(self):
        return f"{self.head_name} Family ({self.village})"

    @property
    def member_count(self):
        return self.members.count()


class FamilyMember(models.Model):
    """Individual member belonging to a Family."""

    GENDER_CHOICES = [('M', 'Male'), ('F', 'Female'), ('O', 'Other')]

    RELATION_CHOICES = [
        ('SELF',        'Self (Head)'),
        ('SPOUSE',      'Spouse'),
        ('SON',         'Son'),
        ('DAUGHTER',    'Daughter'),
        ('FATHER',      'Father'),
        ('MOTHER',      'Mother'),
        ('BROTHER',     'Brother'),
        ('SISTER',      'Sister'),
        ('GRANDFATHER', 'Grandfather'),
        ('GRANDMOTHER', 'Grandmother'),
        ('OTHER',       'Other'),
    ]

    family          = models.ForeignKey(Family, on_delete=models.CASCADE, related_name='members')
    full_name       = models.CharField(max_length=150)
    relation        = models.CharField(max_length=20, choices=RELATION_CHOICES)
    gender          = models.CharField(max_length=1, choices=GENDER_CHOICES)
    date_of_birth   = models.DateField(null=True, blank=True)
    aadhar_number   = models.CharField(max_length=12, blank=True)
    education       = models.CharField(max_length=100, blank=True)
    occupation      = models.CharField(max_length=100, blank=True)
    is_alive        = models.BooleanField(default=True)
    notes           = models.TextField(blank=True)
    created_at      = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name        = 'Family Member'
        verbose_name_plural = 'Family Members'
        ordering            = ['family', 'relation']

    def __str__(self):
        return f"{self.full_name} ({self.get_relation_display()} of {self.family.head_name})"

    @property
    def age(self):
        if self.date_of_birth:
            from datetime import date
            today = date.today()
            b = self.date_of_birth
            return today.year - b.year - ((today.month, today.day) < (b.month, b.day))
        return None
