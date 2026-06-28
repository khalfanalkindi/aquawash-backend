from django.core.management.base import BaseCommand
from django.db import transaction

from catalog.models import Entity, LaundryService, Product
from common.models import ListChild, ListParent, ShopSettings
from operations.models import Branch, Inventory, Stakeholder, StockItem, UserBranch
from rbac.models import Permission, Role, RolePermission, User
from rbac.permission_registry import (
    get_permission_definitions,
    get_role_definitions,
    get_role_permission_map,
)
from sales.models import Customer


class Command(BaseCommand):
    help = 'Seed demo data for AquaWash backend'

    @transaction.atomic
    def handle(self, *args, **options):
        self._seed_lists()
        self._seed_permissions_and_roles()
        self._seed_branches()
        self._seed_users()
        self._seed_shop_settings()
        self._seed_catalog()
        self._seed_customers()
        self._seed_inventory()
        self._seed_stakeholders()
        self.stdout.write(self.style.SUCCESS('Seed data ready'))

    def _seed_lists(self):
        list_seeds = {
            'invoice_status': [('pending', 'Pending'), ('completed', 'Completed'), ('cancelled', 'Cancelled')],
            'payment_status': [('unpaid', 'Unpaid'), ('partial', 'Partial'), ('paid', 'Paid'), ('refunded', 'Refunded')],
            'payment_method': [('cash', 'Cash'), ('card', 'Card'), ('transfer', 'Transfer')],
        }
        for parent_code, children in list_seeds.items():
            parent, _ = ListParent.objects.get_or_create(
                code=parent_code,
                defaults={'name': parent_code.replace('_', ' ').title(), 'is_active': True},
            )
            for index, (code, name) in enumerate(children):
                ListChild.objects.get_or_create(
                    parent=parent,
                    code=code,
                    defaults={'name': name, 'sort_order': index, 'is_active': True},
                )

    def _seed_permissions_and_roles(self):
        permissions = {}
        for item in get_permission_definitions():
            perm, _ = Permission.objects.get_or_create(
                code=item['code'],
                defaults={
                    'name': item['name'],
                    'module': item['module'],
                    'is_active': True,
                },
            )
            permissions[item['code']] = perm

        roles = {}
        for item in get_role_definitions():
            role, _ = Role.objects.get_or_create(
                code=item['code'],
                defaults={
                    'name': item['name'],
                    'description': item['description'],
                    'is_active': True,
                },
            )
            if role.name != item['name'] or role.description != item['description']:
                role.name = item['name']
                role.description = item['description']
                role.save(update_fields=['name', 'description'])
            roles[item['code']] = role

        for role_code, perm_codes in get_role_permission_map().items():
            role = roles[role_code]
            for code in perm_codes:
                RolePermission.objects.get_or_create(role=role, permission=permissions[code])

        self.permissions = permissions
        self.roles = roles

    def _seed_branches(self):
        branches_data = [
            ('MCT-KHW', 'AquaWash — Al Khuwair', 'أكواواش — الخوير', 'Al Khuwair, Muscat', '968 2200 1234'),
            ('MCT-QUR', 'AquaWash — Al Qurum', 'أكواواش — القرم', 'Al Qurum, Muscat', '968 2200 5678'),
            ('SHR-MAIN', 'AquaWash — Sohar', 'أكواواش — صحار', 'Sohar Industrial Area', '968 2680 9000'),
        ]
        self.branches = []
        for code, name, name_ar, address, phone in branches_data:
            branch, _ = Branch.objects.get_or_create(
                code=code,
                defaults={
                    'name': name,
                    'name_ar': name_ar,
                    'address': address,
                    'phone': phone,
                    'is_active': True,
                },
            )
            self.branches.append(branch)

    def _seed_users(self):
        demo, created = User.objects.get_or_create(
            username='demo',
            defaults={
                'full_name': 'Demo User',
                'role': self.roles['admin'],
                'is_active': True,
                'is_staff': True,
                'is_superuser': True,
            },
        )
        if created:
            demo.set_password('demo')
            demo.save()
            self.stdout.write(self.style.SUCCESS('Created demo user (demo/demo)'))

        holder, created = User.objects.get_or_create(
            username='holder1',
            defaults={
                'full_name': 'Holder Device 1',
                'role': self.roles['holder'],
                'is_active': True,
            },
        )
        if created:
            holder.set_password('holder1')
            holder.save()

        cashier, created = User.objects.get_or_create(
            username='cashier1',
            defaults={
                'full_name': 'Ahmed Al Balushi',
                'role': self.roles['cashier'],
                'is_active': True,
            },
        )
        if created:
            cashier.set_password('cashier1')
            cashier.save()

        user_branches = {
            'demo': (self.branches, self.branches[0]),
            'holder1': (self.branches[:2], self.branches[0]),
            'cashier1': ([self.branches[1]], self.branches[1]),
        }
        for username, (branches, default_branch) in user_branches.items():
            user = User.objects.get(username=username)
            UserBranch.objects.filter(user=user).delete()
            for branch in branches:
                UserBranch.objects.create(
                    user=user,
                    branch=branch,
                    is_default=(branch.id == default_branch.id),
                )

    def _seed_shop_settings(self):
        ShopSettings.objects.get_or_create(
            shop_name='AquaWash Laundry',
            defaults={
                'shop_name_ar': 'مغاسل أكواواش',
                'tagline': 'Professional Laundry & Dry Cleaning',
                'phone': '968 2200 1234',
                'address': 'Muscat, Sultanate of Oman',
                'currency': 'OMR',
                'invoice_prefix': 'INV',
            },
        )

    def _seed_catalog(self):
        entities = [
            ('Cap', 'قبعة', 'cap'),
            ('T-Shirt', 'تيشيرت', 'shirt'),
            ('Omani Dishdasha', 'دشداشة عمانية', 'dishdasha'),
        ]
        services = [
            ('Wash', 'غسيل', 'wash', 60),
            ('Iron', 'كي', 'iron', 30),
            ('Wash & Iron', 'غسيل وكي', 'wash-iron', 90),
        ]
        entity_objs = []
        for name, name_ar, icon in entities:
            obj, _ = Entity.objects.get_or_create(name=name, defaults={'name_ar': name_ar, 'icon': icon})
            entity_objs.append(obj)

        service_objs = []
        for name, name_ar, icon, duration in services:
            obj, _ = LaundryService.objects.get_or_create(
                name=name,
                defaults={'name_ar': name_ar, 'icon': icon, 'duration_minutes': duration},
            )
            service_objs.append(obj)

        prices = {
            ('Cap', 'Wash'): '0.500',
            ('T-Shirt', 'Wash'): '0.800',
            ('Omani Dishdasha', 'Wash & Iron'): '2.200',
        }
        for (ent_name, svc_name), price in prices.items():
            entity = next(e for e in entity_objs if e.name == ent_name)
            service = next(s for s in service_objs if s.name == svc_name)
            Product.objects.get_or_create(
                entity=entity,
                service=service,
                defaults={
                    'name': f'{entity.name} — {service.name}',
                    'name_ar': f'{entity.name_ar} — {service.name_ar}',
                    'price': price,
                    'icon': service.icon,
                },
            )

    def _seed_customers(self):
        customers = [
            ('individual', 'Mohammed Al Harthi', 'محمد الحارثي', '96891234567'),
            ('company', 'Grand Muscat Hotel', 'فندق مسقط الكبير', '96824561234'),
        ]
        for ctype, name, name_ar, phone in customers:
            Customer.objects.get_or_create(
                phone=phone,
                defaults={'type': ctype, 'name': name, 'name_ar': name_ar},
            )

    def _seed_inventory(self):
        items = [
            ('EQ-WASH-25', 'Industrial Washer 25kg', 'غسالة صناعية 25 كغ', 'equipment', 'pcs', 1),
            ('CON-DET-20', 'Laundry Detergent (20L)', 'منظف غسيل 20 لتر', 'consumable', 'drum', 5),
        ]
        stock_objs = []
        for sku, name, name_ar, category, unit, min_qty in items:
            obj, _ = StockItem.objects.get_or_create(
                sku=sku,
                defaults={
                    'name': name,
                    'name_ar': name_ar,
                    'category': category,
                    'unit': unit,
                    'min_quantity': min_qty,
                },
            )
            stock_objs.append(obj)

        for branch in self.branches[:2]:
            for stock in stock_objs:
                Inventory.objects.get_or_create(
                    branch=branch,
                    stock_item=stock,
                    defaults={'quantity': 5},
                )

    def _seed_stakeholders(self):
        Stakeholder.objects.get_or_create(
            name='Gulf Detergents LLC',
            defaults={
                'type': 'supplier',
                'name_ar': 'خليج للمنظفات',
                'phone': '96824551111',
                'is_active': True,
            },
        )
