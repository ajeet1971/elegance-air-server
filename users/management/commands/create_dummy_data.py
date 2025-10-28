from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import datetime, timedelta, date
from decimal import Decimal
import random

from users.models import CustomUser
from flights.models import (
    Airport, Class, Flight, Passenger, ConnectionFlight,
    Meal, Insurance, Booking, Payment, Reviews, UserProfile
)
from press.models import PressRelease
from jobs.models import Department, Job, Applicant


class Command(BaseCommand):
    help = 'Creates dummy data for users, flights, press, and jobs apps'

    def add_arguments(self, parser):
        parser.add_argument(
            '--users',
            type=int,
            default=10,
            help='Number of users to create'
        )
        parser.add_argument(
            '--flights',
            type=int,
            default=20,
            help='Number of flights to create'
        )
        parser.add_argument(
            '--press',
            type=int,
            default=15,
            help='Number of press releases to create'
        )
        parser.add_argument(
            '--jobs',
            type=int,
            default=10,
            help='Number of jobs to create'
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting dummy data creation...'))

        # Create users
        users_count = options['users']
        self.create_users(users_count)

        # Create flights data
        flights_count = options['flights']
        self.create_flights_data(flights_count)

        # Create press releases
        press_count = options['press']
        self.create_press_releases(press_count)

        # Create jobs
        jobs_count = options['jobs']
        self.create_jobs(jobs_count)

        self.stdout.write(self.style.SUCCESS('✅ Dummy data creation completed!'))

    def create_users(self, count):
        self.stdout.write('Creating users...')
        
        # Create superuser if not exists
        if not CustomUser.objects.filter(email='admin@example.com').exists():
            CustomUser.objects.create_superuser(
                email='admin@example.com',
                password='admin123',
                first_name='Admin',
                last_name='User'
            )
            self.stdout.write(self.style.SUCCESS('  ✓ Superuser created (admin@example.com / admin123)'))

        # Create regular users
        for i in range(1, count + 1):
            email = f'user{i}@example.com'
            if not CustomUser.objects.filter(email=email).exists():
                user = CustomUser.objects.create_user(
                    email=email,
                    password='password123',
                    first_name=f'User{i}',
                    last_name=f'Test{i}'
                )
                
                # Create user profile
                UserProfile.objects.create(
                    user=user,
                    name=f'{user.first_name} {user.last_name}',
                    phone=random.randint(1000000000, 9999999999),
                    birth_date=date.today() - timedelta(days=random.randint(7300, 18250))
                )
        
        self.stdout.write(self.style.SUCCESS(f'  ✓ Created {count} users with profiles'))

    def create_flights_data(self, flights_count):
        self.stdout.write('Creating flights data...')

        # Create airports
        airports_data = [
            ('JFK', 'John F. Kennedy International Airport', 'New York', 'USA', 40.6413, -73.7781),
            ('LAX', 'Los Angeles International Airport', 'Los Angeles', 'USA', 33.9416, -118.4085),
            ('ORD', 'O\'Hare International Airport', 'Chicago', 'USA', 41.9742, -87.9073),
            ('LHR', 'London Heathrow Airport', 'London', 'UK', 51.4700, -0.4543),
            ('CDG', 'Charles de Gaulle Airport', 'Paris', 'France', 49.0097, 2.5479),
            ('DXB', 'Dubai International Airport', 'Dubai', 'UAE', 25.2532, 55.3657),
            ('NRT', 'Narita International Airport', 'Tokyo', 'Japan', 35.7720, 140.3929),
            ('SIN', 'Singapore Changi Airport', 'Singapore', 'Singapore', 1.3644, 103.9915),
            ('DEL', 'Indira Gandhi International Airport', 'Delhi', 'India', 28.5562, 77.1000),
            ('BOM', 'Chhatrapati Shivaji Maharaj International Airport', 'Mumbai', 'India', 19.0896, 72.8656),
        ]

        airports = []
        for code, name, city, country, lat, lng in airports_data:
            airport, created = Airport.objects.get_or_create(
                code=code,
                defaults={
                    'name': name,
                    'city': city,
                    'country': country,
                    'lat': lat,
                    'lng': lng
                }
            )
            airports.append(airport)
        
        self.stdout.write(self.style.SUCCESS(f'  ✓ Created {len(airports)} airports'))

        # Create flight classes
        classes_data = [
            ('Economy', 'Standard seating with basic amenities'),
            ('Premium Economy', 'Extra legroom and enhanced meal service'),
            ('Business', 'Lie-flat seats and premium dining'),
            ('First Class', 'Private suites with luxury service'),
        ]

        flight_classes = []
        for name, description in classes_data:
            flight_class, created = Class.objects.get_or_create(
                name=name,
                defaults={'description': description}
            )
            flight_classes.append(flight_class)
        
        self.stdout.write(self.style.SUCCESS(f'  ✓ Created {len(flight_classes)} flight classes'))

        # Create meals
        meals_data = [
            ('Vegetarian', 'Fresh vegetarian meal with seasonal vegetables'),
            ('Non-Vegetarian', 'Chicken or beef with sides'),
            ('Vegan', 'Plant-based meal'),
            ('Gluten-Free', 'Gluten-free options'),
            ('Kids Meal', 'Child-friendly meal options'),
        ]

        meals = []
        for name, description in meals_data:
            meal, created = Meal.objects.get_or_create(
                name=name,
                defaults={'description': description}
            )
            meals.append(meal)
        
        self.stdout.write(self.style.SUCCESS(f'  ✓ Created {len(meals)} meal options'))

        # Create insurance plans
        insurance_data = [
            ('Basic Coverage', 'Basic travel insurance covering medical emergencies', 50.00),
            ('Premium Coverage', 'Comprehensive coverage including trip cancellation', 150.00),
            ('Elite Coverage', 'Full coverage with all benefits', 300.00),
        ]

        insurances = []
        for name, coverage, price in insurance_data:
            insurance, created = Insurance.objects.get_or_create(
                name=name,
                defaults={
                    'coverage_details': coverage,
                    'price': Decimal(price)
                }
            )
            insurances.append(insurance)
        
        self.stdout.write(self.style.SUCCESS(f'  ✓ Created {len(insurances)} insurance plans'))

        # Create flights
        for i in range(flights_count):
            departure_airport = random.choice(airports)
            arrival_airport = random.choice([a for a in airports if a != departure_airport])
            
            travel_date = date.today() + timedelta(days=random.randint(1, 90))
            departure_time = timezone.make_aware(
                datetime.combine(travel_date, datetime.min.time()) + 
                timedelta(hours=random.randint(0, 23), minutes=random.choice([0, 15, 30, 45]))
            )
            arrival_time = departure_time + timedelta(hours=random.randint(2, 15))
            
            Flight.objects.create(
                flight_number=f'FL{random.randint(1000, 9999)}',
                departure_airport=departure_airport,
                arrival_airport=arrival_airport,
                travel_date=travel_date,
                departure_time=departure_time,
                arrival_time=arrival_time,
                price=random.randint(5000, 50000),
                available_seats=random.randint(50, 300),
                classes=random.choice(flight_classes)
            )
        
        self.stdout.write(self.style.SUCCESS(f'  ✓ Created {flights_count} flights'))

        # Create passengers
        users = list(CustomUser.objects.all()[:5])
        if users:
            for user in users:
                for j in range(random.randint(1, 3)):
                    Passenger.objects.create(
                        user=user,
                        first_name=f'Passenger{j}',
                        last_name=f'Test{j}',
                        phone_number=f'+1{random.randint(1000000000, 9999999999)}',
                        age=random.randint(1, 80),
                        gender=random.choice(['Male', 'Female']),
                        passenger_type=random.choice(['adult', 'child', 'infant'])
                    )
            
            self.stdout.write(self.style.SUCCESS(f'  ✓ Created passengers'))

        # Create reviews
        for i in range(10):
            Reviews.objects.create(
                passenger_name=f'Reviewer {i+1}',
                city=random.choice(['New York', 'London', 'Paris', 'Tokyo', 'Dubai']),
                rating=random.randint(3, 5),
                review_text=f'Great experience flying with this airline. {"Excellent service!" if random.random() > 0.5 else "Good value for money."}'
            )
        
        self.stdout.write(self.style.SUCCESS(f'  ✓ Created 10 reviews'))

    def create_press_releases(self, count):
        self.stdout.write('Creating press releases...')

        categories = ['Company News', 'Product Launch', 'Partnership', 'Award', 'Event']
        
        for i in range(1, count + 1):
            PressRelease.objects.create(
                title=f'Press Release {i}: {random.choice(["New Route Announcement", "Service Enhancement", "Partnership News", "Award Recognition", "Sustainability Initiative"])}',
                content=f'This is the content of press release {i}. ' * 20,
                publication_date=date.today() - timedelta(days=random.randint(0, 365)),
                author=f'Author {random.randint(1, 5)}',
                category=random.choice(categories),
                tags=', '.join(random.sample(['aviation', 'travel', 'news', 'announcement', 'update'], k=3)),
                featured=random.choice([True, False])
            )
        
        self.stdout.write(self.style.SUCCESS(f'  ✓ Created {count} press releases'))

    def create_jobs(self, count):
        self.stdout.write('Creating jobs...')

        # Create departments
        departments_data = [
            'Engineering', 'Operations', 'Customer Service', 
            'Marketing', 'Finance', 'Human Resources', 'IT'
        ]

        departments = []
        for dept_name in departments_data:
            dept, created = Department.objects.get_or_create(name=dept_name)
            departments.append(dept)
        
        self.stdout.write(self.style.SUCCESS(f'  ✓ Created {len(departments)} departments'))

        # Create jobs
        job_types = ['Full-time', 'Part-time', 'Contract', 'Internship']
        locations = ['New York', 'Los Angeles', 'Chicago', 'London', 'Dubai', 'Singapore']
        
        for i in range(1, count + 1):
            Job.objects.create(
                title=f'{random.choice(["Senior", "Junior", "Lead"])} {random.choice(["Engineer", "Analyst", "Manager", "Specialist", "Coordinator"])}',
                department=random.choice(departments),
                description=f'Job description for position {i}. ' * 10,
                requirements=f'Requirements: Bachelor\'s degree, {random.randint(2, 10)} years experience, relevant skills.',
                location=random.choice(locations),
                salary=f'${random.randint(50, 200)}K - ${random.randint(200, 300)}K',
                start_date=date.today() + timedelta(days=random.randint(30, 90)),
                type=random.choice(job_types)
            )
        
        self.stdout.write(self.style.SUCCESS(f'  ✓ Created {count} jobs'))