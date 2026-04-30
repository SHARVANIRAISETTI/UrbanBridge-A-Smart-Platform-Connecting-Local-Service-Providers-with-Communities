# UrbanBridge: A Smart Platform Connecting Local Service Providers with Communities

## Presentation Pitch for Evaluators

**Vision:** UrbanBridge is a cutting-edge marketplace platform that bridges the gap between skilled local artisans and community members seeking reliable services. Built as a "Marketplace Titan," it combines real-time technology, secure authentication, and business-ready features to create a seamless, trustworthy ecosystem for on-demand services.

## Technical Excellence & Innovation

### 1. Real-Time Communication & Tracking
- **WebSocket Architecture:** Implemented Django Channels with ASGI for instant messaging and live location updates. Artisans broadcast geolocation data via `navigator.geolocation.watchPosition`, updating user dashboards in real-time without page refreshes.
- **Live Artisan Tracking:** Users see moving map pins for active jobs, with status indicators (green for "On Job"). WebSocket consumers handle `LOCATION_UPDATE` events, storing coordinates in the `Tracking` model for audit trails.
- **Unified Consumer:** Single `UrbanBridgeConsumer` manages chat, notifications, and location broadcasts, ensuring scalable real-time interactions.

### 2. Glassmorphism UI & Modern Design
- **Portfolio Gallery:** Modal-based image galleries with `backdrop-filter: blur(12px)` and semi-transparent backgrounds, displaying artisan work without navigation. CSS-driven animations enhance user engagement.
- **Interactive Maps:** Google Maps JS API integration with custom markers, search, and geolocation. Glassmorphism overlays for search and legends maintain aesthetic consistency.
- **Responsive Layout:** Grid-based dashboards with hover effects, ensuring mobile-first usability across devices.

### 3. Dynamic Pricing & Business Logic
- **Uber-Style Pricing:** Distance-based fees (`distance_km * 0.75`) plus 15% platform commission. `calculate_total()` method ensures fair, algorithmic pricing.
- **Flexible Payment Options:** Users can choose between prepayment (immediate processing) or postpayment (after service completion). Payment timing affects booking workflow and security measures.
- **Refund & Cancellation Workflow:** Time-sensitive penalties (20% within 1 hour) with admin approval queues. `process_cancellation()` and `Refund` model handle disputes securely.
- **Revenue Dashboards:** Artisan earnings charts (Chart.js integration) and admin refund management, providing business intelligence for scaling.

### 4. Review System & Portfolio Management
- **Comprehensive Reviews:** Users can submit detailed reviews with ratings (1-5 stars) and text feedback after service completion. Multiple images can be uploaded to support reviews.
- **Portfolio Enhancement:** Artisans can upload multiple portfolio images to showcase their work. Users can delete individual images for easy portfolio management.
- **Image Gallery:** Modal-based galleries display review and portfolio images with smooth transitions and responsive design.
- **Trust Building:** Verified reviews and professional portfolios increase user confidence and platform credibility.

## Technical Stack & Best Practices
- **Backend:** Django 6.0.4, PostgreSQL (via SQLite for dev), Celery for async tasks.
- **Real-Time:** Channels + Daphne ASGI server for WebSockets.
- **Frontend:** Vanilla JS with Google Maps API, CSS glassmorphism effects.
- **Security:** OTP via `generate_otp()`, role-based access control, mock secure payment processing with fraud detection and encryption simulation.
- **Deployment Ready:** Migrations applied, static files collected, environment variables configured.

## Key Achievements
- **Trust Building:** Verified artisans, portfolio galleries, comprehensive review system with images, and real-time tracking reduce friction.
- **Marketplace Viability:** Dynamic pricing, flexible payment options (pre/post payment), and secure transaction processing simulate a production business model.
- **User Experience:** Seamless interactions with no reloads, multi-language accessibility, and intuitive portfolio/review management.
- **Scalability:** WebSocket architecture supports concurrent users; modular design allows feature expansion.

UrbanBridge demonstrates advanced full-stack development, from WebSocket real-time features to business logic implementation. It's not just a prototype—it's a launch-ready platform poised to revolutionize local service economies.

## Installation & Setup

1. **Clone the Repository:**
   ```bash
   git clone <repository-url>
   cd urbanbridge
   ```

2. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run Migrations:**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

4. **Collect Static Files:**
   ```bash
   python manage.py collectstatic
   ```

5. **Set Environment Variables:**
   - Add `GOOGLE_MAPS_API_KEY` to your environment or `settings.py`.
   - Configure database settings if using PostgreSQL.

6. **Run the Server:**
   ```bash
   python manage.py runserver
   ```

   For WebSocket support:
   ```bash
   daphne urbanbridge.asgi:application
   ```

## Usage
- Register as a user or artisan.
- Verify account via OTP.
- Browse services on the interactive map.
- Book services and choose payment timing (prepayment for immediate processing or postpayment for after service).
- Open chat directly from every booking to message the artisan or customer.
- Track artisans in real-time and manage rides or service requests.
- Submit detailed reviews with ratings and images after service completion.
- Artisans can manage their portfolio by adding and deleting images.
- Admins can verify artisans and manage refunds.

## Troubleshooting
- **WebSocket Issues:** Ensure Daphne is running and ASGI configuration is correct.
- **Map Not Loading:** Verify Google Maps API key is set and valid.
- **Language Not Switching:** Check PO files are compiled (`python manage.py compilemessages`).
- **Migrations Errors:** Run `python manage.py makemigrations` and migrate again.

## Next Steps
- Deploy to production with monitoring.
- Expand to more languages.
- Integrate payment gateways for full monetization.

For questions or contributions, please contact the development team.