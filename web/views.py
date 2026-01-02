from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from advisor.ai_engine import pick_next_question, gpa_rule, update_features, finalize_recommendation
from advisor.models import Answer, QuestionBank
from users.models import User
from majors.models import Major
from advisor.models import AdvisorSession
from advisor.ai_rules import recommend_by_gpa
from django.shortcuts import get_object_or_404

from advisor.models import Answer, QuestionBank
from advisor.ai_engine import pick_next_question, gpa_rule, update_features, finalize_recommendation
def home(request):
    return render(request, "web/home.html")


def register_view(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "").strip()
        password2 = request.POST.get("password2", "").strip()

        if not username or not password:
            messages.error(request, "الرجاء إدخال اسم المستخدم وكلمة المرور.")
            return redirect("web_register")

        if password != password2:
            messages.error(request, "كلمتا المرور غير متطابقتين.")
            return redirect("web_register")

        if User.objects.filter(username=username).exists():
            messages.error(request, "اسم المستخدم مستخدم مسبقًا.")
            return redirect("web_register")

        user = User.objects.create_user(username=username, password=password)
        user.role = "student"
        user.is_staff = False
        user.is_superuser = False
        user.save()

        login(request, user)
        return redirect("web_colleges")

    return render(request, "web/register.html")


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "").strip()

        user = authenticate(request, username=username, password=password)
        if user is None:
            messages.error(request, "بيانات الدخول غير صحيحة.")
            return redirect("web_login")

        if getattr(user, "role", "") != "student":
            messages.error(request, "هذه الصفحة مخصصة للطلاب فقط.")
            return redirect("web_login")

        login(request, user)
        return redirect("web_colleges")

    return render(request, "web/login.html")


def logout_view(request):
    logout(request)
    return redirect("web_home")


@login_required(login_url="/auth/login/")
def colleges_view(request):
    categories = Major.objects.values("category").distinct().order_by("category")

    label_map = dict(Major.CATEGORY_CHOICES)
    cards = []
    for c in categories:
        key = c["category"]
        cards.append({
            "key": key,
            "label": label_map.get(key, key),
            "count": Major.objects.filter(category=key).count(),
        })

    return render(request, "web/colleges.html", {"cards": cards})



@login_required(login_url="/auth/login/")
def advisor_start(request):
    category = request.GET.get("category", "other")
    request.session["selected_category"] = category

    # ✅ status لازم يكون running حسب موديلك
    session = AdvisorSession.objects.create(student=request.user, status="running")
    request.session["advisor_session_id"] = session.id

    return redirect("web_advisor_question")




@login_required(login_url="/auth/login/")
def advisor_question(request):
    session_id = request.session.get("advisor_session_id")
    if not session_id:
        return redirect("web_colleges")

    session = AdvisorSession.objects.get(id=session_id)

    # 1) لو الجلسة مكتملة نذهب للنتيجة
    if session.status == "done":
        return redirect("web_advisor_result", session_id=session.id)

    # 2) لو ما سجلنا GPA بعد → نظهر صفحة المعدل
    if session.gpa is None:
        if request.method == "POST":
            gpa = float(request.POST.get("gpa", "0").strip())
            session.gpa = gpa
            session.save(update_fields=["gpa", "updated_at"])
            request.session["gpa"] = gpa

            # ✅ طبّق قاعدة المعدل مباشرة لو تنطبق
        

            # غير ذلك: نكمل للأسئلة
            return redirect("web_advisor_question")

        return render(request, "web/gpa_question.html")

    # 3) عندنا GPA → نجيب سؤال ديناميكي
    q = pick_next_question(session, request.session.get("selected_category", "other"))
    if not q:
        # ما عاد فيه أسئلة → ننهي
        major, conf, top3 = finalize_recommendation(session, request.session.get("selected_category", "other"))
        session.recommended_major = major
        session.confidence = conf
        session.status = "done"
        session.save(update_fields=["recommended_major", "confidence", "status", "updated_at"])
        request.session["top3"] = top3
        return redirect("web_advisor_result", session_id=session.id)

    if request.method == "POST":
        answer_val = request.POST.get("answer", "").strip()

        # حفظ الإجابة
        Answer.objects.update_or_create(
            session=session,
            question=q,
            defaults={"value_text": answer_val}
        )

        # تحديث features_json
        update_features(session, q, answer_val)

        # شرط إنهاء بعد 6 أسئلة (اختياري)
        MAX_QUESTIONS = 10
        if session.answers.count() >= MAX_QUESTIONS:


            major, conf, top3 = finalize_recommendation(session, request.session.get("selected_category", "other"))
            session.recommended_major = major
            session.confidence = conf
            session.status = "done"
            session.save(update_fields=["recommended_major", "confidence", "status", "updated_at"])
            request.session["top3"] = top3
            return redirect("web_advisor_result", session_id=session.id)

        return redirect("web_advisor_question")

    return render(request, "web/dynamic_question.html", {"q": q})



@login_required(login_url="/auth/login/")
def advisor_result(request, session_id):
    session = AdvisorSession.objects.select_related("recommended_major").get(id=session_id)

    rec_title = session.recommended_major.name if session.recommended_major else request.session.get("rec_name", "—")
    confidence = session.confidence if session.confidence is not None else request.session.get("confidence", 0)
    top3 = request.session.get("top3", [])

    return render(request, "web/result.html", {
        "session": session,
        "rec_title": rec_title,
        "confidence_percent": int(float(confidence) * 100),
        "category": request.session.get("selected_category"),
        "gpa": session.gpa,
        "top3": top3,
    })

@login_required(login_url="/auth/login/")
def majors_list(request):
    category = request.GET.get("category")

    majors = Major.objects.all()
    if category:
        majors = majors.filter(category=category)

    categories = Major.CATEGORY_CHOICES

    return render(request, "web/majors_list.html", {
        "majors": majors,
        "categories": categories,
        "selected_category": category,
    })

@login_required(login_url="/auth/login/")
def major_detail(request, major_id):
    major = get_object_or_404(Major, id=major_id)
    related = Major.objects.filter(category=major.category).exclude(id=major.id)[:6]

    return render(request, "web/major_detail.html", {
        "major": major,
        "related": related,
    })
