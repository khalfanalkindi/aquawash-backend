from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from common.models import ListChild, ListParent
from rbac.models import Permission, Role, RolePermission
from rbac.permission_registry import get_all_permission_codes, get_role_permission_map
from sales.models import Customer, Invoice

User = get_user_model()


class PermissionEnforcementTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.cashier_role = Role.objects.create(code='cashier', name='Cashier')
        cls.admin_role = Role.objects.create(code='admin', name='Administrator')

        permissions = {}
        for code in get_all_permission_codes():
            module = code.split('.')[0].title()
            permissions[code] = Permission.objects.create(code=code, name=code, module=module)

        for code in get_role_permission_map()['cashier']:
            RolePermission.objects.create(role=cls.cashier_role, permission=permissions[code])

        for code in get_all_permission_codes():
            RolePermission.objects.create(role=cls.admin_role, permission=permissions[code])

        cls.cashier = User.objects.create_user(
            username='cashier-test',
            password='cashier-test',
            role=cls.cashier_role,
        )
        cls.admin = User.objects.create_user(
            username='admin-test',
            password='admin-test',
            role=cls.admin_role,
        )

        parent, _ = ListParent.objects.get_or_create(
            code='invoice_status',
            defaults={'name': 'Invoice Status', 'is_active': True},
        )
        pending, _ = ListChild.objects.get_or_create(
            parent=parent,
            code='pending',
            defaults={'name': 'Pending', 'is_active': True},
        )

        from operations.models import Branch

        cls.branch = Branch.objects.create(code='TST', name='Test Branch')
        customer = Customer.objects.create(type='individual', name='Test Customer', phone='96890000000')
        cls.invoice = Invoice.objects.create(
            invoice_number='INV-TEST-1',
            branch=cls.branch,
            customer=customer,
            status=pending,
            subtotal='1.000',
            total='1.000',
            created_by=cls.admin,
        )

    def _auth(self, user):
        self.client.force_authenticate(user=user)

    def test_cashier_cannot_delete_invoice(self):
        self._auth(self.cashier)
        url = reverse('invoice-detail', kwargs={'pk': self.invoice.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_delete_invoice(self):
        invoice = Invoice.objects.create(
            invoice_number='INV-TEST-2',
            branch=self.branch,
            customer=self.invoice.customer,
            status=self.invoice.status,
            subtotal='1.000',
            total='1.000',
            created_by=self.admin,
        )
        self._auth(self.admin)
        url = reverse('invoice-detail', kwargs={'pk': invoice.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_cashier_cannot_list_users(self):
        self._auth(self.cashier)
        response = self.client.get('/api/auth/users/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_permission_registry_endpoint(self):
        response = self.client.get('/api/common/permission-registry/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['permissions']), len(get_all_permission_codes()))
