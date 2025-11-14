"""
Database initialization script
Run with: python manage.py shell < init_data.py
"""

from django.contrib.auth import get_user_model
from apps.sla.models import SLAPolicy
from apps.shifts.models import ShiftTemplate, AgentAvailability
from apps.knowledge.models import KnowledgeBase

User = get_user_model()

print("=" * 50)
print("Initializing IT Support System Database")
print("=" * 50)

# Create test users if they don't exist
print("\n1. Creating test users...")

users_data = [
    {
        'username': 'admin',
        'email': 'admin@itss.com',
        'password': 'admin123',
        'role': 'ADMIN',
        'location': 'CTP',
        'first_name': 'System',
        'last_name': 'Admin',
        'department': 'IT',
        'employee_id': 'EMP001',
        'is_superuser': True,
        'is_staff': True
    },
    {
        'username': 'manager_ctp',
        'email': 'manager.ctp@itss.com',
        'password': 'manager123',
        'role': 'MANAGER',
        'location': 'CTP',
        'first_name': 'John',
        'last_name': 'Manager',
        'department': 'IT Support',
        'employee_id': 'EMP002'
    },
    {
        'username': 'manager_mohali',
        'email': 'manager.mohali@itss.com',
        'password': 'manager123',
        'role': 'MANAGER',
        'location': 'MOHALI',
        'first_name': 'Sarah',
        'last_name': 'Manager',
        'department': 'IT Support',
        'employee_id': 'EMP003'
    },
    {
        'username': 'agent_ctp_1',
        'email': 'agent1.ctp@itss.com',
        'password': 'agent123',
        'role': 'AGENT',
        'location': 'CTP',
        'first_name': 'Mike',
        'last_name': 'Agent',
        'department': 'IT Support',
        'employee_id': 'EMP004'
    },
    {
        'username': 'agent_ctp_2',
        'email': 'agent2.ctp@itss.com',
        'password': 'agent123',
        'role': 'AGENT',
        'location': 'CTP',
        'first_name': 'Lisa',
        'last_name': 'Agent',
        'department': 'IT Support',
        'employee_id': 'EMP005'
    },
    {
        'username': 'agent_mohali_1',
        'email': 'agent1.mohali@itss.com',
        'password': 'agent123',
        'role': 'AGENT',
        'location': 'MOHALI',
        'first_name': 'Raj',
        'last_name': 'Agent',
        'department': 'IT Support',
        'employee_id': 'EMP006'
    },
    {
        'username': 'user_ctp',
        'email': 'user.ctp@itss.com',
        'password': 'user123',
        'role': 'END_USER',
        'location': 'CTP',
        'first_name': 'Alice',
        'last_name': 'User',
        'department': 'Finance',
        'employee_id': 'EMP007'
    },
    {
        'username': 'user_mohali',
        'email': 'user.mohali@itss.com',
        'password': 'user123',
        'role': 'END_USER',
        'location': 'MOHALI',
        'first_name': 'Bob',
        'last_name': 'User',
        'department': 'HR',
        'employee_id': 'EMP008'
    }
]

created_users = {}
for user_data in users_data:
    username = user_data['username']
    if not User.objects.filter(username=username).exists():
        password = user_data.pop('password')
        user = User.objects.create(**user_data)
        user.set_password(password)
        user.save()
        created_users[username] = user
        print(f"   ✓ Created user: {username} ({user.role})")
    else:
        created_users[username] = User.objects.get(username=username)
        print(f"   - User already exists: {username}")

# Create SLA Policies
print("\n2. Creating SLA policies...")

sla_policies = [
    {
        'name': 'Critical Priority - All Locations',
        'location': 'ALL',
        'priority_level': 'CRITICAL',
        'response_time_minutes': 15,
        'resolution_time_minutes': 120,  # 2 hours
        'business_hours_only': False,
        'description': 'Critical issues requiring immediate attention'
    },
    {
        'name': 'High Priority - All Locations',
        'location': 'ALL',
        'priority_level': 'HIGH',
        'response_time_minutes': 30,
        'resolution_time_minutes': 240,  # 4 hours
        'business_hours_only': True,
        'description': 'High priority issues affecting productivity'
    },
    {
        'name': 'Medium Priority - All Locations',
        'location': 'ALL',
        'priority_level': 'MEDIUM',
        'response_time_minutes': 120,
        'resolution_time_minutes': 480,  # 8 hours
        'business_hours_only': True,
        'description': 'Medium priority issues'
    },
    {
        'name': 'Low Priority - All Locations',
        'location': 'ALL',
        'priority_level': 'LOW',
        'response_time_minutes': 240,
        'resolution_time_minutes': 1440,  # 24 hours
        'business_hours_only': True,
        'description': 'Low priority issues and requests'
    }
]

for policy_data in sla_policies:
    if not SLAPolicy.objects.filter(
        location=policy_data['location'],
        priority_level=policy_data['priority_level']
    ).exists():
        SLAPolicy.objects.create(**policy_data)
        print(f"   ✓ Created SLA: {policy_data['name']}")
    else:
        print(f"   - SLA already exists: {policy_data['name']}")

# Create Shift Templates
print("\n3. Creating shift templates...")

shift_templates = [
    {
        'name': 'Morning Shift',
        'shift_start_time': '09:00:00',
        'shift_end_time': '17:00:00',
        'location': 'CTP',
        'description': 'Standard morning shift'
    },
    {
        'name': 'Evening Shift',
        'shift_start_time': '13:00:00',
        'shift_end_time': '21:00:00',
        'location': 'CTP',
        'description': 'Evening shift for extended support'
    },
    {
        'name': 'Morning Shift',
        'shift_start_time': '09:00:00',
        'shift_end_time': '17:00:00',
        'location': 'MOHALI',
        'description': 'Standard morning shift'
    }
]

for template_data in shift_templates:
    if not ShiftTemplate.objects.filter(
        name=template_data['name'],
        location=template_data['location']
    ).exists():
        ShiftTemplate.objects.create(**template_data)
        print(f"   ✓ Created shift template: {template_data['name']} - {template_data['location']}")
    else:
        print(f"   - Shift template already exists: {template_data['name']} - {template_data['location']}")

# Create Agent Availability records
print("\n4. Creating agent availability records...")

agents = User.objects.filter(role='AGENT')
for agent in agents:
    if not AgentAvailability.objects.filter(agent=agent).exists():
        AgentAvailability.objects.create(
            agent=agent,
            status='OFFLINE',
            current_workload=0,
            max_workload=10
        )
        print(f"   ✓ Created availability for: {agent.username}")
    else:
        print(f"   - Availability already exists for: {agent.username}")

# Create sample Knowledge Base articles
print("\n5. Creating knowledge base articles...")

kb_articles = [
    {
        'title': 'How to Reset Your Password',
        'slug': 'how-to-reset-password',
        'category': 'ACCESS',
        'content': '''**Password Reset Guide**

If you've forgotten your password, follow these steps:

1. Go to the login page
2. Click on "Forgot Password?"
3. Enter your email address
4. Check your email for reset instructions
5. Click the reset link (valid for 24 hours)
6. Create a new strong password

**Password Requirements:**
- Minimum 8 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one number
- At least one special character

If you don't receive the email, check your spam folder or contact IT support.''',
        'tags': ['password', 'reset', 'login', 'access'],
        'is_published': True,
        'is_featured': True
    },
    {
        'title': 'WiFi Connection Issues',
        'slug': 'wifi-connection-issues',
        'category': 'NETWORK',
        'content': '''**WiFi Troubleshooting**

If you're experiencing WiFi connectivity issues:

**Quick Fixes:**
1. Turn WiFi off and on again
2. Restart your device
3. Forget the network and reconnect
4. Check if others are experiencing issues

**Network Name:** CorpWiFi
**Password:** Available from IT Support

**Advanced Troubleshooting:**
1. Update network drivers
2. Check IP configuration
3. Flush DNS cache
4. Run network diagnostics

If issues persist, contact IT support with:
- Your location (CTP/MOHALI)
- Device type
- Error messages received''',
        'tags': ['wifi', 'network', 'connectivity', 'internet'],
        'is_published': True,
        'is_featured': True
    },
    {
        'title': 'How to Install Software',
        'slug': 'software-installation',
        'category': 'SOFTWARE',
        'content': '''**Software Installation Guide**

To install approved software on your work computer:

**For End Users:**
1. Submit a software request ticket
2. Specify the software name and purpose
3. Wait for approval from your manager
4. IT will install the software remotely

**Approved Software List:**
- Microsoft Office Suite
- Chrome/Firefox/Edge browsers
- Adobe Acrobat Reader
- 7-Zip
- VLC Media Player

**For Developers:**
Additional software may be installed with manager approval.

**Security Note:** 
Do not install unauthorized software. It may violate company policy and create security risks.''',
        'tags': ['software', 'installation', 'applications'],
        'is_published': True
    },
    {
        'title': 'Outlook Email Configuration',
        'slug': 'outlook-email-setup',
        'category': 'EMAIL',
        'content': '''**Outlook Email Setup**

**Automatic Configuration:**
1. Open Outlook
2. Enter your email address
3. Enter your network password
4. Outlook will auto-configure

**Manual Configuration:**
- Email: firstname.lastname@company.com
- Incoming Server: mail.company.com
- Outgoing Server: smtp.company.com
- Port: 587 (TLS)
- Authentication: Required

**Common Issues:**
- Password incorrect: Reset via IT portal
- Cannot send emails: Check SMTP settings
- Not receiving emails: Check spam folder

**Mobile Setup:**
iOS/Android supports Exchange ActiveSync for automatic configuration.''',
        'tags': ['email', 'outlook', 'configuration', 'setup'],
        'is_published': True
    },
    {
        'title': 'Printer Not Working',
        'slug': 'printer-troubleshooting',
        'category': 'HARDWARE',
        'content': '''**Printer Troubleshooting**

**Before Calling IT:**
1. Check if printer is on
2. Check for paper jams
3. Verify paper tray has paper
4. Check toner/ink levels
5. Restart the printer

**Common Issues:**

**Printer Offline:**
- Check network connection
- Restart print spooler service
- Remove and re-add printer

**Print Job Stuck:**
1. Open Devices and Printers
2. Right-click printer
3. See what's printing
4. Cancel all documents
5. Restart print spooler

**Location-Specific Printers:**
- CTP: Main Office Printer (Room 101)
- MOHALI: Office Printer (Room 201)

For hardware issues, create a ticket with printer name and error codes.''',
        'tags': ['printer', 'printing', 'hardware'],
        'is_published': True,
        'is_featured': True
    }
]

for article_data in kb_articles:
    if not KnowledgeBase.objects.filter(slug=article_data['slug']).exists():
        article_data['created_by'] = created_users.get('admin')
        article_data['updated_by'] = created_users.get('admin')
        KnowledgeBase.objects.create(**article_data)
        print(f"   ✓ Created KB article: {article_data['title']}")
    else:
        print(f"   - KB article already exists: {article_data['title']}")

print("\n" + "=" * 50)
print("Database initialization complete!")
print("=" * 50)
print("\n📝 Test User Credentials:")
print("-" * 50)
print("Admin:           admin / admin123")
print("Manager (CTP):   manager_ctp / manager123")
print("Manager (MOH):   manager_mohali / manager123")
print("Agent (CTP):     agent_ctp_1 / agent123")
print("Agent (MOH):     agent_mohali_1 / agent123")
print("User (CTP):      user_ctp / user123")
print("User (MOH):      user_mohali / user123")
print("-" * 50)
print("\n✅ You can now:")
print("   1. Login to admin panel: http://localhost:8000/admin")
print("   2. Access API docs: http://localhost:8000/api/docs/")
print("   3. Create tickets via API")
print("   4. Test AI classification")
print("\n")
