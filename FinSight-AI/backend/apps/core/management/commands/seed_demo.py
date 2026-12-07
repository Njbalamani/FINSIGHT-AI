from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta, date
from decimal import Decimal
import random
from apps.accounts.models import Role
from apps.customers.models import Customer, KYCRecord, BeneficialOwner, RiskProfile
from apps.transactions.models import BankAccount, Transaction
from apps.monitoring.services import seed_default_rules, update_customer_risk_profile
from apps.monitoring.models import WatchlistEntry, AMLAlert
from apps.core.models import Notification
from apps.ml_engine.services import train_model
from apps.transactions.services import compute_features
from apps.monitoring.services import evaluate_transaction_rules
from apps.ml_engine.services import score_transaction

class Command(BaseCommand):
    help = 'Seed synthetic demo data for FinSight AI (clearly labeled synthetic).'

    def handle(self, *args, **options):
        random.seed(42)
        seed_default_rules()
        roles = {}
        for name, _ in Role.NAME_CHOICES:
            roles[name], _ = Role.objects.get_or_create(name=name, defaults={'description': name.replace('_',' ').title()})
        User = get_user_model()
        users = [
            ('admin','admin@finsight.local','SUPER_ADMIN'),
            ('compliance','compliance@finsight.local','COMPLIANCE_OFFICER'),
            ('investigator','investigator@finsight.local','AML_INVESTIGATOR'),
            ('analyst','analyst@finsight.local','RISK_ANALYST'),
            ('kyc','kyc@finsight.local','KYC_OFFICER'),
            ('auditor','auditor@finsight.local','AUDITOR'),
        ]
        for username, email, role in users:
            u, created = User.objects.get_or_create(username=username, defaults={'email':email,'role':roles[role], 'is_staff': role=='SUPER_ADMIN', 'is_superuser': role=='SUPER_ADMIN'})
            if created:
                u.set_password('Password123!')
                u.save()
            else:
                if not u.role:
                    u.role = roles[role]; u.save(update_fields=['role'])

        if Customer.objects.count() == 0:
            sample = [
                ('CUST-1001','INDIVIDUAL','Asha','Menon','', 'asha.menon@example.test','+1000000001','US','1990-04-12', False,'CLEAR','VERIFIED'),
                ('CUST-1002','INDIVIDUAL','Ravi','Kumar','', 'ravi.kumar@example.test','+1000000002','IN','1986-09-01', False,'CLEAR','VERIFIED'),
                ('CUST-1003','BUSINESS','','','Nimbus Trading LLC', 'ops@nimbus.example.test','+1000000003','AE','', False,'NOT_SCREENED','PENDING'),
                ('CUST-1004','INDIVIDUAL','Lina','Haddad','', 'lina.h@example.test','+1000000004','GB','1982-01-25', True,'MATCH_REVIEW','IN_REVIEW'),
                ('CUST-1005','INDIVIDUAL','Daniel','Park','', 'dan.park@example.test','+1000000005','SG','1993-11-03', False,'CLEAR','VERIFIED'),
                ('CUST-1006','BUSINESS','','','Orchid Imports Ltd', 'contact@orchid.example.test','+1000000006','HK','', False,'CLEAR','VERIFIED'),
            ]
            for cid, ctype, fn, ln, bn, email, phone, country, dob, pep, sanc, kyc_status in sample:
                c = Customer.objects.create(customer_id=cid, customer_type=ctype, first_name=fn, last_name=ln, business_name=bn,
                    email=email, phone=phone, country=country, date_of_birth=dob or None, is_pep=pep, sanctions_status=sanc,
                    address='Synthetic address for demo', national_id_masked='XXX-XX-1234', occupation='Synthetic', source_of_funds='Synthetic demo')
                KYCRecord.objects.create(customer=c, status=kyc_status, verification_level='STANDARD', expires_at=date.today()+timedelta(days=365))
                RiskProfile.objects.create(customer=c)
                BankAccount.objects.create(account_number=f"ACCT-{cid[-4:]}-01", customer=c, account_type='CHECKING', currency='USD', country=country, status='ACTIVE')
                if ctype == 'BUSINESS':
                    BeneficialOwner.objects.create(customer=c, full_name='Synthetic Owner A', ownership_percentage=Decimal('60.00'), country=country, is_pep=False, national_id_masked='XXX-11-1111')
            c2 = Customer.objects.get(customer_id='CUST-1002')
            BankAccount.objects.create(account_number='ACCT-1002-DORM', customer=c2, account_type='SAVINGS', currency='USD', country='IN', status='ACTIVE', is_dormant=True)

        if WatchlistEntry.objects.count() == 0:
            watch = [
                ('NAME', 'Nimbus Trading LLC', 'Sanctions screening demo match', 'HIGH'),
                ('NAME', 'Lina Haddad', 'PEP/adverse media review demo match', 'HIGH'),
                ('CUSTOMER_ID', 'CUST-1004', 'Customer under enhanced due diligence (demo)', 'CRITICAL'),
                ('ACCOUNT', 'ACCT-1006-01', 'Account linked to high-risk jurisdiction (demo)', 'HIGH'),
                ('COUNTRY', 'AE', 'High-risk jurisdiction demo entry', 'MEDIUM'),
                ('KEYWORD', 'XYZ Holdings', 'Adverse media keyword demo entry', 'MEDIUM'),
            ]
            for entry_type, value, reason, risk_level in watch:
                WatchlistEntry.objects.create(
                    entry_type=entry_type, value=value, reason=reason,
                    risk_level=risk_level, source='INTERNAL_DEMO',
                )

        if Transaction.objects.count() < 30:
            customers = list(Customer.objects.all())
            accounts = list(BankAccount.objects.filter(is_dormant=False))
            acct_by_c = {a.customer_id: a for a in accounts}
            now = timezone.now()
            def mk(i, sender, receiver, amount, ttype='TRANSFER', channel='ONLINE', origin='US', dest='US', hours_ago=1, src=None, dst=None):
                return Transaction(transaction_id=f"TXN-DEMO-{i:04d}", sender=sender, receiver=receiver,
                    source_account=src or acct_by_c.get(sender.id), destination_account=dst or acct_by_c.get(receiver.id),
                    amount=Decimal(str(amount)), currency='USD', timestamp=now - timedelta(hours=hours_ago),
                    transaction_type=ttype, channel=channel, status='COMPLETED', description='Synthetic demo transaction',
                    reference=f"REF{i:04d}", country_origin=origin, country_destination=dest, is_monitored=False)
            txns = []
            a,b,c,d,e,f = customers
            txns += [mk(1,a,b,250), mk(2,b,a,120, hours_ago=5), mk(3,e,f,900, hours_ago=10), mk(4,f,e,450, hours_ago=12)]
            txns += [mk(5,a,c,15000, hours_ago=3)]
            for i in range(6,12):
                txns += [mk(i,c,a,900, hours_ago=2)]
            for i in range(12,16):
                txns += [mk(i,b,e,3200, hours_ago=20, channel='BRANCH')]
            txns += [mk(16,a,d,7000, ttype='INTERNATIONAL', channel='WIRE', origin='US', dest='AE', hours_ago=8)]
            txns += [mk(17,d,a,2200, hours_ago=30, origin='GB', dest='US'), mk(18,a,d,2100, hours_ago=6, origin='US', dest='GB')]
            dorm = BankAccount.objects.filter(is_dormant=True).first()
            txns += [mk(19,b,b,5000, hours_ago=4, src=dorm, dst=acct_by_c.get(b.id))]
            for i in range(20,31):
                s,r = random.sample(customers,2)
                txns += [mk(i,s,r,random.randint(50,1200), hours_ago=24+i)]
            for t in txns:
                if not Transaction.objects.filter(transaction_id=t.transaction_id).exists():
                    t.save()

        try:
            train_model('ISOLATION_FOREST')
        except Exception as e:
            self.stdout.write(self.style.WARNING(f'Model training skipped: {e}'))

        for txn in Transaction.objects.all().order_by('timestamp'):
            feat = compute_features(txn)
            evaluate_transaction_rules(txn, feat)
            try:
                score_transaction(txn, feat)
            except Exception:
                pass
            txn.is_monitored = True
            txn.save(update_fields=['is_monitored'])
        for cust in Customer.objects.all():
            try:
                update_customer_risk_profile(cust)
            except Exception:
                pass

        if Notification.objects.count() == 0:
            Notification.objects.create(
                title='Welcome to FinSight AI',
                message='Synthetic demo data has been seeded. Review the dashboard, alerts, and watchlist to explore the platform.',
                severity='INFO', link='/',
            )
            recent_alert = AMLAlert.objects.filter(severity__in=['HIGH','CRITICAL']).order_by('-created_at').first()
            if recent_alert:
                Notification.objects.create(
                    title=f'{recent_alert.severity} AML Alert: {recent_alert.alert_id}',
                    message=recent_alert.description[:300],
                    severity='CRITICAL' if recent_alert.severity == 'CRITICAL' else 'WARNING',
                    link='/monitoring',
                    metadata={'alert_id': recent_alert.alert_id},
                )

        self.stdout.write(self.style.SUCCESS('Synthetic demo data seeded. Users: admin/compliance/investigator/analyst/kyc/auditor password Password123!'))
