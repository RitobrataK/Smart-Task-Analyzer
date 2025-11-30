# Smart Task Analyzer

A sophisticated task management system that intelligently scores and prioritizes tasks based on multiple factors including urgency, importance, effort, and dependencies.

## 🎯 Features

### Core Functionality
- **Intelligent Task Prioritization**: Advanced scoring algorithm that considers:
  - **Urgency**: How soon the task is due (with special handling for overdue tasks)
  - **Importance**: User-provided rating on a 1-10 scale
  - **Effort**: Lower effort tasks prioritized as "quick wins"
  - **Dependencies**: Tasks that block other tasks get higher priority

- **Multiple Sorting Strategies**:
  - **Smart Balance**: Weighted combination of all factors (default)
  - **Fastest Wins**: Prioritize low-effort tasks
  - **High Impact**: Focus on importance over everything
  - **Deadline Driven**: Prioritize based on due dates

- **Circular Dependency Detection**: Automatically detects and reports circular dependencies in task relationships

### API Endpoints
- `POST /api/tasks/analyze/`: Analyze and prioritize a list of tasks
- `POST /api/tasks/suggest/`: Get top 3 task recommendations for today

### Frontend Interface
- **Individual Task Input**: Form-based task creation with all required fields
- **Bulk JSON Input**: Import multiple tasks via JSON array
- **Real-time Task Management**: Add, remove, and manage tasks
- **Visual Priority Indicators**: Color-coded priority levels (High/Medium/Low)
- **Detailed Score Breakdown**: See how each task's priority score was calculated
- **Responsive Design**: Works on desktop and mobile devices

## 🛠️ Technology Stack

### Backend
- **Django 5.1**: Web framework
- **Django REST Framework**: API development
- **Python 3**: Programming language

### Frontend
- **HTML5/CSS3**: Structure and styling
- **JavaScript (ES6+)**: Interactive functionality
- **Tailwind CSS**: Utility-first CSS framework
- **Font Awesome**: Icons

## 📋 Installation & Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/RitobrataK/Smart-Task-Analyzer
   cd Smart-Task-Analyzer
   ```

2. **Install dependencies**:
   ```bash
   pip install django djangorestframework python-decouple
   ```

3. **Run migrations**:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

4. **Start the development server**:
   ```bash
   python manage.py runserver
   ```

5. **Access the application**:
   Open your browser and navigate to `http://localhost:8000`

## 🧪 Testing

### Sample JSON Input
```json
[
  {
    "title": "Fix critical login bug",
    "due_date": "2025-12-01",
    "estimated_hours": 2,
    "importance": 9,
    "dependencies": []
  },
  {
    "title": "Update user documentation",
    "due_date": "2025-12-07",
    "estimated_hours": 4,
    "importance": 6,
    "dependencies": []
  },
  {
    "title": "Implement new feature",
    "due_date": "2025-12-03",
    "estimated_hours": 8,
    "importance": 8,
    "dependencies": [1]
  }
]
```

### API Testing
Run the test script to verify API functionality:
```bash
python test_api.py
```

## 🧠 Algorithm Design Decisions

### Priority Scoring Formula
The smart balance strategy uses weighted factors:
- **Urgency (35%)**: Based on due date proximity
- **Importance (30%)**: User-provided rating normalized to 0-1
- **Dependencies (20%)**: Tasks blocking others get higher priority
- **Effort (15%)**: Quick wins (low effort) get slight boost

### Urgency Calculation
- Past due: 1.0 (maximum urgency)
- Due today: 0.95
- Due within 3 days: 0.8
- Due within 1 week: 0.6
- Due within 2 weeks: 0.4
- Due within 1 month: 0.2
- More than 1 month: 0.1

### Effort Scoring
- ≤ 1 hour: 1.0 (quick win)
- ≤ 3 hours: 0.8
- ≤ 8 hours: 0.6
- ≤ 16 hours: 0.4
- > 16 hours: 0.2

### Dependency Scoring
Calculated as the percentage of other tasks that depend on this task, normalized to 0-1 scale.

## 🔍 Edge Cases Handled

1. **Past Due Tasks**: Given maximum urgency score (1.0)
2. **Missing Data**: Default values provided for optional fields
3. **Invalid Dates**: Graceful error handling with user feedback
4. **Circular Dependencies**: Detected and reported without breaking the algorithm
5. **Empty Task Lists**: Appropriate user feedback provided
6. **Network Errors**: Comprehensive error handling in frontend

## 🎨 User Experience Features

- **Visual Feedback**: Loading states, success/error messages
- **Form Validation**: Real-time validation with helpful error messages
- **Responsive Design**: Mobile-friendly interface
- **Intuitive Icons**: Font Awesome icons for better visual hierarchy
- **Color Coding**: Priority levels visually distinguished
- **Score Breakdown**: Transparent algorithm explanation

## 🚀 Future Enhancements

Potential improvements for future versions:
- **Eisenhower Matrix View**: 2D grid visualization (Urgent vs Important)
- **Dependency Graph Visualization**: Interactive graph showing task relationships
- **Date Intelligence**: Consider weekends/holidays in urgency calculation
- **Learning System**: User feedback to adjust algorithm weights
- **Unit Tests**: Comprehensive test coverage
- **User Authentication**: Personal task management
- **Task Persistence**: Database storage for long-term use

## 📊 Performance Considerations

- **Efficient Algorithms**: O(n²) dependency detection, O(n) for individual scoring
- **Minimal Database Queries**: Stateless API design
- **Frontend Optimization**: Efficient DOM manipulation and event handling
- **Responsive Images**: Optimized asset delivery

## 🔒 Security Considerations

- **CSRF Protection**: Django's built-in CSRF middleware
- **Input Validation**: Server-side validation of all inputs
- **JSON Parsing**: Safe JSON parsing with error handling
- **CORS Configuration**: Properly configured for API access

## 📝 License

This project is created for the Singularium internship assessment. All rights reserved.

## 👨‍💻 Author

Developed as part of the Singularium Software Development Intern technical assessment.

---

**Note**: This application demonstrates clean code practices, algorithmic thinking, and full-stack development skills. The focus is on code quality and problem-solving approach over feature completeness, as specified in the assessment requirements.