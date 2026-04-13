"""
accounts/management/commands/seed_data.py

Usage:
    python manage.py seed_data

Creates:
  • Superuser admin account
  • Talathi user
  • 3 sample Family Head users
  • 3 sample families (Rodkar, Patil, Shinde) with members
  • Default document categories
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from families.models import Family, FamilyMember
from documents.models import DocumentCategory

User = get_user_model()


CATEGORIES = [
    ("Aadhaar Card",       "bi-credit-card-2-front",  "Aadhaar identity document"),
    ("Ration Card",        "bi-card-list",             "PDS ration card"),
    ("Birth Certificate",  "bi-file-earmark-text",    "Birth registration certificate"),
    ("Death Certificate",  "bi-file-earmark-x",       "Death registration certificate"),
    ("Land Record",        "bi-map",                   "7/12 Satbara or land ownership"),
    ("Income Certificate", "bi-cash-stack",            "Tehsildar income certificate"),
    ("Caste Certificate",  "bi-file-earmark-person",  "Caste / category certificate"),
    ("School Certificate", "bi-mortarboard",           "School leaving or mark sheet"),
    ("Medical Record",     "bi-heart-pulse",           "Health / medical documents"),
    ("Voter ID",           "bi-person-badge",          "Election commission voter card"),
]

FAMILIES = [
    {
        "head_name":   "Ramesh Rodkar",
        "phone":       "9876543210",
        "address":     "House No. 12, Gaav Road, Tal. Khed",
        "village":     "Gaav",
        "ward_number": 1,
        "ration_card": "RC-001-RODKAR",
        "username":    "ramesh_rodkar",
        "members": [
            ("Sunita Rodkar",   "SPOUSE",   "F"),
            ("Arun Rodkar",     "SON",      "M"),
            ("Priya Rodkar",    "DAUGHTER", "F"),
            ("Anand Rodkar",    "FATHER",   "M"),
        ],
    },
    {
        "head_name":   "Suresh Patil",
        "phone":       "9876543211",
        "address":     "House No. 45, Main Street, Gaav",
        "village":     "Gaav",
        "ward_number": 2,
        "ration_card": "RC-002-PATIL",
        "username":    "suresh_patil",
        "members": [
            ("Rekha Patil",  "SPOUSE",   "F"),
            ("Rahul Patil",  "SON",      "M"),
            ("Rohit Patil",  "SON",      "M"),
        ],
    },
    {
        "head_name":   "Anil Shinde",
        "phone":       "9876543212",
        "address":     "House No. 8, Near Temple, Gaav",
        "village":     "Gaav",
        "ward_number": 1,
        "ration_card": "RC-003-SHINDE",
        "username":    "anil_shinde",
        "members": [
            ("Meena Shinde",    "SPOUSE",   "F"),
            ("Vijay Shinde",    "SON",      "M"),
            ("Pooja Shinde",    "DAUGHTER", "F"),
            ("Ramabai Shinde",  "MOTHER",   "F"),
            ("Ganesh Shinde",   "BROTHER",  "M"),
        ],
    },
]


class Command(BaseCommand):
    help = "Seed the database with demo data for Gaav DMS"

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING("=== Gaav DMS – Seeding Data ===\n"))

        # ── 1. Superuser ──────────────────────────────────────────────────────
        if not User.objects.filter(username="admin").exists():
            admin = User.objects.create_superuser(
                username="admin",
                email="admin@gaavdms.local",
                password="Admin@123",
                first_name="System",
                last_name="Admin",
                role="ADMIN",
                is_approved=True,
                village_name="Gaav",
            )
            self.stdout.write(self.style.SUCCESS("  ✓ Superuser 'admin' created  (password: Admin@123)"))
        else:
            admin = User.objects.get(username="admin")
            self.stdout.write("  – Superuser 'admin' already exists")

        # ── 2. Talathi ────────────────────────────────────────────────────────
        if not User.objects.filter(username="talathi").exists():
            User.objects.create_user(
                username="talathi",
                email="talathi@gaavdms.local",
                password="Talathi@123",
                first_name="Gram",
                last_name="Sevak",
                role="TALATHI",
                is_approved=True,
                village_name="Gaav",
            )
            self.stdout.write(self.style.SUCCESS("  ✓ Talathi user created        (password: Talathi@123)"))
        else:
            self.stdout.write("  – Talathi user already exists")

        # ── 3. Document Categories ────────────────────────────────────────────
        created_cats = 0
        for name, icon, desc in CATEGORIES:
            _, created = DocumentCategory.objects.get_or_create(
                name=name,
                defaults={"icon": icon, "description": desc, "is_active": True},
            )
            if created:
                created_cats += 1
        self.stdout.write(self.style.SUCCESS(f"  ✓ {created_cats} document categories created"))

        # ── 4. Families + Members + Users ─────────────────────────────────────
        for fdata in FAMILIES:
            # Create login user for family head
            fuser, u_created = User.objects.get_or_create(
                username=fdata["username"],
                defaults={
                    "first_name":    fdata["head_name"].split()[0],
                    "last_name":     " ".join(fdata["head_name"].split()[1:]),
                    "email":         f"{fdata['username']}@gaavdms.local",
                    "role":          "FAMILY",
                    "is_approved":   True,
                    "village_name":  fdata["village"],
                },
            )
            if u_created:
                fuser.set_password("Family@123")
                fuser.save()

            # Create Family record
            family, f_created = Family.objects.get_or_create(
                head_name=fdata["head_name"],
                defaults={
                    "phone":       fdata["phone"],
                    "address":     fdata["address"],
                    "village":     fdata["village"],
                    "ward_number": fdata["ward_number"],
                    "ration_card": fdata["ration_card"],
                    "head_user":   fuser,
                    "created_by":  admin,
                },
            )

            if f_created:
                # Add SELF member (head)
                FamilyMember.objects.create(
                    family=family,
                    full_name=fdata["head_name"],
                    relation="SELF",
                    gender="M",
                )
                # Add other members
                for mname, relation, gender in fdata["members"]:
                    FamilyMember.objects.create(
                        family=family,
                        full_name=mname,
                        relation=relation,
                        gender=gender,
                    )
                self.stdout.write(
                    self.style.SUCCESS(
                        f"  ✓ Family '{family.head_name}' created  "
                        f"({family.member_count} members)  "
                        f"login: {fdata['username']} / Family@123"
                    )
                )
            else:
                self.stdout.write(f"  – Family '{family.head_name}' already exists")

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS("=== Seed complete! ==="))
        self.stdout.write("")
        self.stdout.write("  Login credentials:")
        self.stdout.write("    admin          / Admin@123    (Superuser)")
        self.stdout.write("    talathi        / Talathi@123  (Talathi/Gram Sevak)")
        self.stdout.write("    ramesh_rodkar  / Family@123   (Family Head)")
        self.stdout.write("    suresh_patil   / Family@123   (Family Head)")
        self.stdout.write("    anil_shinde    / Family@123   (Family Head)")
        self.stdout.write("")
