import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'urbanbridge.settings')
django.setup()

from accounts.models import User, ArtisanProfile
from services.models import Category, Service

# Create categories
CATEGORIES = [
    {
        'name': 'Home Services',
        'description': 'Essential home maintenance and repair services',
        'icon': 'fas fa-home',
        'color': '#3b82f6',
    },
    {
        'name': 'Appliance & Repair',
        'description': 'Fix and maintain household appliances',
        'icon': 'fas fa-tools',
        'color': '#10b981',
    },
    {
        'name': 'Beauty & Wellness',
        'description': 'Personal care and beauty services',
        'icon': 'fas fa-spa',
        'color': '#f59e0b',
    },
    {
        'name': 'Education',
        'description': 'Tutoring and educational services',
        'icon': 'fas fa-graduation-cap',
        'color': '#8b5cf6',
    },
    {
        'name': 'Career Services',
        'description': 'Professional development and career guidance',
        'icon': 'fas fa-briefcase',
        'color': '#ef4444',
    },
]

for cat_data in CATEGORIES:
    Category.objects.get_or_create(
        name=cat_data['name'],
        defaults={
            'description': cat_data['description'],
            'icon': cat_data['icon'],
            'color': cat_data['color'],
        }
    )

ARTISANS = [
    {
        'username': 'aarav',
        'email': 'aarav@example.com',
        'name': 'Aarav the Math Tutor',
        'role': User.Role.ARTISAN,
        'is_verified': True,
        'base_rate': 35.00,
        'location_coords': '40.730610,-73.935242',
        'location_address': '111 Math St, New York, NY',
        'profile_picture_url': 'https://images.unsplash.com/photo-1544005313-94ddf0286df2?auto=format&fit=crop&w=400&q=80',
        'service': {
            'category': 'Education',
            'name': 'Math Mastery Sessions',
            'description': 'One-on-one math tutoring for high school and college students.',
            'price': 45.00,
        }
    },
    {
        'username': 'sita',
        'email': 'sita@example.com',
        'name': 'Sita the Professional Electrician',
        'role': User.Role.ARTISAN,
        'is_verified': True,
        'base_rate': 55.00,
        'location_coords': '40.741895,-73.989308',
        'location_address': '222 Electric Ave, New York, NY',
        'profile_picture_url': 'https://images.unsplash.com/photo-1524504388940-b1c1722653e1?auto=format&fit=crop&w=400&q=80',
        'service': {
            'category': 'Home Services',
            'name': 'Residential Electrical Repairs',
            'description': 'Safe wiring, troubleshooting, and lighting upgrades for home electrical systems.',
            'price': 70.00,
        }
    },
    {
        'username': 'neha',
        'email': 'neha@example.com',
        'name': 'Neha the Coding Coach',
        'role': User.Role.ARTISAN,
        'is_verified': True,
        'base_rate': 40.00,
        'location_coords': '40.758896,-73.985130',
        'location_address': '333 Code Ln, New York, NY',
        'profile_picture_url': 'https://images.unsplash.com/photo-1500648767791-00dcc994a43e?auto=format&fit=crop&w=400&q=80',
        'service': {
            'category': 'Education',
            'name': 'Beginner Coding Bootcamp',
            'description': 'Interactive coding lessons in Python, JavaScript, and web development.',
            'price': 55.00,
        }
    },
    {
        'username': 'vikram',
        'email': 'vikram@example.com',
        'name': 'Vikram the Plumbing Specialist',
        'role': User.Role.ARTISAN,
        'is_verified': True,
        'base_rate': 45.00,
        'location_coords': '40.712776,-74.005974',
        'location_address': '444 Pipe Rd, New York, NY',
        'profile_picture_url': 'https://images.unsplash.com/photo-1523413651479-597eb2da0ad6?auto=format&fit=crop&w=400&q=80',
        'service': {
            'category': 'Home Services',
            'name': 'Emergency Plumbing Service',
            'description': 'Rapid response for leaks, clogs, and fixture repairs around the home.',
            'price': 65.00,
        }
    },
    {
        'username': 'ria',
        'email': 'ria@example.com',
        'name': 'Ria the Fitness Trainer',
        'role': User.Role.ARTISAN,
        'is_verified': True,
        'base_rate': 50.00,
        'location_coords': '40.730610,-73.935242',
        'location_address': '123 Fitness St, New York, NY',
        'profile_picture_url': 'https://images.unsplash.com/photo-1504461922568-7d3c8bfc0d57?auto=format&fit=crop&w=400&q=80',
        'service': {
            'category': 'Beauty & Wellness',
            'name': 'Personal Fitness Training',
            'description': 'Custom home training sessions for strength, cardio, and wellness.',
            'price': 60.00,
        }
    },
    {
        'username': 'kiran',
        'email': 'kiran@example.com',
        'name': 'Kiran the House Cleaner',
        'role': User.Role.ARTISAN,
        'is_verified': True,
        'base_rate': 25.00,
        'location_coords': '40.750508,-73.993439',
        'location_address': '456 Clean Ave, New York, NY',
        'profile_picture_url': 'https://images.unsplash.com/photo-1551836022-d5d88e9218df?auto=format&fit=crop&w=400&q=80',
        'service': {
            'category': 'Home Services',
            'name': 'Deep House Cleaning',
            'description': 'Thorough cleaning of homes including dusting, vacuuming, and sanitizing.',
            'price': 80.00,
        }
    },
    {
        'username': 'arjun',
        'email': 'arjun@example.com',
        'name': 'Arjun the Gardener',
        'role': User.Role.ARTISAN,
        'is_verified': True,
        'base_rate': 30.00,
        'location_coords': '40.761432,-73.977622',
        'location_address': '789 Garden Ln, New York, NY',
        'profile_picture_url': 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?auto=format&fit=crop&w=400&q=80',
        'service': {
            'category': 'Gardening',
            'name': 'Garden Maintenance',
            'description': 'Lawn mowing, planting, and garden upkeep services.',
            'price': 50.00,
        }
    },
    {
        'username': 'priya',
        'email': 'priya@example.com',
        'name': 'Priya the Painter',
        'role': User.Role.ARTISAN,
        'is_verified': True,
        'base_rate': 40.00,
        'location_coords': '40.728157,-74.077642',
        'location_address': '101 Paint Rd, New York, NY',
        'profile_picture_url': 'https://images.unsplash.com/photo-1494790108377-be9c29b29330?auto=format&fit=crop&w=400&q=80',
        'service': {
            'category': 'Painting',
            'name': 'Interior Painting',
            'description': 'Professional painting services for walls, ceilings, and trim.',
            'price': 100.00,
        }
    },
    {
        'username': 'rohan',
        'email': 'rohan@example.com',
        'name': 'Rohan the Carpenter',
        'role': User.Role.ARTISAN,
        'is_verified': True,
        'base_rate': 45.00,
        'location_coords': '40.783060,-73.971249',
        'location_address': '202 Wood St, New York, NY',
        'profile_picture_url': 'https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?auto=format&fit=crop&w=400&q=80',
        'service': {
            'category': 'Carpentry',
            'name': 'Furniture Repair',
            'description': 'Repair and restoration of wooden furniture and fixtures.',
            'price': 75.00,
        }
    },
    {
        'username': 'ananya',
        'email': 'ananya@example.com',
        'name': 'Ananya the Photographer',
        'role': User.Role.ARTISAN,
        'is_verified': True,
        'base_rate': 60.00,
        'location_coords': '40.750549,-73.993324',
        'location_address': '303 Photo Blvd, New York, NY',
        'profile_picture_url': 'https://images.unsplash.com/photo-1438761681033-6461ffad8d80?auto=format&fit=crop&w=400&q=80',
        'service': {
            'category': 'Photography',
            'name': 'Event Photography',
            'description': 'Professional photography for weddings, parties, and corporate events.',
            'price': 200.00,
        }
    },
    {
        'username': 'dev',
        'email': 'dev@example.com',
        'name': 'Dev the Caterer',
        'role': User.Role.ARTISAN,
        'is_verified': True,
        'base_rate': 70.00,
        'location_coords': '40.758896,-73.985130',
        'location_address': '404 Food Ct, New York, NY',
        'profile_picture_url': 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?auto=format&fit=crop&w=400&q=80',
        'service': {
            'category': 'Catering',
            'name': 'Party Catering',
            'description': 'Delicious catering services for parties and events.',
            'price': 150.00,
        }
    },
    {
        'username': 'jobguru',
        'email': 'jobguru@example.com',
        'name': 'JobGuru the Career Coach',
        'role': User.Role.ARTISAN,
        'is_verified': True,
        'base_rate': 50.00,
        'location_coords': '40.712776,-74.005974',
        'location_address': '505 Career Ln, New York, NY',
        'profile_picture_url': 'https://images.unsplash.com/photo-1560250097-0b93528c311a?auto=format&fit=crop&w=400&q=80',
        'service': {
            'category': 'Career Services',
            'name': 'Job Referral Service',
            'description': 'Help with job applications, referrals, and career networking.',
            'price': 100.00,
        }
    },
    {
        'username': 'mockmaster',
        'email': 'mockmaster@example.com',
        'name': 'MockMaster the Interview Coach',
        'role': User.Role.ARTISAN,
        'is_verified': True,
        'base_rate': 40.00,
        'location_coords': '40.730610,-73.935242',
        'location_address': '606 Interview Ave, New York, NY',
        'profile_picture_url': 'https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?auto=format&fit=crop&w=400&q=80',
        'service': {
            'category': 'Career Services',
            'name': 'Mock Interview Sessions',
            'description': 'Practice interviews with feedback for job seekers.',
            'price': 80.00,
        }
    },
    {
        'username': 'resumewiz',
        'email': 'resumewiz@example.com',
        'name': 'ResumeWiz the Resume Expert',
        'role': User.Role.ARTISAN,
        'is_verified': True,
        'base_rate': 30.00,
        'location_coords': '40.741895,-73.989308',
        'location_address': '707 Resume Rd, New York, NY',
        'profile_picture_url': 'https://images.unsplash.com/photo-1580489944761-15a19d654956?auto=format&fit=crop&w=400&q=80',
        'service': {
            'category': 'Career Services',
            'name': 'Resume Review and Editing',
            'description': 'Professional resume review, editing, and optimization.',
            'price': 50.00,
        }
    },
    {
        'username': 'actech',
        'email': 'actech@example.com',
        'name': 'AC Tech the AC Specialist',
        'role': User.Role.ARTISAN,
        'is_verified': True,
        'base_rate': 60.00,
        'location_coords': '40.750549,-73.993324',
        'location_address': '808 AC St, New York, NY',
        'profile_picture_url': 'https://images.unsplash.com/photo-1621905251189-08b45d6a269e?auto=format&fit=crop&w=400&q=80',
        'service': {
            'category': 'AC Technician',
            'name': 'AC Repair and Installation',
            'description': 'Professional AC servicing, repair, and installation.',
            'price': 120.00,
        }
    },
    {
        'username': 'webdev',
        'email': 'webdev@example.com',
        'name': 'WebDev the Web Developer',
        'role': User.Role.ARTISAN,
        'is_verified': True,
        'base_rate': 80.00,
        'location_coords': '40.758896,-73.985130',
        'location_address': '909 Web Ln, New York, NY',
        'profile_picture_url': 'https://images.unsplash.com/photo-1535713875002-d1d0cf377fde?auto=format&fit=crop&w=400&q=80',
        'service': {
            'category': 'Web Developer',
            'name': 'Website Development',
            'description': 'Build responsive websites with frontend and backend.',
            'price': 200.00,
        }
    },
    {
        'username': 'yogainstructor',
        'email': 'yogainstructor@example.com',
        'name': 'Yoga Guru the Yoga Instructor',
        'role': User.Role.ARTISAN,
        'is_verified': True,
        'base_rate': 50.00,
        'location_coords': '40.730610,-73.935242',
        'location_address': '1010 Yoga Ave, New York, NY',
        'profile_picture_url': 'https://images.unsplash.com/photo-1544367567-0f2fcb009e0b?auto=format&fit=crop&w=400&q=80',
        'service': {
            'category': 'Yoga Instructor',
            'name': 'Yoga Sessions',
            'description': 'Online and offline yoga sessions for wellness.',
            'price': 60.00,
        }
    },
    {
        'username': 'driverondemand',
        'email': 'driverondemand@example.com',
        'name': 'DriveSafe the Driver',
        'role': User.Role.ARTISAN,
        'is_verified': True,
        'base_rate': 40.00,
        'location_coords': '40.712776,-74.005974',
        'location_address': '1111 Drive Rd, New York, NY',
        'profile_picture_url': 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?auto=format&fit=crop&w=400&q=80',
        'service': {
            'category': 'Driver on Demand',
            'name': 'Temporary Driving Service',
            'description': 'Reliable temporary drivers for local trips.',
            'price': 50.00,
        }
    },
]

CATEGORY_INFO = {
    'Home Services': 'General home maintenance and repair services.',
    'Electrician': 'Wiring, switch repairs, appliance installation, power issues.',
    'Plumber': 'Pipe leaks, tap fixing, drainage issues, bathroom fittings.',
    'Carpenter': 'Furniture repair, woodwork, custom shelves, doors.',
    'Cleaning': 'Professional cleaning services for homes and offices.',
    'Appliance Repair': 'Repair of household appliances like AC, fridge, washing machine.',
    'Beauty & Wellness': 'Salon, spa, makeup, and wellness services.',
    'Salon': 'Hair cutting, styling, and beauty treatments.',
    'Spa': 'Massage and relaxation services.',
    'Makeup Artist': 'Event and bridal makeup services.',
    'Education': 'Tutoring and educational support services.',
    'Tutor': 'Educational support and tutoring services.',
    'Coding Mentor': 'DSA, Web Dev, Python, interview prep.',
    'Language Tutor': 'Spoken English, Hindi, regional languages.',
    'Career Services': 'Resume review, mock interviews, job referrals.',
    'Resume Reviewer': 'Improve resume for ATS and recruiter visibility.',
    'Mock Interview Expert': 'Conduct technical/HR mock interviews.',
    'Job Referral Provider': 'Refer candidates to companies/startups.',
    'Fitness Trainer': 'Home workouts, weight loss plans.',
    'Yoga Instructor': 'Online/offline yoga sessions.',
    'Photographer': 'Events, portfolios, photoshoots.',
    'Web Developer': 'Build websites (frontend/backend).',
    'Painter': 'Interior/exterior wall painting and touch-ups.',
    'Gardening': 'Landscaping and garden maintenance services.',
    'Catering': 'Food catering and event services.',
    'Driver on Demand': 'Temporary drivers.',
}


def seed():
    categories = {}
    for name, description in CATEGORY_INFO.items():
        categories[name], _ = Category.objects.get_or_create(name=name, description=description)

    for artisan_data in ARTISANS:
        user, created = User.objects.get_or_create(
            username=artisan_data['username'],
            defaults={
                'email': artisan_data['email'],
                'role': artisan_data['role'],
                'is_verified': artisan_data['is_verified'],
                'is_active': True,
            }
        )
        if created:
            user.set_password('Welcome123!')
            user.save()

        profile, _ = ArtisanProfile.objects.get_or_create(
            user=user,
            defaults={
                'is_verified': artisan_data['is_verified'],
                'base_rate': artisan_data['base_rate'],
                'location_coords': artisan_data['location_coords'],
                'location_address': artisan_data.get('location_address', ''),
                'profile_picture_url': artisan_data['profile_picture_url'],
            }
        )
        profile.base_rate = artisan_data['base_rate']
        profile.location_coords = artisan_data['location_coords']
        profile.location_address = artisan_data.get('location_address', '')
        profile.profile_picture_url = artisan_data['profile_picture_url']
        profile.is_verified = artisan_data['is_verified']
        profile.save()

        service_info = artisan_data['service']
        category = categories.get(service_info['category'])
        Service.objects.get_or_create(
            artisan=profile,
            category=category,
            name=service_info['name'],
            defaults={
                'description': service_info['description'],
                'price': service_info['price'],
                'is_active': True,
            }
        )

    user, created = User.objects.get_or_create(username='community_user', defaults={
        'email': 'community@example.com',
        'role': User.Role.USER,
        'is_active': True,
        'is_verified': True,
    })
    if created:
        user.set_password('password123')
        user.save()

    print('Database seeded successfully with artisan profiles and services.')

if __name__ == '__main__':
    seed()
