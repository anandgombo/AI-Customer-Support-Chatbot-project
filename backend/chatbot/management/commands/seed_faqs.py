from django.core.management.base import BaseCommand

from chatbot.models import FAQ

SAMPLE_FAQS = [
    {
        "question": "What are your working hours?",
        "answer": "Our support team is available Monday to Saturday, 9:00 AM to 7:00 PM IST. You can leave a message anytime and we will get back to you on the next working day.",
        "category": "General"
    },
    {
        "question": "How can I reset my password?",
        "answer": "Go to the login page and click 'Forgot Password'. Enter your registered email address and you will receive a password reset link. If you do not see the email, check your spam folder.",
        "category": "Account"
    },
    {
        "question": "How do I track my order?",
        "answer": "Open 'My Orders' in your account and click on the order to see live tracking details. You will also receive tracking updates on your registered email address.",
        "category": "Orders"
    },
    {
        "question": "What is your return and refund policy?",
        "answer": "You can request a return within 7 days of delivery if the product is unused and in its original packaging. Refunds are processed within 5 to 7 working days after the returned item is received.",
        "category": "Returns"
    },
    {
        "question": "How long does shipping take?",
        "answer": "Standard shipping takes 3 to 5 working days depending on your location. Express delivery is available for most cities and takes 1 to 2 working days.",
        "category": "Shipping"
    },
    {
        "question": "Which payment methods do you accept?",
        "answer": "We accept UPI, credit and debit cards, net banking, and cash on delivery for eligible pincodes.",
        "category": "Payments"
    },
    {
        "question": "How can I contact customer support?",
        "answer": "You can contact us through this chat, email us at support@example.com, or call our helpline during working hours. Please keep your order ID ready for faster help.",
        "category": "General"
    },
    {
        "question": "Can I cancel my order after placing it?",
        "answer": "Yes, you can cancel your order from 'My Orders' as long as it has not been shipped. Once shipped, cancellation is not possible, but you can request a return after delivery.",
        "category": "Orders"
    },
    {
        "question": "How do I update my email address or phone number?",
        "answer": "Go to Account Settings and edit your contact details. For security, we may send a verification code to confirm the new email address or phone number.",
        "category": "Account"
    },
    {
        "question": "Do you offer discounts or coupon codes?",
        "answer": "Yes, we run seasonal offers and discount coupons. You can apply a coupon code on the checkout page before making the payment.",
        "category": "Payments"
    },
    {
        "question": "What should I do if my payment failed but money was deducted?",
        "answer": "If money was deducted but the order was not created, it is usually reversed automatically within 5 to 7 working days. If it does not reflect, contact your bank with the transaction reference number.",
        "category": "Payments"
    },
    {
        "question": "Is my personal information safe with you?",
        "answer": "Yes. We use your information only to process orders and provide support. We do not sell your personal data to anyone.",
        "category": "Privacy"
    }
]


class Command(BaseCommand):
    help = "Seed sample support FAQs (idempotent, safe to run on every deploy)."

    def handle(self, *args, **options):
        created = 0
        for item in SAMPLE_FAQS:
            _, was_created = FAQ.objects.get_or_create(
                question=item["question"],
                defaults={"answer": item["answer"], "category": item["category"]},
            )
            created += int(was_created)
        self.stdout.write(self.style.SUCCESS(
            f"Sample FAQs ready: {created} created, {len(SAMPLE_FAQS) - created} already present."
        ))
