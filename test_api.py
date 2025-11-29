import requests
import json
from datetime import datetime, timedelta

# Test data
test_tasks = [
    {
        "id": 1,
        "title": "Fix critical login bug",
        "due_date": (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d'),
        "estimated_hours": 2,
        "importance": 9,
        "dependencies": []
    },
    {
        "id": 2,
        "title": "Update user documentation",
        "due_date": (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d'),
        "estimated_hours": 4,
        "importance": 6,
        "dependencies": []
    },
    {
        "id": 3,
        "title": "Implement new feature",
        "due_date": (datetime.now() + timedelta(days=3)).strftime('%Y-%m-%d'),
        "estimated_hours": 8,
        "importance": 8,
        "dependencies": [1]
    },
    {
        "id": 4,
        "title": "Code review and testing",
        "due_date": (datetime.now() + timedelta(days=5)).strftime('%Y-%m-%d'),
        "estimated_hours": 3,
        "importance": 7,
        "dependencies": [3]
    },
    {
        "id": 5,
        "title": "Quick UI fix",
        "due_date": (datetime.now() + timedelta(days=2)).strftime('%Y-%m-%d'),
        "estimated_hours": 1,
        "importance": 5,
        "dependencies": []
    }
]

print("Testing Smart Task Analyzer API...")
print("=" * 50)

# Test analyze endpoint
try:
    print("\n1. Testing /api/tasks/analyze/")
    response = requests.post('http://localhost:8000/api/tasks/analyze/', 
                           json={'tasks': test_tasks, 'strategy': 'smart_balance'})
    
    if response.status_code == 200:
        result = response.json()
        print("✅ Analyze API working!")
        print(f"Total tasks analyzed: {result['data']['total_tasks']}")
        print(f"Strategy used: {result['data']['strategy']}")
        print(f"Circular dependencies: {len(result['data']['circular_dependencies'])}")
        
        print("\nTop 3 prioritized tasks:")
        for i, task_data in enumerate(result['data']['tasks'][:3]):
            print(f"  {i+1}. {task_data['task']['title']} (Score: {task_data['priority_score']})")
    else:
        print(f"❌ Analyze API failed: {response.status_code}")
        print(response.text)
        
except Exception as e:
    print(f"❌ Error testing analyze API: {e}")

# Test suggest endpoint
try:
    print("\n2. Testing /api/tasks/suggest/")
    response = requests.post('http://localhost:8000/api/tasks/suggest/', 
                           json={'tasks': test_tasks, 'strategy': 'smart_balance'})
    
    if response.status_code == 200:
        result = response.json()
        print("✅ Suggest API working!")
        print(f"Found {len(result['data']['suggestions'])} suggestions:")
        
        for i, suggestion in enumerate(result['data']['suggestions']):
            print(f"  {i+1}. {suggestion['task']['title']}")
            print(f"     Score: {suggestion['priority_score']} | {suggestion['explanation']}")
    else:
        print(f"❌ Suggest API failed: {response.status_code}")
        print(response.text)
        
except Exception as e:
    print(f"❌ Error testing suggest API: {e}")

print("\n" + "=" * 50)
print("API testing complete!")