"""
documents/models.py
DocumentCategory + Document models with upload, verify, download tracking
"""
import os
from django.db import models
from django.conf import settings
from families.models import Family

#
# def document_upload_path(instance, filename):
#     """Store files under media/documents/family_<id>/<filename>"""
#     return f"documents/family_{instance.family.pk}/{filename}"

def document_upload_path(instance, filename):
    return f"media/documents/family_{instance.family.pk}/{filename}"


class DocumentCategory(models.Model):
    """E.g. Aadhaar, Ration Card, Land Record, Birth Certificate …"""
    name        = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon        = models.CharField(max_length=50, default='bi-file-earmark', help_text='Bootstrap Icons class')
    is_active   = models.BooleanField(default=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name        = 'Document Category'
        verbose_name_plural = 'Document Categories'
        ordering            = ['name']

    def __str__(self):
        return self.name


class Document(models.Model):
    """A document file linked to a family."""

    class Status(models.TextChoices):
        PENDING  = 'PENDING',  'Pending Verification'
        VERIFIED = 'VERIFIED', 'Verified'
        REJECTED = 'REJECTED', 'Rejected'

    family      = models.ForeignKey(Family, on_delete=models.CASCADE, related_name='documents')
    member      = models.ForeignKey(
        'families.FamilyMember', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='documents',
        help_text='Leave blank for family-level document'
    )
    category    = models.ForeignKey(DocumentCategory, on_delete=models.SET_NULL, null=True, related_name='documents')
    title       = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    file        = models.FileField(upload_to=document_upload_path)
    file_size   = models.PositiveIntegerField(default=0, help_text='Bytes')
    status      = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)

    # Timestamps & actors
    uploaded_at = models.DateTimeField(auto_now_add=True)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name='documents_uploaded'
    )
    verified_at = models.DateTimeField(null=True, blank=True)
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='documents_verified'
    )
    rejection_reason = models.TextField(blank=True)
    expiry_date      = models.DateField(null=True, blank=True, help_text='Document expiry if applicable')
    is_active        = models.BooleanField(default=True)
    download_count   = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name        = 'Document'
        verbose_name_plural = 'Documents'
        ordering            = ['-uploaded_at']

    def __str__(self):
        return f"{self.title} – {self.family.head_name}"

    @property
    def filename(self):
        return os.path.basename(self.file.name)

    @property
    def file_size_kb(self):
        return round(self.file_size / 1024, 1)

    @property
    def extension(self):
        _, ext = os.path.splitext(self.file.name)
        return ext.lower()

    @property
    def is_image(self):
        return self.extension in ('.jpg', '.jpeg', '.png', '.gif', '.webp')

    def save(self, *args, **kwargs):
        # Auto-fill file_size on create
        if self.file and not self.pk:
            self.file_size = self.file.size
        super().save(*args, **kwargs)
