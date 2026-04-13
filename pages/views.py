# views.py
import requests
import os
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required # Import decorator này
from django.conf import settings # Cần import settings để tham chiếu AUTH_USER_MODEL
from django.views.generic import TemplateView
from django.shortcuts import render, redirect
# Import model DiagnosisHistory
from pages.models import DiagnosisHistory
# Import timezone để xử lý ngày giờ
from django.utils.timezone import now
# Import os.path để lấy tên file
import os.path



# Các View đơn giản chỉ hiển thị template (yêu cầu đăng nhập)
class HomePageView(LoginRequiredMixin, TemplateView):
    login_url = '/accounts/login/'
    template_name = "pages/home.html"

class ContactPageView(LoginRequiredMixin, TemplateView):
    login_url = '/accounts/login/'
    template_name = "pages/contact.html"

class FAQPageView(LoginRequiredMixin, TemplateView):
    login_url = '/accounts/login/'
    template_name = "pages/faq.html"

# Xử lý POST request để dự đoán
@login_required(login_url='/accounts/login/')
def predict(request):
    if request.method == 'POST' and request.FILES.get('xray'):
        file = request.FILES.get('xray')
        
        try:
            # Gửi ảnh sang FastAPI
            # Đọc file ảnh dạng binary để gửi qua API
            files = {'file': (file.name, file.read(), file.content_type)}
            response = requests.post("http://127.0.0.1:8000/predict/", files=files)
            
            if response.status_code == 200:
                data = response.json()
                class_name = data['prediction']
                confidence = data['confidence']
                
                # Lưu lịch sử vào Database thông qua Django Model
                file.seek(0) # Reset con trỏ file trước khi lưu
                history_record = DiagnosisHistory.objects.create(
                    user=request.user,
                    file=file,
                    result=f"{class_name} ({confidence})"
                )
                
                # Giữ nguyên lịch sử để hiển thị (từ file cũ)
                user_history = DiagnosisHistory.objects.filter(user=request.user).order_by('-date')
                return render(request, "pages/result.html", {
                    'result': class_name,
                    'confidence': confidence,
                    'history': user_history
                })
            else:
                return render(request, "pages/diagnose.html", {'error': 'Lỗi AI Server.'})

        except Exception as e:
            return render(request, "pages/diagnose.html", {'error': f'Không thể kết nối đến AI Server: {e}'})

    return redirect('pages:diagnose')

# Hàm này được sử dụng cho đường dẫn /diagnose/ (GET request)
@login_required(login_url='/accounts/login/') # Yêu cầu đăng nhập cho view này
def diagnose(request):
    # Lấy lịch sử chẩn đoán CHỈ CỦA USER HIỆN TẠI để hiển thị trên trang diagnose ban đầu
    user_history = DiagnosisHistory.objects.filter(user=request.user).order_by('-date')

    # Thêm thuộc tính filename_display cho mỗi mục lịch sử
    for item in user_history:
        if item.file and item.file.name:
            item.filename_display = os.path.basename(item.file.name)
        else:
            item.filename_display = "No file"

    # Truyền biến 'history' (chứa lịch sử của user hiện tại) vào template diagnose.html
    return render(request, 'pages/diagnose.html', {'history': user_history})