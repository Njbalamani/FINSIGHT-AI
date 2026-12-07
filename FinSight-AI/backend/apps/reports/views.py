import csv, io
from datetime import datetime
from django.http import HttpResponse
from django.utils import timezone
from django.db.models import Count, Sum, Q
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from apps.core.permissions import role_permission
from .models import ComplianceReport
from .serializers import ComplianceReportSerializer
from apps.monitoring.models import AMLAlert
from apps.customers.models import Customer, KYCRecord, RiskProfile
from apps.transactions.models import Transaction
from apps.cases.models import InvestigationCase

class ComplianceReportViewSet(viewsets.ModelViewSet):
    queryset = ComplianceReport.objects.select_related('generated_by').all().order_by('-created_at')
    serializer_class = ComplianceReportSerializer
    permission_classes = [IsAuthenticated, role_permission('SUPER_ADMIN','COMPLIANCE_OFFICER','AUDITOR','RISK_ANALYST')]

    def perform_create(self, serializer):
        serializer.save(generated_by=self.request.user)

    @action(detail=False, methods=['post'])
    def generate(self, request):
        report_type = request.data.get('report_type')
        fmt = (request.data.get('format') or 'PDF').upper()
        if report_type not in dict(ComplianceReport.REPORT_TYPES):
            return Response({'detail':'Invalid report_type'}, status=400)
        if fmt not in ['PDF','CSV']:
            return Response({'detail':'format must be PDF or CSV'}, status=400)
        data, summary, title = _build_report(report_type)
        report = ComplianceReport.objects.create(
            report_type=report_type,
            title=title,
            generated_by=request.user,
            parameters=request.data.get('parameters',{}),
            summary=summary,
            file_format=fmt,
        )
        if fmt == 'CSV':
            content = _to_csv(data)
            filename = f"report_{report.id}.csv"
            report.file.save(filename, io.BytesIO(content.encode('utf-8')))
        else:
            content = _to_pdf(title, summary, data)
            filename = f"report_{report.id}.pdf"
            report.file.save(filename, io.BytesIO(content))
        report.save()
        return Response(ComplianceReportSerializer(report).data, status=201)

    @action(detail=True, methods=['get'])
    def download(self, request, pk=None):
        report = self.get_object()
        if not report.file:
            return Response({'detail':'No file'}, status=404)
        resp = HttpResponse(report.file.open('rb').read(), content_type='application/pdf' if report.file_format=='PDF' else 'text/csv')
        resp['Content-Disposition'] = f'attachment; filename="{report.file.name.split("/")[-1]}"'
        return resp


def _build_report(report_type):
    now = timezone.now()
    if report_type == 'AML_ALERTS':
        qs = AMLAlert.objects.select_related('customer','transaction','rule').order_by('-created_at')[:500]
        data = [{'alert_id':a.alert_id,'severity':a.severity,'status':a.status,'source':a.source,'customer':getattr(a.customer,'customer_id',''),'transaction':getattr(a.transaction,'transaction_id',''),'rule':getattr(a.rule,'name','ML/Other'),'risk_score':a.risk_score,'created_at':a.created_at.isoformat()} for a in qs]
        summary = {'total': AMLAlert.objects.count(), 'open': AMLAlert.objects.exclude(status__in=['CLOSED','FALSE_POSITIVE']).count(), 'critical': AMLAlert.objects.filter(severity='CRITICAL').count(), 'generated_at': now.isoformat(), 'label':'Internal investigation output - not an official regulatory filing'}
        return data, summary, 'AML Alert Report'
    if report_type == 'CUSTOMER_RISK':
        qs = RiskProfile.objects.select_related('customer').order_by('-risk_score')[:500]
        data = [{'customer_id':p.customer.customer_id,'name':p.customer.display_name,'risk_level':p.risk_level,'risk_score':p.risk_score,'reasons':'; '.join(p.reason_summary or []),'last_assessed_at':p.last_assessed_at.isoformat() if p.last_assessed_at else ''} for p in qs]
        summary = {'total_customers': Customer.objects.count(), 'high_or_critical': RiskProfile.objects.filter(risk_level__in=['HIGH','CRITICAL']).count(), 'generated_at': now.isoformat(), 'label':'Internal investigation output - not an official regulatory filing'}
        return data, summary, 'Customer Risk Report'
    if report_type == 'TRANSACTION_MONITORING':
        qs = Transaction.objects.select_related('sender','receiver').order_by('-timestamp')[:500]
        data = [{'transaction_id':t.transaction_id,'timestamp':t.timestamp.isoformat(),'amount':str(t.amount),'currency':t.currency,'type':t.transaction_type,'channel':t.channel,'sender':getattr(t.sender,'customer_id',''),'receiver':getattr(t.receiver,'customer_id',''),'suspicious':t.is_suspicious,'monitored':t.is_monitored} for t in qs]
        agg = Transaction.objects.aggregate(total=Count('id'), suspicious=Count('id', filter=Q(is_suspicious=True)), volume=Sum('amount'))
        from django.db.models import Q
        summary = {'total_transactions': agg['total'], 'suspicious_transactions': Transaction.objects.filter(is_suspicious=True).count(), 'total_volume': str(Transaction.objects.aggregate(s=Sum('amount'))['s'] or 0), 'generated_at': now.isoformat(), 'label':'Internal investigation output - not an official regulatory filing'}
        return data, summary, 'Transaction Monitoring Report'
    if report_type == 'INVESTIGATION_SUMMARY':
        qs = InvestigationCase.objects.select_related('customer','assigned_to').order_by('-created_at')[:500]
        data = [{'case_id':c.case_id,'title':c.title,'status':c.status,'priority':c.priority,'customer':getattr(c.customer,'customer_id',''),'assigned_to':getattr(c.assigned_to,'username',''),'created_at':c.created_at.isoformat()} for c in qs]
        summary = {'total_cases': InvestigationCase.objects.count(), 'open_cases': InvestigationCase.objects.exclude(status__in=['CLOSED','FALSE_POSITIVE']).count(), 'generated_at': now.isoformat(), 'label':'Internal investigation output - not an official regulatory filing'}
        return data, summary, 'Investigation Summary Report'
    if report_type == 'KYC_COMPLIANCE':
        qs = KYCRecord.objects.select_related('customer','verified_by').order_by('-updated_at')[:500]
        data = [{'customer_id':k.customer.customer_id,'customer':k.customer.display_name,'status':k.status,'verification_level':k.verification_level,'verified_by':getattr(k.verified_by,'username',''),'expires_at':str(k.expires_at or '')} for k in qs]
        summary = {'total': KYCRecord.objects.count(), 'verified': KYCRecord.objects.filter(status='VERIFIED').count(), 'pending': KYCRecord.objects.filter(status='PENDING').count(), 'expired': KYCRecord.objects.filter(status='EXPIRED').count(), 'generated_at': now.isoformat(), 'label':'Internal investigation output - not an official regulatory filing'}
        return data, summary, 'KYC Compliance Report'
    if report_type == 'SAR_REVIEW':
        qs = AMLAlert.objects.filter(severity__in=['HIGH','CRITICAL']).select_related('customer','transaction').order_by('-created_at')[:500]
        data = [{'alert_id':a.alert_id,'customer':getattr(a.customer,'customer_id',''),'transaction':getattr(a.transaction,'transaction_id',''),'severity':a.severity,'status':a.status,'risk_score':a.risk_score,'description':a.description[:200]} for a in qs]
        summary = {'total_high_critical': AMLAlert.objects.filter(severity__in=['HIGH','CRITICAL']).count(), 'open_high_critical': AMLAlert.objects.filter(severity__in=['HIGH','CRITICAL']).exclude(status__in=['CLOSED','FALSE_POSITIVE']).count(), 'generated_at': now.isoformat(), 'label':'Internal investigation output - not an official regulatory filing. Not a regulatory SAR submission.'}
        return data, summary, 'Suspicious Activity Review Report (Internal)'
    return [], {}, 'Report'


def _to_csv(rows):
    if not rows:
        return 'no_data\n'
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    for r in rows:
        writer.writerow(r)
    return buf.getvalue()


def _to_pdf(title, summary, rows):
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    width, height = A4
    y = height - 40
    c.setFont('Helvetica-Bold', 14)
    c.drawString(40, y, f"FinSight AI - {title}")
    y -= 18
    c.setFont('Helvetica', 9)
    c.drawString(40, y, 'INTERNAL INVESTIGATION OUTPUT - NOT AN OFFICIAL REGULATORY FILING')
    y -= 18
    for k, v in summary.items():
        c.drawString(40, y, f"{k}: {v}")
        y -= 12
        if y < 60:
            c.showPage(); y = height - 40; c.setFont('Helvetica', 9)
    y -= 8
    c.setFont('Helvetica-Bold', 9)
    c.drawString(40, y, f"Rows: {len(rows)} (showing up to 40 in PDF)")
    y -= 14
    c.setFont('Helvetica', 7)
    for row in rows[:40]:
        line = ' | '.join([f"{k}={v}" for k,v in list(row.items())[:6]])
        c.drawString(40, y, line[:140])
        y -= 10
        if y < 50:
            c.showPage(); y = height - 40; c.setFont('Helvetica', 7)
    c.save()
    return buf.getvalue()


