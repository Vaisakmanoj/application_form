from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth import authenticate, login
from django.contrib import messages
from libraryapp.models import CustomUser,LIBRARYUSER,BOOK,CATEGORY,CART,Rental,PurchaseHistory
from django.core.mail import send_mail
from django.conf import settings
import os
from django.db.models import Q
import random
from django.contrib.auth import update_session_auth_hash
import re
from .forms import BookSearchForm,RentalForm
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.http import HttpResponse



# Create your views here.
def home(request):
    return render(request,'home.html')

def log(request):
    return render(request,'login.html')

def abt(request):
    return render(request,'about.html')

def signup(request):
    return render(request,'signup.html')

def userhome(request):
    c = CATEGORY.objects.all()
    cri = BOOK.objects.all()
    
    print(c)
    return render(request, "userhome.html", {'ckey': c, 'crikey': cri})



def loginuserpage(request):
    if request.method == 'POST':
        uname = request.POST['username']
        pswd = request.POST['password']
        usr = authenticate(username=uname, password=pswd)
        if usr is not None:
            login(request, usr)
            if usr.is_superuser:  # Check if the user is a superuser
                return redirect('adminhome')  # Redirect to admin home
            elif usr.user_type == '1':  # Check if the user is of type '1'
                return redirect('adminhome')  # Redirect to admin home
            else:
                return redirect('userhome')  # Redirect to user home
        else:
            messages.info(request, "Invalid username and password.")
            return redirect('loginuserpage')
    return render(request, 'login.html')

import re


def adduser(request):
    if request.method == 'POST':
        fname = request.POST['firstname']
        lname = request.POST['lastname']
        uname = request.POST['username']
        em = request.POST['email']
        tage = request.POST['tage']
        tphnno = request.POST['tphnno']
        usrtype = request.POST['text']

        
        if not re.match(r'.+@.+\.com$', em):
            messages.error(request, 'Invalid email domain.')
            return redirect('signup')

        
        if 'tpht' not in request.FILES or not request.FILES['tpht']:
            messages.error(request, 'Please add a profile picture.')
            return redirect('signup')

        tpht = request.FILES['tpht']

        
        if CustomUser.objects.filter(username=uname).exists():
            messages.error(request, 'Username already exists. Please choose a different one.')
            return redirect('signup')
        if CustomUser.objects.filter(email=em).exists():
            messages.error(request, 'Email already exists. Please use a different one.')
            return redirect('signup')

        
        usr = CustomUser.objects.create_user(
            first_name=fname,
            last_name=lname,
            username=uname,
            email=em,
            user_type=usrtype
        )
        usr.save()

        
        s = LIBRARYUSER(
            t_user=usr,
            t_age=tage,
            t_phnno=tphnno,
            t_pht=tpht
        )
        s.save()

        
        messages.success(request, 'User registered successfully! Please wait for admin approval.')
        return redirect('signup')
    else:
        return render(request, 'signup.html')



    
def adminhome(request):
    pending_users = CustomUser.objects.filter(user_type__in=['2'], status='pending')
    pendingcount = pending_users.count()
    return render(request, 'adminhome.html', {'pendingcountkey':pendingcount})


def pending_users(request):
    pending_users = CustomUser.objects.filter(user_type__in=['2'], status='pending')

    pendingcount = pending_users.count()
    context = {
        'pending_users': pending_users,
        'pendingcountkey': pendingcount,
    }
    return render(request, 'pendingusers.html', context)

def approving(request, user_id):
    try:
        usr = CustomUser.objects.get(id=user_id)
    except CustomUser.DoesNotExist:
        messages.error(request, 'User does not exist.')
        return redirect('pending_users')

    if usr.user_type == '2':
        usr.status = '1'
        usr.save()
        psw = usr
        try:
            tr = LIBRARYUSER.objects.get(t_user=usr)
        except LIBRARYUSER.DoesNotExist:
            messages.error(request, 'user does not exist.')
            return redirect('pending_users')
        
        pas = str(random.randint(100000, 999999))
        psw.set_password(pas)
        psw.save()
        tu = tr.t_user.username
        te = tr.t_user.email
        subject = 'admin approved'
        message = f'username: {tu}\npassword: {pas}\nemail: {te}'
        send_mail(subject, message, settings.EMAIL_HOST_USER, [usr.email])
        messages.info(request, 'User approved')
        return redirect('pending_users')

    messages.error(request, 'Invalid user type.')
    return redirect('pending_users')

def disapprove_user(request, user_id):
    user = CustomUser.objects.get(id=user_id)
    user.status = 'disapproved'
    user.save()
    messages.warning(request, f'{user.get_full_name()} has been disapproved.')
    return redirect('pending_users')

def logout(request):
    return render(request,'home.html')


    

def managebook(request):
    
    cr = BOOK.objects.all()

    
    pending_users = CustomUser.objects.filter(user_type__in=['2'], status='pending')
    pendingcount = pending_users.count()

    
    context = {
        'crkey': cr,
        'pendingcountkey': pendingcount
    }
    return render(request, "managebook.html", context)


def editbook(request,pk):
    crs=BOOK.objects.get(id=pk)
    
    return render(request,'editbook.html',{'crskey':crs})

def updatebook(request,pk):
    if request.method=='POST':
        cr=BOOK.objects.get(id=pk)
        cr.title=request.POST['bname']
        cr.author=request.POST['au']
        cr.count=request.POST['cnt']
        cr.price=request.POST['price']
        # cr.syllabus=request.FILES['us']
        if len(request.FILES)!=0:
            if len(cr.book_demo)>0:
                os.remove(cr.book_demo.path)
            cr.book_demo=request.FILES.get('ub')
        
        
        cr.save()
        return redirect('managebook')
    return render(request,'editbook.html')

def addcategory(request):
    if request.method=='POST':
        ctname=request.POST['cname']
        
        cat=CATEGORY(c_name=ctname)
        cat.save()
        messages.info(request,"success..")
        return redirect('category')




def showuser(request):
    ur = LIBRARYUSER.objects.all()

    
    pending_users = CustomUser.objects.filter(user_type__in=['2'], status='pending')
    pendingcount = pending_users.count()

    return render(request, "showuser.html", {'urkey': ur, 'pendingcountkey': pendingcount})




def deleteuser(request,pk):
    u=LIBRARYUSER.objects.get(id=pk)
    
    usr=u.t_user
    usr.delete()
    u.delete()
    return redirect('showuser')


def category(request):
    
    pending_users = CustomUser.objects.filter(user_type__in=['2'], status='pending')
    pendingcount = pending_users.count()

    
    context = {
        'pendingcountkey': pendingcount
    }
    return render(request, 'addcategory.html', context)




def product(request):
    ct = CATEGORY.objects.all()

    
    pending_users = CustomUser.objects.filter(user_type__in=['2'], status='pending')
    pendingcount = pending_users.count()

    
    context = {
        'ctkey': ct,
        'pendingcountkey': pendingcount
    }
    return render(request, 'addbook.html', context)


def addproduct(request):
    if request.method=='POST':
        bkname=request.POST['bname']
        auname=request.POST['auname']
        count=request.POST['qty']
        rs=request.POST['price']
        prpht=request.FILES['ub']
        prctsel=request.POST['pctsel']
        ct=CATEGORY.objects.get(id=prctsel)
        st=BOOK(title=bkname,author=auname,count=count,price=rs,book_demo=prpht,p_cat=ct)
        st.save()
        messages.error(request, 'book added successul.')
        return redirect('product')
    
def allcategory(request):
    c=CATEGORY.objects.all()
    print(c)
    return render(request,"userhome.html",{'ckey':c})

def categorypage(request, c_name):
    ct=CATEGORY.objects.get(c_name=c_name)
    pr = BOOK.objects.filter(p_cat=ct)
    c=CATEGORY.objects.all()  
    return render(request, 'categorypage.html', {'categorykey': ct, 'productskey': pr,'ckey':c})




def cartpage(request):
    if request.method == 'POST':
        cart_item_id = request.POST.get('cart_item_id')
        action = request.POST.get('action')

        # vaisak
        cart_item = get_object_or_404(CART, id=cart_item_id)
        product = cart_item.c_prdt

        
        if action == 'increment':
            
            if product.count > 0:
                cart_item.c_qty += 1
                product.count -= 1  
                cart_item.save()
                product.save()

        
        elif action == 'decrement':
            if cart_item.c_qty > 1:
                cart_item.c_qty -= 1
                product.count += 1  
                cart_item.save()
                product.save()
            else:
                
                product.count += cart_item.c_qty  
                product.save()
                cart_item.delete()

        return redirect('cartpage')

    
    cart_items = CART.objects.filter(c_user=request.user)
    total = sum(item.c_prdt.price * item.c_qty for item in cart_items)

    
    c = CATEGORY.objects.all()
    cart_count = cart_items.count()

    return render(request, 'cartpage.html', {
        'crtkey': cart_items,
        'totalkey': total,
        'ckey': c,
        'cart_count': cart_count
    })


def removefromcart(request,pk):
    c=CART.objects.get(id=pk)
    c.delete()
    return redirect('cartpage')

def addtocart(request, pk):
    pr = get_object_or_404(BOOK, id=pk)
    
    
    if pr.count == 0:
        messages.error(request, "This item is currently out of stock.")
        return redirect('userhome')  
    
    
    cart_item, created = CART.objects.get_or_create(c_user=request.user, c_prdt=pr)
    
    
    if created:
        cart_item.c_qty = 1
        pr.count -= 1  
        pr.save()  
        cart_item.save()
    else:
        
        if cart_item.c_qty < pr.count + 1:
            cart_item.c_qty += 1
            pr.count -= 1  
            cart_item.save()
            pr.save()
        else:
            messages.error(request, f"Cannot add more than {pr.count} of this item to the cart.")
    
    return redirect('cartpage')

def resetpassword(request):
    categories = CATEGORY.objects.all()  
    return render(request,'resetpassword.html' , { 'ckey': categories})


def updatepassword(request):
    if request.method == 'POST':
        current_password = request.POST['crntpswd']
        new_password = request.POST['newpswd']
        confirm_password = request.POST['cnfmpswd']
        user = request.user

        if not user.check_password(current_password):
            messages.error(request, 'Current password incorrect.')
            return redirect('updatepassword')

        if len(new_password) < 6:
            messages.error(request, 'Password must be at least 6 characters long.')
            return redirect('updatepassword')

        if not re.search(r'^(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{6,}$', new_password):
            messages.error(request, 'Password must contain at least one uppercase letter, one digit, and one special character.')
            return redirect('updatepassword')

        if current_password == new_password:
            messages.error(request, 'New password must be different from the current password.')
            return redirect('updatepassword')

        if new_password != confirm_password:
            messages.error(request, 'New password and confirm password do not match.')
            return redirect('updatepassword')

        user.set_password(new_password)
        user.save()
        update_session_auth_hash(request, user)
        messages.success(request, 'Password successfully updated!')
        return redirect('resetpassword')

    return render(request, 'resetpassword.html')



def view_users_history(request):
    
    users = CustomUser.objects.filter(is_superuser=False, is_staff=False).prefetch_related('rentals', 'purchases')
    
    context = {
        'users': users,
    }
    return render(request, 'view_users_history.html', context)

def book_list(request):
    books = BOOK.objects.all()
    return render(request, 'bstatus.html', {'books': books})

#hhhhhhhhhhhhhh 



def book_search_view(request):
    form = BookSearchForm(request.GET)
    books = None  
    categories = CATEGORY.objects.all()  

    if request.method == 'GET' and form.is_valid():
        query = form.cleaned_data.get('search_query')
        if query:
            books = BOOK.objects.filter(title__icontains=query) | BOOK.objects.filter(author__icontains=query)

    context = {
        'form': form,
        'books': books,
        'ckey': categories,  
    }
    return render(request, 'book_search.html', context)


    





def book_detail_view(request, book_id):
    book = get_object_or_404(BOOK, id=book_id)
    context = {
        'book': book,
    }
    return render(request, 'book_detail.html', context)


from django.shortcuts import get_object_or_404



@login_required
def viewprofile(request):
    s = get_object_or_404(LIBRARYUSER, t_user=request.user)
    categories = CATEGORY.objects.all()  
    return render(request, 'view_profile.html', {'skey': s, 'ckey': categories})



@login_required
def rent_book(request, book_id):
    book = get_object_or_404(BOOK, id=book_id)
    
    if request.method == 'POST':
        form = RentalForm(request.POST)
        
        if form.is_valid():
            rental = form.save(commit=False)
            rental.user = request.user
            rental.book = book
            rental.save()

            
            if book.count > 0:
                book.count -= 1
                if book.count == 0:
                    book.available = False
                book.save()

            
            subject = 'Your Book Rental Confirmation'
            message = f"Dear {request.user.username},\n\nThank you for renting a book from our library. You have successfully rented the following book:\n"
            message += f"\n- {book.title}\n"
            message += f"\nPlease return the book by {rental.return_date}.\n\nWe hope you enjoy reading!\n\nBest regards,\nYour Libraria Team"

            recipient_email = request.user.email
            send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [recipient_email])

            return redirect('userhome')
    
    else:
        form = RentalForm()

    return render(request, 'rent_book.html', {'form': form, 'book': book})





@login_required
def rental_history(request):
    rentals = Rental.objects.filter(user=request.user)
    for rental in rentals:
        rental.calculate_fine()  
        rental.calculate_damage_loss_fine()  

    categories = CATEGORY.objects.all()  

    return render(request, 'rental_history.html', {'rentals': rentals, 'ckey': categories})



from django.contrib.admin.views.decorators import staff_member_required



@staff_member_required
def issue_fine(request, rental_id):
    rental = get_object_or_404(Rental, id=rental_id)
    if request.method == 'POST':
        fine_amount = request.POST.get('fine')
        rental.fine = fine_amount
        rental.save()
        return redirect('admin_rental_list')

    return render(request, 'issue_fine.html', {'rental': rental})

#pay fine
@login_required
def return_book(request, rental_id):
    rental = get_object_or_404(Rental, id=rental_id, user=request.user)
    
    if request.method == 'POST':
        
        rental.returned = True
        rental.save()

        
        rental.book.count += 1
        rental.book.available = True
        rental.book.save()

        
        if rental.fine > 0 and not rental.fine_paid:
            return redirect('pay_fine', rental_id=rental.id)
        else:
            return redirect('rental_history')

    return render(request, 'return_book.html', {'rental': rental})
    

@login_required
def pay_fine(request, rental_id):
    rental = get_object_or_404(Rental, id=rental_id, user=request.user)
    
    if request.method == 'POST':
        
        rental.fine_paid = True
        rental.save()
        
        return redirect('rental_history')

    return render(request, 'pay_fine.html', {'rental': rental})

def user_rental_history(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    rentals = Rental.objects.filter(user=user).select_related('book')
    
    return render(request, 'rental_history2.html', {
        'user': user,
        'rentals': rentals,
    })




def checkout(request):
    cart_items = CART.objects.filter(c_user=request.user)
    book_titles = []

    for item in cart_items:
        book = item.c_prdt

        
        if book.count >= item.c_qty:
            
            book.count -= item.c_qty
            book.save()

            
            PurchaseHistory.objects.create(
                user=request.user,
                book=book,
                quantity=item.c_qty
            )

            
            book_titles.append(book.title)
        else:
            
            messages.error(request, f"Not enough copies of {book.title} available.")
            return redirect('cartpage')  

    
    subject = 'Your Book Order Confirmation'
    message = f"Dear {request.user.username},\n\nThank you for your purchase. The following books will be delivered to you within 3 days:\n"
    message += '\n'.join(book_titles)
    message += "\n\nWe hope you enjoy your books!\n\nBest regards,\nYour Bookstore Team"

    recipient_email = request.user.email
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [recipient_email])

    
    cart_items.delete()

    
    messages.success(request, "Checkout successful! A confirmation email has been sent to your email address.")
    return render(request, 'checkout.html')


def purchase_history(request):
    history = PurchaseHistory.objects.filter(user=request.user).order_by('-purchase_date')
    categories = CATEGORY.objects.all()  
    return render(request, 'purchase_history.html', {'history': history , 'ckey': categories})




def user_purchase_history(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    history = PurchaseHistory.objects.filter(user=user).order_by('-purchase_date')
    return render(request, 'user_purchase_history.html', {'history': history, 'user': user})

def editprofile(request):
    teacher = LIBRARYUSER.objects.get(t_user=request.user)
    categories = CATEGORY.objects.all()  
    return render(request,'editprofile.html',{'tkey': teacher , 'ckey': categories})



def edituser(request, teacher_id):
    teacher = LIBRARYUSER.objects.get(id=teacher_id)
    
    if request.method == 'POST':
        firstname = request.POST.get('firstname')
        lastname = request.POST.get('lastname')
        new_username = request.POST.get('username')
        sage = request.POST.get('tage')
        sphnno = request.POST.get('tphnno')
        email = request.POST.get('email')
        
        profile_picture = request.FILES.get('profile_picture')

        
        teacher.t_user.first_name = firstname
        teacher.t_user.last_name = lastname
        teacher.t_age = sage
        teacher.t_phnno = sphnno

        
        if new_username != teacher.t_user.username:
            if CustomUser.objects.filter(username=new_username).exists():
                messages.error(request, 'Username already exists. Please choose a different one.')
                return redirect('editprofile')
            teacher.t_user.username = new_username
        
        
        if email != teacher.t_user.email:  
            if CustomUser.objects.filter(email=email).exists():
                messages.error(request, 'This email address is already in use. Please use a different one.')
                return redirect('editprofile')
            if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
                messages.error(request, 'Please enter a valid email address.')
                return redirect('editprofile')
        
        
        teacher.t_user.email = email

        
        if profile_picture:
            teacher.t_pht = profile_picture

        
        teacher.t_user.save()
        teacher.save()

        messages.success(request, 'Profile updated successfully!')
        return redirect('viewprofile')

    else:
        context = {
            'tkey': teacher,
        }
        return render(request, 'editprofile.html', context)



def checkout3(request):
    
    user = request.user  

    
    CART.objects.filter(c_user=user).delete()

    
    return render(request, 'checkout.html')


def send_reminder(request, rental_id):
    
    rental = get_object_or_404(Rental, id=rental_id)
    
    
    user_email = rental.user.email
    book_title = rental.book.title
    fine = rental.fine
    
    
    subject = f'Reminder to Return Book: {book_title}'
    message = (f'Dear {rental.user.username},\n\n'
               f'You rented the book "{book_title}" on {rental.rental_date}.\n'
               f'You were supposed to return it by {rental.return_date}.\n'
               f'Please return the book immediately.\n')

    if fine > 0:
        message += f'Additionally, you have an outstanding fine of Rs. {fine}.\n'
    
    message += '\nThank you.'

    
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [user_email],
        fail_silently=False,
    )

    
    messages.success(request, f'Reminder sent to {rental.user.username}.')

   
    return redirect('user_rental_history', user_id=rental.user.id)




@login_required
def report_damage_or_loss(request, rental_id):
    rental = get_object_or_404(Rental, id=rental_id)
    if request.method == 'POST':
        rental.report_damage_or_loss()
        return redirect('rental_history')

    return render(request, 'report_damage_or_loss.html', {'rental': rental})

@login_required
def pay_fine(request, rental_id):
    rental = get_object_or_404(Rental, id=rental_id)
    if request.method == 'POST':
        rental.fine_paid = True
        rental.save()
        return redirect('rental_history')

    return render(request, 'pay_fine.html', {'rental': rental})

@login_required
def apply_damage_fine(request, rental_id):
    rental = get_object_or_404(Rental, id=rental_id)
    if request.method == 'POST':
        rental.apply_damage_fine()
        return redirect('rental_history')

    return render(request, 'apply_damage_fine.html', {'rental': rental})



def all_rentals_view(request):
    if request.user.is_staff:
        
        all_rentals = Rental.objects.select_related('user', 'book').all()
        print(f"Number of rentals fetched: {all_rentals.count()}")  

        
        pending_users = CustomUser.objects.filter(user_type__in=['2'], status='pending')
        pendingcount = pending_users.count()

        
        today = timezone.now().date()

        
        context = {
            'all_rentals': all_rentals,
            'pendingcountkey': pendingcount,
            'today': today
        }
        return render(request, 'allrental.html', context)
    else:
        return render(request, 'error.html', {'message': 'You are not authorized to view this page'})



def notify_user_view(request, user_id):
    
    user = get_object_or_404(CustomUser, id=user_id)
    
    
    overdue_rentals = Rental.objects.filter(user=user, return_date__lt=timezone.now().date(), returned=False)
    
    if overdue_rentals.exists():
        
        message = f"Dear {user.username},\n\nYou have exceeded the rental period for the following book(s):\n"
        for rental in overdue_rentals:
            message += f"- {rental.book.title} (Return Date: {rental.return_date})\n"
        message += "\nPlease return the book(s) and pay any applicable fines.\n\nThank you."
        
        
        send_mail(
            'Rental Period Exceeded - Fine Notification',
            message,
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            fail_silently=False,
        )
        
        
        messages.success(request, f"Notification sent to {user.username} at {user.email}.")
    else:
        
        messages.error(request, f"No overdue rentals found for {user.username}.")
    
    
    return redirect('all_rentals_view')