"""
accounts/models.py
CustomUser model with Admin / Talathi / FamilyHead roles
"""
from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    """
    Extended user model supporting three roles:
      ADMIN     – System administrator (full access)
      TALATHI   – Village officer / Gram Sevak
      FAMILY    – Head of a family (read own family docs)
    """

    class Role(models.TextChoices):
        ADMIN   = 'ADMIN',   'Admin / System Manager'
        TALATHI = 'TALATHI', 'Talathi / Gram Sevak'
        FAMILY  = 'FAMILY',  'Family Head'

    role         = models.CharField(max_length=10, choices=Role.choices, default=Role.FAMILY)
    phone        = models.CharField(max_length=15, blank=True)
    village_name = models.CharField(max_length=100, default='Gaav')
    address      = models.TextField(blank=True)
    is_approved  = models.BooleanField(
        default=False,
        help_text='Admin must approve before user can log in'
    )
    profile_pic  = models.ImageField(upload_to='profiles/', blank=True, null=True)
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name      = 'User'
        verbose_name_plural = 'Users'
        ordering          = ['-created_at']

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    # ── Convenience properties ────────────────────────────────────────────────
    @property
    def is_admin_role(self):
        return self.role == self.Role.ADMIN

    @property
    def is_talathi(self):
        return self.role == self.Role.TALATHI

    @property
    def is_family_head(self):
        return self.role == self.Role.FAMILY

    def can_access(self):
        """Superusers and approved users can log in."""
        return self.is_superuser or self.is_approved
