from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, FileResponse
from django.contrib import messages
from .models import Certificate
from .utils import generate_pdf
import json

def index(request):
    """Home page with search form"""
    if request.method == 'POST':
        participant_number = request.POST.get('participant_number', '').strip()
        birth_date = request.POST.get('birth_date', '').strip()
        issue_date = request.POST.get('issue_date', '').strip()
        
        if not all([participant_number, birth_date, issue_date]):
            messages.error(request, 'Bitte füllen Sie alle Felder aus.')
            return render(request, 'index.html')
        
        try:
            cert = Certificate.objects.get(
                participant_number=participant_number,
                birth_date=birth_date,
                issue_date=issue_date
            )
            return redirect('verify', token=cert.token)
        except Certificate.DoesNotExist:
            messages.error(request, 'Zertifikat nicht gefunden. Bitte überprüfen Sie Ihre Angaben.')
    
    return render(request, 'index.html')

def verify(request, token):
    """Display certificate details"""
    cert = get_object_or_404(Certificate, token=token)
    
    context = {
        'cert': cert,
    }
    return render(request, 'verify.html', context)

def download_pdf(request, token):
    """Download certificate as PDF"""
    cert = get_object_or_404(Certificate, token=token)
    
    pdf_buffer = generate_pdf(cert, request)
    
    response = HttpResponse(pdf_buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Zertifikat_{cert.participant_number}.pdf"'
    
    return response
