from celery import shared_task
import time

from celery import shared_task
import time
import random
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

@shared_task
def process_payment(booking_id, amount):
    """
    Simulates secure payment processing with mock gateway integration.
    Includes security features like tokenization, fraud detection, and compliance logging.
    """
    logger.info(f"🔒 Initiating secure payment processing for booking {booking_id}")

    # Simulate payment gateway selection
    gateways = ['stripe', 'paypal', 'razorpay', 'mock_gateway']
    selected_gateway = random.choice(gateways)
    logger.info(f"Selected payment gateway: {selected_gateway}")

    # Simulate tokenization (PCI compliance)
    payment_token = f"tok_{random.randint(1000000000, 9999999999)}"
    logger.info(f"Payment tokenized: {payment_token[:10]}...")

    # Simulate fraud detection
    fraud_score = random.randint(0, 100)
    if fraud_score > 85:
        logger.warning(f"⚠️ High fraud risk detected for booking {booking_id} (score: {fraud_score})")
        # Simulate additional verification
        time.sleep(1)
        logger.info("Additional verification completed")

    # Simulate encryption/decryption
    encrypted_data = f"enc_{hash(str(amount) + str(booking_id))}"
    logger.info("Payment data encrypted for transmission")

    # Simulate gateway processing
    processing_time = random.uniform(1, 3)
    time.sleep(processing_time)

    # Simulate different outcomes
    outcomes = ['success', 'success', 'success', 'success', 'failed']
    outcome = random.choice(outcomes)

    if outcome == 'success':
        # Simulate secure transaction completion
        transaction_id = f"txn_{random.randint(1000000000, 9999999999)}"
        logger.info(f"✅ Payment of ${amount} for booking {booking_id} processed successfully")
        logger.info(f"Transaction ID: {transaction_id}")
        logger.info(f"Gateway: {selected_gateway}")
        logger.info("🔐 Payment data securely archived")

        # Update payment status in database
        from .models import Payment
        try:
            payment = Payment.objects.get(booking_id=booking_id)
            payment.status = Payment.Status.COMPLETED
            payment.save()
            logger.info(f"Payment status updated to COMPLETED for booking {booking_id}")
        except Payment.DoesNotExist:
            logger.error(f"Payment record not found for booking {booking_id}")

        return {
            'status': 'success',
            'transaction_id': transaction_id,
            'gateway': selected_gateway,
            'amount': amount,
            'booking_id': booking_id
        }
    else:
        logger.error(f"❌ Payment failed for booking {booking_id}")
        # Update payment status to failed
        from .models import Payment
        try:
            payment = Payment.objects.get(booking_id=booking_id)
            payment.status = Payment.Status.FAILED
            payment.save()
            logger.info(f"Payment status updated to FAILED for booking {booking_id}")
        except Payment.DoesNotExist:
            logger.error(f"Payment record not found for booking {booking_id}")

        return {
            'status': 'failed',
            'booking_id': booking_id,
            'reason': 'Payment gateway declined transaction'
        }

@shared_task
def send_booking_email(booking_id, email_type):
    """
    Simulates sending an email (confirmation, reminder, etc.) in the background.
    """
    print(f"Sending {email_type} email for booking {booking_id}...")
    time.sleep(1)
    print("Email sent.")
    return True
