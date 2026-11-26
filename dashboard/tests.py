from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from crops.services import evaluate_crop_recommendation
from soil.services import analyze_soil_metrics
from fertilizer.services import calculate_fertilizer_recommendation
from disease.services import DISEASE_PROFILES
from chatbot.models import ChatConversation
from chatbot.services import process_chat_message
from weather.services import generate_agricultural_advisory

class SmartCropAdvisorIntegrationTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testfarmer',
            password='TestPassword123!',
            first_name='Kisan',
            last_name='Kumar'
        )

    def test_home_page_loads(self):
        response = self.client.get(reverse('dashboard:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Grow Smarter with AI-Powered Agriculture")
        self.assertContains(response, "AI Crop Recommendation")

    def test_authentication_flow(self):
        login_success = self.client.login(username='testfarmer', password='TestPassword123!')
        self.assertTrue(login_success)
        response = self.client.get(reverse('dashboard:user_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Kisan")

    def test_crop_recommendation_engine(self):
        data = {
            'nitrogen': 90,
            'phosphorus': 50,
            'potassium': 40,
            'ph': 6.5,
            'temperature': 20.0,
            'humidity': 60.0,
            'rainfall': 90.0,
            'soil_type': 'alluvial',
            'location': 'Punjab'
        }
        result = evaluate_crop_recommendation(data)
        self.assertIn('recommended_crop', result)
        self.assertGreaterEqual(result['confidence_score'], 50.0)
        self.assertTrue(len(result['alternative_crops']) > 0)
        self.assertIn('fertilizer_suggestion', result)

    def test_soil_analysis_service(self):
        data = {
            'nitrogen': 240,
            'phosphorus': 30,
            'potassium': 200,
            'ph': 6.8,
            'organic_carbon': 0.75,
            'soil_type': 'alluvial'
        }
        res = analyze_soil_metrics(data)
        self.assertGreaterEqual(res['health_score'], 0)
        self.assertLessEqual(res['health_score'], 100)
        self.assertIn('health_grade', res)
        self.assertTrue(len(res['recommendations']) > 0)

    def test_fertilizer_calculation_service(self):
        data = {
            'crop_name': 'Wheat',
            'nitrogen': 80,
            'phosphorus': 30,
            'potassium': 30,
            'soil_type': 'alluvial',
            'crop_stage': 'basal'
        }
        res = calculate_fertilizer_recommendation(data)
        self.assertIn('primary_fertilizer', res)
        self.assertIn('dosage_guidance', res)
        self.assertTrue(len(res['application_schedule']) > 0)

    def test_disease_knowledge_base(self):
        self.assertIn('tomato', DISEASE_PROFILES)
        self.assertIn('potato', DISEASE_PROFILES)
        self.assertIn('rice', DISEASE_PROFILES)
        tomato_diseases = DISEASE_PROFILES['tomato']
        self.assertTrue(len(tomato_diseases) > 0)

    def test_chatbot_fallback_engine(self):
        conv = ChatConversation.objects.create(user=self.user, title='Pest Consultation')
        reply = process_chat_message(conv, "How do I control whiteflies and aphids organically?")
        self.assertIn("Yellow Sticky Traps", reply)
        self.assertIn("Disclaimer", reply)

    def test_weather_advisory_logic(self):
        advisory = generate_agricultural_advisory(temp=25.0, humidity=50.0, wind=8.0, rain=0.0, condition="Clear")
        self.assertEqual(advisory['spray_status'], "Optimal Spraying Window")
