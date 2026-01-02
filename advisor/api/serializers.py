from rest_framework import serializers
from advisor.models import AdvisorSession, QuestionBank, Answer
from majors.models import Major

class StartSessionSerializer(serializers.Serializer):
    gpa = serializers.FloatField(required=False)
    free_text = serializers.CharField(required=False, allow_blank=True)

class QuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuestionBank
        fields = ["id", "text", "question_type", "feature_key", "choices"]

class AnswerSerializer(serializers.Serializer):
    session_id = serializers.IntegerField()
    question_id = serializers.IntegerField()
    value_text = serializers.CharField(allow_blank=True)

class SessionResultSerializer(serializers.ModelSerializer):
    recommended_major_name = serializers.SerializerMethodField()

    class Meta:
        model = AdvisorSession
        fields = ["id", "gpa", "free_text", "features_json", "status",
                  "recommended_major", "recommended_major_name", "confidence",
                  "created_at", "updated_at"]

    def get_recommended_major_name(self, obj):
        return obj.recommended_major.name if obj.recommended_major else None
