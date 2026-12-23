import smtplib

from django.conf import settings
from django.contrib.auth import authenticate, login
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import Group, User
from django.core.files.storage import FileSystemStorage
from django.http import JsonResponse
from django.shortcuts import render, redirect

from myapp.models import *
from datetime import datetime, date


def Main_home(request):
    return render(request,'index.html')
def home(request):
    return render(request, 'admin_module/admin_index.html')


def index(request):
    return render(request, 'index.html')

def add_extracharges_get(request):
    resident = Residents.objects.all()
    return render(request, 'admin_module/add_extracharges.html', {'Residents':resident })


def add_ExtraCharges_post(request):
    resident = request.POST['resident']
    description = request.POST['description']
    amount = request.POST['amount']
    date = request.POST['date']
    file = request.FILES['file']
    s=Residents.objects.get(id=resident)

    e = ExtraCharges()
    e.RESIDENT_id = s.id
    e.description = description
    e.amount = amount
    e.date = date

    fs = FileSystemStorage()
    date = datetime.now().strftime("%Y%m%d-%H%M%S") + ".pdf"
    fs.save(date, file)
    path = fs.url(date)


    e.file = path
    e.save()
    return redirect('/myapp/view_extracharges/')


def view_extracharges_get(request):
    i = ExtraCharges.objects.all()
    return render(request, 'admin_module/view_extracharges.html', {'data': i})

def admin_manage_report(request):
    from decimal import Decimal

    residents = Residents.objects.all().count()
    complaints = Complaints.objects.all().count()
    expenses = Expenses.objects.all()
    extracharges = ExtraCharges.objects.all()

    # Decimal total
    total_expense = sum(e.amount for e in expenses)

    # Convert char amount → Decimal
    total_extra = sum(Decimal(x.amount) for x in extracharges)

    grand_total = total_expense + total_extra

    context = {
        'resident_count': residents,
        'complaint_count': complaints,
        'expense_count': expenses.count(),
        'extra_count': extracharges.count(),
        'total_expense': total_expense,
        'total_extra': total_extra,
        'grand_total': grand_total,
        'expenses': expenses,
        'extracharges': extracharges
    }

    return render(request, 'admin_module/manage_report.html', context)
def edit_extracharges_get(request, id):
    e = ExtraCharges.objects.get(id=id)
    return render(request, 'admin_module/edit_extracharges.html', {'data': e})


def edit_extracharges_post(request):
    e = ExtraCharges.objects.get(id=request.POST['id'])
    e.description = request.POST['description']
    e.amount = request.POST['amount']
    e.date = request.POST['date']
    e.file = request.POST['file']
    e.save()
    return redirect('/myapp/view_extracharges/')


def delete_extracharges_get(request, id):
    e = ExtraCharges.objects.get(id=id).delete()
    return redirect('/myapp/view_extracharges/')


def add_flats_get(request):

    return render(request, 'admin_module/add_flats.html')


def add_flats_post(request):
    block = request.POST['block']
    flatno = request.POST['flatno']


    f = Flats()

    f.block = block
    f.flat_number = flatno

    f.save()

    return redirect('/myapp/view_flats_get/')


def add_payments_get(request):
    return render(request, 'admin_module/add_payments.html')


def add_residents_get(request):
    flats=Flats.objects.all()
    return render(request, 'admin_module/add_residents.html',{'data':flats})


def add_residents_post(request):
    name = request.POST['name']
    flats = request.POST['flats']
    email = request.POST['email']
    phoneno = request.POST['phoneno']
    pincode = request.POST['pincode']
    state = request.POST['state']
    district = request.POST['district']
    img = request.FILES['img']

    import random
    password = random.randint(0000, 9999)
    print(password, "password")
    server = smtplib.SMTP(settings.EMAIL_HOST, settings.EMAIL_PORT)
    server.starttls()
    server.login(settings.EMAIL_HOST_USER, settings.EMAIL_HOST_PASSWORD)
    to = email
    subject = "Test Email"
    body = f"Your new password is " + str(password)
    msg = f"Subject: {subject}\n\n{body}"
    server.sendmail(settings.EMAIL_HOST_USER, to, msg)  # Disconnect from the server
    server.quit()

    fs = FileSystemStorage()
    date = datetime.now().strftime("%Y%m%d-%H%M%S") + ".jpg"
    fs.save(date, img)
    path = fs.url(date)

    u = User.objects.create_user(username=email, password=password)
    u.groups.add(Group.objects.get(name='resident'))
    u.save()

    i = Residents()
    i.FLAT = Flats.objects.get(id=flats)
    i.name = name
    i.email = email
    i.phoneno = phoneno
    i.pincode = pincode
    i.state = state
    i.district = district
    i.img = path
    i.join_date = datetime.today()
    i.status = 'pending'
    i.AUTH_USER_id = u.id
    i.save()
    return redirect('/myapp/view_residents/')

def edit_residents_get(request, id):
    f = Residents.objects.get(id=id)
    s=Flats.objects.all()
    return render(request, 'admin_module/edit_residents.html', {'data': f,'datas':s})


def edit_residents_post(request, id):
    i = Residents.objects.get(id=id)
    name = request.POST['name']
    email = request.POST['email']
    phoneno = request.POST['phoneno']
    pincode = request.POST['pincode']
    state = request.POST['state']
    district = request.POST['district']
    flats = request.POST['flats']


    if 'img' in request.FILES:
        img = request.FILES['img']
        fs = FileSystemStorage()
        date = datetime.now().strftime("%Y%m%d-%H%M%S") + ".jpg"
        fs.save(date, img)
        path = fs.url(date)
        i.img = path

    i.name = name
    i.email = email
    i.phoneno = phoneno
    i.pincode = pincode
    i.state = state
    i.district = district
    i.FLAT = Flats.objects.get(id=flats)

    i.save()
    return redirect('/myapp/view_residents/')


def edit_flats_get(request, id):
    f = Flats.objects.get(id=id)
    return render(request, 'admin_module/edit_flats.html', {'data': f})


def edit_flats_post(request):
    fid = request.POST['fid']

    block = request.POST['block']
    flatno = request.POST['flatno']

    f = Flats.objects.get(id=fid)

    f.block = block
    f.flat_number = flatno

    f.save()
    return redirect('/myapp/view_flats_get/')


def edit_residents(request, id):
    a = Residents.objects.get(id=id)
    return render(request, 'admin_module/edit_residents.html', {'data': a})


def generate_monthlyinvoices_get(request):
    return render(request, 'admin_module/generate_monthlyinvoices.html')


def login_get(request):
    return render(request, 'login.html')


def login_post(request):
    name = request.POST['username']
    password = request.POST['password']
    user = authenticate(request, username=name, password=password)
    if user is not None:
        login(request, user)
        if user.groups.filter(name="admin").exists():
            return redirect('/myapp/admin_index/')
        else:
            return render(request, 'login.html')


def admin_index(request):
    return render(request, 'admin_module/admin_index.html')


def notification_get(request):
    o = Residents.objects.all()
    return render(request, 'admin_module/notification.html',{'data':o})



def notification_post(request):

    resident_id = request.POST['resident_id']
    message = request.POST['message']

    resi=Residents.objects.get(id=resident_id)
    server = smtplib.SMTP(settings.EMAIL_HOST, settings.EMAIL_PORT)
    server.starttls()
    server.login(settings.EMAIL_HOST_USER, settings.EMAIL_HOST_PASSWORD)
    to=resi.email
    subject = "You have notification from Admin"
    body = f"Hello! you have notification " + str(message)
    msg = f"Subject: {subject}\n\n{body}"
    server.sendmail(settings.EMAIL_HOST_USER, to, msg)  # Disconnect from the server
    server.quit()

    Notifications.objects.create(
            RESIDENTS_id=resident_id,
            message=message,
            created_at=datetime.now()
        )
    return redirect('/myapp/view_notifications_get/')



def edit_notification_get(request, nid):
    data = Notifications.objects.get(id=nid)
    residents = Residents.objects.all()
    return render(request, 'admin_module/edit_notification.html', {
        'data': data,
        'residents': residents
    })



def edit_notification_post(request):
    nid = request.POST['nid']
    noti = Notifications.objects.get(id=nid)
    resident_id = request.POST['resident_id']
    message = request.POST['message']


    noti.RESIDENTS_id = resident_id
    noti.message = message
    noti.created_at = datetime.now()

    noti.save()
    return redirect('/myapp/view_notifications_get/')



def delete_notification(request,id):
    noti = Notifications.objects.get(id=id)
    noti.delete()
    return redirect('/myapp/view_notifications_get/')


def reply_complaints_get(request,id):
    com = Complaints.objects.get(id=id)
    return render(request, 'admin_module/reply_complaints.html', {'data': com})

def reply_complaints_post(request):
    cid = request.POST['id']
    com = Complaints.objects.get(id=cid)
    reply = request.POST['reply']
    com.reply = reply
    com.status = 'replied'
    com.updated_at = datetime.now()
    com.save()
    return redirect('/myapp/view_complaints_get/')



def view_get(request):
    return render(request, 'admin_module/view.html')


def view_complaints_get(request):
    com = Complaints.objects.all()
    return render(request, 'admin_module/view_complaints.html', {'data': com})

def send_reply_get(request,id):
    i=Complaints.objects.get(id=id)
    return render(request,'admin_module/reply_complaints.html',{'data':i})

def view_flats_get(request):
    f = Flats.objects.all()
    return render(request, 'admin_module/view_flats.html', {'data': f})


def delete_flats_get(request, id):
    b = Flats.objects.get(id=id).delete()
    return redirect('/myapp/view_flats_get')


def view_monthlyinvoices_get(request):
    return render(request, 'admin_module/view_monthlyinvoices.html')


def view_notification_get(request):
    a=Notifications.objects.all()
    return render(request, 'admin_module/view_notification.html',{'data':a})


# def view_payments_get(request):
#     a = ExtraCharges.objects.all()
#     return render(request, 'admin_module/view_payments.html',{'data':a})

def view_payments_get(request):
    data = Payments.objects.select_related('RESIDENTS', 'ExtraCharges')
    return render(request, 'admin_module/view_payments.html', {'data': data})


def view_residents_get(request):
    o = Residents.objects.all()
    return render(request, 'admin_module/view_residents.html', {'data': o})


def delete_residents_get(request, id):
    a = Residents.objects.get(id=id).delete()
    return redirect('/myapp/view_residents')





###################################

def flutter_login_post(request):
    name = request.POST['Username']
    password = request.POST['Password']
    user = authenticate(request,username=name,password=password)
    if user is not None:
        if user.groups.filter(name="resident").exists():
            a=Residents.objects.get(AUTH_USER=user.id)

            return JsonResponse({"status":"ok","lid":str(user.id),'image':a.img})
        else:
            return JsonResponse({"status": "no"})






def view_profile_get(request):
    lid = request.POST['lid']

    o = Residents.objects.get(AUTH_USER_id=lid)
    data={'name':o.name,'email':o.email,'phone':o.phoneno,'pin':o.pincode,'state':o.state,'district':o.district,'img':o.img,'join_date':o.join_date}
    return JsonResponse({'status':'ok','data':data})





# def add_complaints_post(request):
#     resident = Residents.objects.get(AUTH_USER_id=request.user)
#     category = request.POST['category']
#     priority = request.POST['priority']
#     subject = request.POST['subject']
#     description = request.POST['description']
#     reply = request.POST['reply']
#     status = request.POST['status']
#     updated_at = request.POST['updated_at']
#
#     c = Complaints()
#     c.RESIDENTS = resident
#     c.category = category
#     c.priority = priority
#     c.subject = subject
#     c.description = description
#     c.reply = reply
#     c.status = status
#     c.created_at = datetime.now()
#     c.updated_at = updated_at
#     c.save()
#     return JsonResponse({'status':'ok'})
#
#
# from datetime import datetime
# from django.http import JsonResponse
# from .models import Complaints, Residents
# import google.generativeai as genai
#
# # 🔑 HARDCODED GEMINI API KEY
# genai.configure(api_key=settings.GEMINI_API_KEY)
#
# # Load Gemini 2.5 Flash model
# model = genai.GenerativeModel("gemini-2.5-flash")
#
#
# def add_complaints_post(request):
#     try:
#         lid = request.POST.get('lid')
#         resident = Residents.objects.get(AUTH_USER=lid)
#
#         category = request.POST.get('category')
#         complaint_text = request.POST.get('complaint')
#
#         # Strong prompt for accurate classification
#         prompt = f"""
#         You are an intelligent apartment maintenance complaint classifier.
#
#         Classify this complaint strictly into ONE of:
#         High – urgent, dangerous, safety issue
#         Medium – affects daily living but not dangerous
#         Low – minor or cosmetic issue
#
#         Complaint: {complaint_text}
#
#         Respond with ONLY one word: High or Medium or Low.
#         """
#
#         response = model.generate_content(
#             prompt,
#             generation_config={
#                 "temperature": 0
#             }
#         )
#
#         predicted_priority = response.text.strip()
#
#         # Safety cleanup (if Gemini adds extra words)
#         if "High" in predicted_priority:
#             predicted_priority = "High"
#         elif "Medium" in predicted_priority:
#             predicted_priority = "Medium"
#         elif "Low" in predicted_priority:
#             predicted_priority = "Low"
#         else:
#             predicted_priority = "Medium"  # fallback
#
#         # Save complaint
#         c = Complaints()
#         c.RESIDENTS = resident
#         c.category = category
#         c.priority = predicted_priority
#         c.complaint = complaint_text
#         c.reply = ""
#         c.status = "Pending"
#         c.date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
#         c.save()
#
#         return JsonResponse({
#             'status': 'ok',
#             'predicted_priority': predicted_priority
#         })
#
#     except Exception as e:
#         return JsonResponse({
#             'status': 'error',
#             'message': str(e)
#         })
from datetime import datetime
from django.http import JsonResponse
from .models import Complaints, Residents
import google.generativeai as genai

# Configure Gemini API key from environment / .env
if settings.GEMINI_API_KEY:
    genai.configure(api_key=settings.GEMINI_API_KEY)

# Load Gemini 2.5 Flash model
model = genai.GenerativeModel("gemini-2.5-flash")


def add_complaints_post(request):
    try:
        lid = request.POST.get('lid')

        # ⚠️ Make sure this matches your Residents model field
        resident = Residents.objects.get(AUTH_USER=lid)

        category = request.POST.get('category')
        complaint_text = request.POST.get('complaint')

        # 🔥 STRICT PRIORITY CLASSIFICATION PROMPT
        prompt = f"""
You are an apartment complaint priority classifier.

STRICT RULES:

HIGH:
Only if there is immediate danger to life.
Examples:
- Fire
- Gas leak
- Electric shock
- Exploding wires
- Severe flooding inside house
- Building collapse risk

If there is NO immediate life danger, DO NOT classify as High.

MEDIUM:
Problems affecting daily living but NOT dangerous.
Examples:
- Lift not working
- Water leakage
- Power outage
- Plumbing issues
- Corridor light not working

LOW:
Minor or cosmetic issues.
Examples:
- Painting
- Cleaning
- Small cracks
- Minor bulb replacement

Complaint:
{complaint_text}

If unsure, choose Medium.

Respond with ONLY ONE WORD:
High
Medium
Low
"""

        response = model.generate_content(
            prompt,
            generation_config={
                "temperature": 0
            }
        )

        predicted_priority = response.text.strip().capitalize()

        # 🔒 Strict validation
        if predicted_priority not in ["High", "Medium", "Low"]:
            predicted_priority = "Medium"

        # 🔥 Extra safety override (guaranteed High cases)
        danger_keywords = [
            "gas leak",
            "fire",
            "electric shock",
            "short circuit",
            "explosion",
            "sparks",
            "smoke",
            "collapse"
        ]

        if any(word in complaint_text.lower() for word in danger_keywords):
            predicted_priority = "High"

        # Save complaint
        c = Complaints()
        c.RESIDENTS = resident
        c.category = category
        c.priority = predicted_priority
        c.complaint = complaint_text
        c.reply = ""
        c.status = "Pending"
        c.date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        c.save()

        return JsonResponse({
            'status': 'ok',
            'predicted_priority': predicted_priority
        })

    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        })
def add_expenses_post(request):
    lid = request.POST['lid']
    resident = Residents.objects.get(AUTH_USER_id=lid)

    e = Expenses()
    e.RESIDENTS = resident
    e.category = request.POST['category']
    e.description = request.POST['description']
    e.amount = request.POST['amount']
    e.expense_date = datetime.now().date()
    e.paid_by = request.POST['paid_by']
    e.save()

    return JsonResponse({'status': 'ok'})



def edit_expenses_post(request):
    lid = request.POST['lid']
    e = Expenses.objects.get(id=lid)
    resident_id = request.POST['resident_id']
    category = request.POST['category']
    description = request.POST['description']
    amount = request.POST['amount']
    expense_date = request.POST['expense_date']
    paid_by = request.POST['paid_by']


    e.RESIDENTS_id = resident_id
    e.category = category
    e.description = description
    e.amount = amount
    e.expense_date = expense_date
    e.paid_by = paid_by
    e.save()
    return JsonResponse({'status':'ok'})


def delete_expenses_post(request, id):
    e = Expenses.objects.filter(id=id).delete()
    return JsonResponse({"status":"ok"})


def view_extracharge(request):
    lid = request.POST['lid']

    r = ExtraCharges.objects.filter(RESIDENT__AUTH_USER_id=lid)
    data = []

    for i in r:
        data.append({
            'id': i.id,
            'resident': i.RESIDENT.name,
            'description': i.description,
            'amount': i.amount,
            'date': i.date,
            'file': str(i.file)
        })

    return JsonResponse({'status': 'ok', 'data': data})


from django.http import JsonResponse

def view_expenses(request):
    lid = request.POST['lid']
    g = Expenses.objects.filter(RESIDENTS__AUTH_USER_id=lid)

    data = []
    for i in g:
        data.append({
            'id': i.id,
            'resident': i.RESIDENTS.name,
            'category': i.category,
            'description': i.description,
            'amount': str(i.amount),
            'expense_date': i.expense_date.strftime('%Y-%m-%d'),
            'paid_by': i.paid_by
        })

    print(data)
    return JsonResponse({'status': 'ok', 'data': data})





def resident_change_password(request):
    try:
        lid = request.POST['lid']
        currentpassword = request.POST['currentpassword']
        newpassword = request.POST['newpassword']
        confirmpassword = request.POST['confirmpassword']

        if newpassword != confirmpassword:
            return JsonResponse({'status': 'error', 'message': 'Password mismatch'})

        user = User.objects.get(id=lid)

        if not user.check_password(currentpassword):
            return JsonResponse({'status': 'error', 'message': 'Current password incorrect'})

        user.set_password(confirmpassword)
        user.save()

        return JsonResponse({'status': 'ok'})

    except User.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'User not found'})

    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})

# def add_complaint_post(request):
#     lid = request.POST['lid']
#     category = request.POST['category']
#     priority = request.POST['priority']
#     complaint_text = request.POST['complaint']
#
#     resident = Residents.objects.get(AUTH_USER_id=lid)
#
#     c = Complaints()
#     c.RESIDENTS = resident
#     c.category = category
#     c.priority = priority
#     c.complaint = complaint_text
#     c.reply = "Pending"
#     c.status = "Pending"
#     c.date = datetime.now().strftime("%Y-%m-%d")
#     c.save()
#
#     return JsonResponse({'status': 'ok'})

def view_reply(request):
    lid = request.POST['lid']
    g = Complaints.objects.filter(RESIDENTS__AUTH_USER_id=lid)

    data = []
    for i in g:
        data.append({
            'id': i.id,
            'resident': i.RESIDENTS.name,
            'category': i.category,
            'priority':i.priority,
            'description': i.description,
            'complaint': i.complaint,
            'reply': i.reply,
            'status': i.status,
            'date':i.date
        })

    print(data)
    return JsonResponse({'status': 'ok', 'data': data})



def flutter_total_due(request):
    lid = request.POST.get('lid')
    resident = Residents.objects.get(AUTH_USER_id=lid)

    paid_ids = Payments.objects.filter(
        RESIDENTS=resident,
        status='paid'
    ).values_list('ExtraCharges_id', flat=True)

    unpaid = ExtraCharges.objects.filter(
        RESIDENT=resident
    ).exclude(id__in=paid_ids)

    from decimal import Decimal
    total_due = sum(Decimal(x.amount) for x in unpaid)

    next_due = unpaid.order_by('date').first().date if unpaid.exists() else None

    return JsonResponse({
        'status': 'ok',
        'total_due': str(total_due),
        'next_due': next_due
    })


def flutter_view_complaints(request):
    lid = request.POST.get('lid')

    data = Complaints.objects.filter(
        RESIDENTS__AUTH_USER_id=lid
    )

    complaint_list = []
    for i in data:
        complaint_list.append({
            'category': i.category,
            'priority': i.priority,
            'complaint': i.complaint,
            'reply': i.reply,
            'status': i.status,
            'date': i.date,
        })

    return JsonResponse({
        'status': 'ok',
        'data': complaint_list
    })

# def user_makepayment(request):
#     """Handle payment for a request"""
#     try:
#         RESIDENTS_id = request.POST['request_id']
#         r = Expenses.objects.get(id=RESIDENTS_id)
#         r.status = 'paid'
#         r.save()
#
#         p = Payments()
#         p.status = 'paid'
#         p.REQUEST_id = RESIDENTS_id
#         p.date = date.today()
#         p.save()
#
#         return JsonResponse({'status': 'ok'})
#     except Exception as e:
#         return JsonResponse({'status': 'error', 'message': str(e)})


def user_makepayment(request):
    try:
        expense_id = request.POST.get('request_id')
        print(expense_id)


        expense = ExtraCharges.objects.get(id=expense_id)


        # Update expense status
        expense.status = 'paid'
        expense.save()

        # Create payment record
        Payments.objects.create(
            ExtraCharges=expense,
            RESIDENTS=expense.RESIDENT,
            amount=expense.amount,
            payment_date=str(date.today()),
            status='paid'
        )

        return JsonResponse({'status': 'ok'})

    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})


def flutter_view_payment_history(request):
    lid = request.POST.get('lid')

    payments = Payments.objects.filter(
        RESIDENTS__AUTH_USER_id=lid
    ).order_by('-payment_date')

    data = []
    for p in payments:
        data.append({
            'id': p.id,
            'description': p.ExtraCharges.description,
            'amount': str(p.amount),
            'payment_date': p.payment_date,
            'status': p.status
        })

    return JsonResponse({'status': 'ok', 'data': data})



# from django.http import HttpResponse
# from docx import Document
# from docx.shared import Inches
# from datetime import datetime
# import uuid
#
# from .models import Residents, Expenses, ExtraCharges
#
#
# def generate_invoice_doc(request,id):
#     user = id
#     resident = Residents.objects.get(id=user)
#
#     expenses = Expenses.objects.filter(RESIDENTS=resident)
#     extra_charges = ExtraCharges.objects.filter(RESIDENT=resident)
#
#     expense_total = sum(e.amount for e in expenses)
#     extra_total = sum(float(x.amount) for x in extra_charges)
#     grand_total = expense_total + extra_total
#
#     invoice_number = "INV-" + str(uuid.uuid4())[:8].upper()
#
#     document = Document()
#
#     # Title
#     document.add_heading('Apartment Maintenance Invoice', level=1)
#
#     document.add_paragraph(f"Invoice Number: {invoice_number}")
#     document.add_paragraph(f"Date: {datetime.now().strftime('%d-%m-%Y')}")
#
#     document.add_paragraph("\nResident Details")
#     document.add_paragraph(f"Name: {resident.name}")
#     document.add_paragraph(f"Flat: {resident.FLAT.flat_number} (Block {resident.FLAT.block})")
#     document.add_paragraph(f"Phone: {resident.phoneno}")
#
#     # Expenses Table
#     document.add_heading('Expenses', level=2)
#     table = document.add_table(rows=1, cols=3)
#     hdr = table.rows[0].cells
#     hdr[0].text = 'Category'
#     hdr[1].text = 'Description'
#     hdr[2].text = 'Amount'
#
#     for e in expenses:
#         row = table.add_row().cells
#         row[0].text = e.category
#         row[1].text = e.description
#         row[2].text = str(e.amount)
#
#     document.add_paragraph(f"Total Expenses: ₹ {expense_total}")
#
#     # Extra Charges Table
#     document.add_heading('Extra Charges', level=2)
#     table2 = document.add_table(rows=1, cols=2)
#     hdr2 = table2.rows[0].cells
#     hdr2[0].text = 'Description'
#     hdr2[1].text = 'Amount'
#
#     for x in extra_charges:
#         row = table2.add_row().cells
#         row[0].text = x.description
#         row[1].text = str(x.amount)
#
#     document.add_paragraph(f"Total Extra Charges: ₹ {extra_total}")
#
#     document.add_heading(f"Grand Total: ₹ {grand_total}", level=2)
#
#     document.add_paragraph("\nThank you for your payment!")
#
#     # Response
#     response = HttpResponse(
#         content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
#     )
#     response['Content-Disposition'] = f'attachment; filename="{invoice_number}.docx"'
#
#     document.save(response)
#     return response


from django.http import HttpResponse
from docx import Document
from datetime import datetime
import uuid
from decimal import Decimal

from .models import Residents, Expenses, ExtraCharges


def generate_invoice_doc(request, id):
    try:
        resident = Residents.objects.get(id=id)

        expenses = Expenses.objects.filter(RESIDENTS=resident)
        extra_charges = ExtraCharges.objects.filter(RESIDENT=resident)

        # 🔥 Safe Decimal conversion
        expense_total = sum(
            (Decimal(str(e.amount)) for e in expenses),
            Decimal("0.00")
        )

        extra_total = sum(
            (Decimal(str(x.amount)) for x in extra_charges),
            Decimal("0.00")
        )

        grand_total = expense_total + extra_total

        invoice_number = "INV-" + str(uuid.uuid4())[:8].upper()

        document = Document()
        document.add_heading('Apartment Maintenance Invoice', level=1)

        document.add_paragraph(f"Invoice Number: {invoice_number}")
        document.add_paragraph(f"Date: {datetime.now().strftime('%d-%m-%Y')}")

        document.add_paragraph("\nResident Details")
        document.add_paragraph(f"Name: {resident.name}")
        document.add_paragraph(
            f"Flat: {resident.FLAT.flat_number} (Block {resident.FLAT.block})"
        )
        document.add_paragraph(f"Phone: {resident.phoneno}")

        # Expenses
        document.add_heading('Expenses', level=2)
        table = document.add_table(rows=1, cols=3)
        hdr = table.rows[0].cells
        hdr[0].text = 'Category'
        hdr[1].text = 'Description'
        hdr[2].text = 'Amount (₹)'

        for e in expenses:
            row = table.add_row().cells
            row[0].text = str(e.category)
            row[1].text = str(e.description)
            row[2].text = str(e.amount)

        document.add_paragraph(f"Total Expenses: ₹ {expense_total}")

        # Extra Charges
        document.add_heading('Extra Charges', level=2)
        table2 = document.add_table(rows=1, cols=2)
        hdr2 = table2.rows[0].cells
        hdr2[0].text = 'Description'
        hdr2[1].text = 'Amount (₹)'

        for x in extra_charges:
            row = table2.add_row().cells
            row[0].text = str(x.description)
            row[1].text = str(x.amount)

        document.add_paragraph(f"Total Extra Charges: ₹ {extra_total}")

        document.add_heading(f"Grand Total: ₹ {grand_total}", level=2)

        document.add_paragraph("\nThank you for your payment!")

        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        )
        response['Content-Disposition'] = (
            f'attachment; filename="{invoice_number}.docx"'
        )

        document.save(response)
        return response

    except Exception as e:
        return HttpResponse(f"Error generating invoice: {str(e)}", status=500)