from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from datetime import datetime
from .priority_algorithm import TaskPriorityAnalyzer

@csrf_exempt
@require_http_methods(["POST"])
def analyze_tasks(request):
    """API endpoint to analyze and prioritize tasks"""
    try:
        data = json.loads(request.body)
        tasks = data.get('tasks', [])
        strategy = data.get('strategy', 'smart_balance')
        
        if not tasks:
            return JsonResponse({
                'error': 'No tasks provided',
                'success': False
            }, status=400)
        
        # Validate task structure
        for task in tasks:
            required_fields = ['title', 'due_date', 'estimated_hours', 'importance', 'dependencies']
            for field in required_fields:
                if field not in task:
                    return JsonResponse({
                        'error': f'Missing required field: {field}',
                        'success': False
                    }, status=400)
        
        # Analyze tasks
        analyzer = TaskPriorityAnalyzer(strategy=strategy)
        result = analyzer.analyze_tasks(tasks)
        
        return JsonResponse({
            'success': True,
            'data': result,
            'message': f'Analyzed {len(tasks)} tasks using {strategy} strategy'
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'error': 'Invalid JSON format',
            'success': False
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'error': f'Analysis failed: {str(e)}',
            'success': False
        }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def suggest_tasks(request):
    """API endpoint to get top task suggestions for today"""
    try:
        data = json.loads(request.body)
        tasks = data.get('tasks', [])
        strategy = data.get('strategy', 'smart_balance')
        count = min(data.get('count', 3), 10)  # Limit to max 10 suggestions
        
        if not tasks:
            return JsonResponse({
                'error': 'No tasks provided',
                'success': False
            }, status=400)
        
        # Validate task structure
        for task in tasks:
            required_fields = ['title', 'due_date', 'estimated_hours', 'importance', 'dependencies']
            for field in required_fields:
                if field not in task:
                    return JsonResponse({
                        'error': f'Missing required field: {field}',
                        'success': False
                    }, status=400)
        
        # Get suggestions
        analyzer = TaskPriorityAnalyzer(strategy=strategy)
        suggestions = analyzer.get_top_suggestions(tasks, count)
        
        return JsonResponse({
            'success': True,
            'data': {
                'suggestions': suggestions,
                'strategy': strategy,
                'total_tasks': len(tasks)
            },
            'message': f'Found {len(suggestions)} task suggestions'
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'error': 'Invalid JSON format',
            'success': False
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'error': f'Suggestion failed: {str(e)}',
            'success': False
        }, status=500)

@require_http_methods(["GET"])
def health_check(request):
    """Health check endpoint"""
    return JsonResponse({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })