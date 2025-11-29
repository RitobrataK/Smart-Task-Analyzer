from datetime import datetime, date
from typing import List, Dict, Any
import math

class TaskPriorityAnalyzer:
    def __init__(self, strategy='smart_balance'):
        self.strategy = strategy
        # Weights for different factors (can be adjusted based on user preferences)
        self.weights = {
            'urgency': 0.35,
            'importance': 0.30,
            'effort': 0.15,
            'dependencies': 0.20
        }
    
    def calculate_urgency_score(self, due_date_str: str) -> float:
        """Calculate urgency score based on due date"""
        try:
            due_date = datetime.fromisoformat(due_date_str).date()
        except:
            due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
        
        today = date.today()
        days_until_due = (due_date - today).days
        
        if days_until_due < 0:
            # Past due - maximum urgency
            return 1.0
        elif days_until_due == 0:
            # Due today
            return 0.95
        elif days_until_due <= 3:
            # Due within 3 days
            return 0.8
        elif days_until_due <= 7:
            # Due within a week
            return 0.6
        elif days_until_due <= 14:
            # Due within 2 weeks
            return 0.4
        elif days_until_due <= 30:
            # Due within a month
            return 0.2
        else:
            # More than a month away
            return 0.1
    
    def calculate_effort_score(self, estimated_hours: float) -> float:
        """Calculate effort score - lower effort gets higher score (quick wins)"""
        if estimated_hours <= 1:
            return 1.0  # Quick wins
        elif estimated_hours <= 3:
            return 0.8
        elif estimated_hours <= 8:
            return 0.6
        elif estimated_hours <= 16:
            return 0.4
        else:
            return 0.2  # Large tasks
    
    def calculate_dependency_score(self, task: Dict[str, Any], all_tasks: List[Dict[str, Any]]) -> float:
        """Calculate dependency score - tasks that block others get higher priority"""
        task_id = task.get('id', 0)
        dependent_count = 0
        
        for other_task in all_tasks:
            dependencies = other_task.get('dependencies', [])
            if task_id in dependencies:
                dependent_count += 1
        
        # Normalize based on total number of tasks
        if len(all_tasks) > 0:
            return min(dependent_count / len(all_tasks), 1.0)
        return 0.0
    
    def detect_circular_dependencies(self, tasks: List[Dict[str, Any]]) -> List[str]:
        """Detect circular dependencies in tasks"""
        task_map = {task['id']: task for task in tasks}
        circular_paths = []
        
        def has_cycle(task_id: int, visited: set, rec_stack: set, path: List[int]) -> bool:
            visited.add(task_id)
            rec_stack.add(task_id)
            path.append(task_id)
            
            task = task_map.get(task_id, {})
            for dep_id in task.get('dependencies', []):
                if dep_id not in visited:
                    if has_cycle(dep_id, visited, rec_stack, path):
                        return True
                elif dep_id in rec_stack:
                    # Found cycle
                    cycle_start = path.index(dep_id)
                    cycle_path = path[cycle_start:] + [dep_id]
                    circular_paths.append(" -> ".join(map(str, cycle_path)))
                    return True
            
            rec_stack.remove(task_id)
            path.pop()
            return False
        
        visited = set()
        rec_stack = set()
        
        for task in tasks:
            task_id = task['id']
            if task_id not in visited:
                has_cycle(task_id, visited, rec_stack, [])
        
        return circular_paths
    
    def calculate_priority_score(self, task: Dict[str, Any], all_tasks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate comprehensive priority score for a task"""
        # Normalize importance (1-10 scale to 0-1)
        importance_score = task.get('importance', 5) / 10.0
        
        # Calculate individual factor scores
        urgency_score = self.calculate_urgency_score(task.get('due_date', str(date.today())))
        effort_score = self.calculate_effort_score(task.get('estimated_hours', 4))
        dependency_score = self.calculate_dependency_score(task, all_tasks)
        
        # Calculate weighted total score based on strategy
        if self.strategy == 'fastest_wins':
            # Prioritize low effort tasks
            total_score = effort_score * 0.6 + importance_score * 0.3 + urgency_score * 0.1
        elif self.strategy == 'high_impact':
            # Prioritize importance over everything
            total_score = importance_score * 0.7 + urgency_score * 0.3
        elif self.strategy == 'deadline_driven':
            # Prioritize based on due date
            total_score = urgency_score * 0.7 + importance_score * 0.3
        else:  # smart_balance
            # Use weighted combination of all factors
            total_score = (
                urgency_score * self.weights['urgency'] +
                importance_score * self.weights['importance'] +
                effort_score * self.weights['effort'] +
                dependency_score * self.weights['dependencies']
            )
        
        return {
            'task': task,
            'priority_score': round(total_score, 3),
            'breakdown': {
                'urgency': round(urgency_score, 3),
                'importance': round(importance_score, 3),
                'effort': round(effort_score, 3),
                'dependencies': round(dependency_score, 3)
            },
            'explanation': self._generate_explanation(task, urgency_score, importance_score, effort_score, dependency_score, total_score)
        }
    
    def _generate_explanation(self, task: Dict[str, Any], urgency: float, importance: float, 
                            effort: float, dependencies: float, total: float) -> str:
        """Generate human-readable explanation for priority score"""
        explanations = []
        
        if urgency > 0.8:
            explanations.append("High urgency (due soon)")
        elif urgency > 0.5:
            explanations.append("Moderate urgency")
        
        if importance > 0.8:
            explanations.append("High importance")
        elif importance > 0.5:
            explanations.append("Moderate importance")
        
        if effort > 0.8:
            explanations.append("Quick win (low effort)")
        
        if dependencies > 0.3:
            explanations.append("Blocks other tasks")
        
        if not explanations:
            explanations.append("Balanced priority")
        
        return ", ".join(explanations)
    
    def analyze_tasks(self, tasks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze all tasks and return sorted results with circular dependency detection"""
        # Detect circular dependencies
        circular_deps = self.detect_circular_dependencies(tasks)
        
        # Calculate priority scores for all tasks
        task_scores = []
        for task in tasks:
            try:
                score_data = self.calculate_priority_score(task, tasks)
                task_scores.append(score_data)
            except Exception as e:
                # Handle invalid tasks
                task_scores.append({
                    'task': task,
                    'priority_score': 0.0,
                    'breakdown': {'urgency': 0, 'importance': 0, 'effort': 0, 'dependencies': 0},
                    'explanation': f"Error calculating score: {str(e)}"
                })
        
        # Sort by priority score (descending)
        sorted_tasks = sorted(task_scores, key=lambda x: x['priority_score'], reverse=True)
        
        return {
            'tasks': sorted_tasks,
            'circular_dependencies': circular_deps,
            'strategy': self.strategy,
            'total_tasks': len(tasks)
        }
    
    def get_top_suggestions(self, tasks: List[Dict[str, Any]], count: int = 3) -> List[Dict[str, Any]]:
        """Get top task suggestions for today"""
        analysis = self.analyze_tasks(tasks)
        return analysis['tasks'][:count]