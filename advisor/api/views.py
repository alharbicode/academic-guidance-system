from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from users.models import User

from advisor.models import AdvisorSession, QuestionBank, Answer
from majors.models import Major

from advisor.ai.rules import gpa_rule_gate
from advisor.ai.nlp import extract_features_from_text
from advisor.ai.engine import (
    predict_major,
    choose_next_question_key,
    get_feature_importance_map
)

from .serializers import (
    StartSessionSerializer,
    QuestionSerializer,
    AnswerSerializer,
    SessionResultSerializer
)

# خريطة major_key -> اسم التخصص الذي سيكون موجود في Major table
MAJOR_KEY_TO_NAME = {
    "MEDICINE": "الطب البشري",
    "DENTISTRY_PHARMACY": "طب الأسنان / الصيدلة",
    "ENGINEERING": "الهندسة",
    "CYBER_CS": "الأمن السيبراني / علوم الحاسوب",
    "BUSINESS_ADMIN": "التخصصات الإدارية",
    "DESIGN_MEDIA": "التصميم والإعلام",
}

def _get_or_create_major_by_key(major_key: str):
    name = MAJOR_KEY_TO_NAME.get(major_key, major_key)
    major, _ = Major.objects.get_or_create(name=name, defaults={"description": "تم إنشاؤه تلقائيًا"})
    return major

def _next_question_for_session(session: AdvisorSession):
    asked = set(session.answers.values_list("question__feature_key", flat=True))
    importance = get_feature_importance_map()
    next_key = choose_next_question_key(session.features_json, asked, importance=importance)
    if not next_key:
        return None
    # نجيب أول سؤال فعال مرتبط بالميزة
    q = QuestionBank.objects.filter(is_active=True, feature_key=next_key).order_by("order", "id").first()
    return q

class StartSessionAPIView(APIView):
    """
    POST /api/advisor/start/
    body: {gpa, free_text}
    """
    def post(self, request):
        ser = StartSessionSerializer(data=request.data)
        ser.is_valid(raise_exception=True)

        user = request.user if request.user.is_authenticated else User.objects.filter(role="student").first()
  # لازم تكون مسجل دخول (نضبط لاحقاً auth)
        gpa = ser.validated_data.get("gpa", None)
        free_text = ser.validated_data.get("free_text", "")

        session = AdvisorSession.objects.create(student=user, gpa=gpa, free_text=free_text)

        # NLP من النص الحر
        nlp_feats = extract_features_from_text(free_text)
        if nlp_feats:
            session.features_json.update(nlp_feats)
            session.save(update_fields=["features_json"])

        # Rule gate بالمعدل
        major_key, conf = gpa_rule_gate(gpa)
        if major_key:
            session.recommended_major = _get_or_create_major_by_key(major_key)
            session.confidence = conf
            session.status = "done"
            session.save(update_fields=["recommended_major", "confidence", "status"])
            return Response({
                "status": "done",
                "session": SessionResultSerializer(session).data
            })

        # وإلا نرجع أول سؤال
        q = _next_question_for_session(session)
        if not q:
            return Response({"detail": "لا توجد أسئلة في بنك الأسئلة."}, status=400)

        session.last_question = q
        session.save(update_fields=["last_question"])

        return Response({
            "status": "question",
            "session_id": session.id,
            "question": QuestionSerializer(q).data
        })

class SubmitAnswerAPIView(APIView):
    """
    POST /api/advisor/answer/
    body: {session_id, question_id, value_text}
    """
    def post(self, request):
        ser = AnswerSerializer(data=request.data)
        ser.is_valid(raise_exception=True)

        session = get_object_or_404(AdvisorSession, id=ser.validated_data["session_id"])
        q = get_object_or_404(QuestionBank, id=ser.validated_data["question_id"], is_active=True)

        # خزّن الإجابة
        ans, _ = Answer.objects.update_or_create(
            session=session,
            question=q,
            defaults={"value_text": ser.validated_data["value_text"]}
        )

        # تحويل الإجابة إلى feature
        val = ser.validated_data["value_text"].strip()

        # منطق مبسط:
        # - لو bool: "نعم" =>1, غيرها=>0
        # - لو number: نحاول float
        # - لو text/choice: نخزن 1 إذا مكتوب شيء (ممكن توسعة لاحقًا)
        if q.question_type == "bool":
            session.features_json[q.feature_key] = 1 if val in ["نعم", "yes", "1", "true", "صح"] else 0
        elif q.question_type == "number":
            try:
                session.features_json[q.feature_key] = float(val)
            except:
                session.features_json[q.feature_key] = 0.0
        else:
            session.features_json[q.feature_key] = 1 if val else 0

        session.save(update_fields=["features_json"])

        # تنبؤ ML
        major_key, conf, proba = predict_major({**session.features_json, "gpa": session.gpa or 0})

        # قرار التوقف (ثقة أو حد أسئلة)
        asked_count = session.answers.count()
        if conf >= 0.75 or asked_count >= 7:
            session.recommended_major = _get_or_create_major_by_key(major_key)
            session.confidence = conf
            session.status = "done"
            session.save(update_fields=["recommended_major", "confidence", "status"])
            return Response({
                "status": "done",
                "session": SessionResultSerializer(session).data,
                "proba": proba
            })

        # سؤال تالي
        next_q = _next_question_for_session(session)
        if not next_q:
            # ما بقي أسئلة: ننهي بأفضل قرار
            session.recommended_major = _get_or_create_major_by_key(major_key)
            session.confidence = conf
            session.status = "done"
            session.save(update_fields=["recommended_major", "confidence", "status"])
            return Response({
                "status": "done",
                "session": SessionResultSerializer(session).data,
                "proba": proba
            })

        session.last_question = next_q
        session.save(update_fields=["last_question"])

        return Response({
            "status": "question",
            "session_id": session.id,
            "question": QuestionSerializer(next_q).data,
            "proba": proba
        })

class GetSessionAPIView(APIView):
    """
    GET /api/advisor/session/<id>/
    """
    def get(self, request, session_id):
        session = get_object_or_404(AdvisorSession, id=session_id)
        return Response(SessionResultSerializer(session).data)
