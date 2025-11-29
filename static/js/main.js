class TaskAnalyzer {
    constructor() {
        this.tasks = [];
        this.taskIdCounter = 1;
        this.init();
    }

    init() {
        this.bindEvents();
        this.setDefaultDate();
        this.updateTaskCount();
    }

    bindEvents() {
        // Form submissions
        document.getElementById('individualTaskForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.addIndividualTask();
        });

        document.getElementById('loadJsonBtn').addEventListener('click', () => {
            this.loadJsonTasks();
        });

        // Action buttons
        document.getElementById('analyzeBtn').addEventListener('click', () => {
            this.analyzeTasks();
        });

        document.getElementById('suggestBtn').addEventListener('click', () => {
            this.suggestTasks();
        });

        document.getElementById('clearBtn').addEventListener('click', () => {
            this.clearAllTasks();
        });

        // Importance slider
        document.getElementById('taskImportance').addEventListener('input', (e) => {
            document.getElementById('importanceValue').textContent = e.target.value;
        });

        // Error modal
        document.getElementById('closeErrorModal').addEventListener('click', () => {
            this.hideErrorModal();
        });
    }

    setDefaultDate() {
        const today = new Date();
        const nextWeek = new Date(today.getTime() + 7 * 24 * 60 * 60 * 1000);
        document.getElementById('taskDueDate').value = nextWeek.toISOString().split('T')[0];
    }

    addIndividualTask() {
        const title = document.getElementById('taskTitle').value.trim();
        const dueDate = document.getElementById('taskDueDate').value;
        const hours = parseFloat(document.getElementById('taskHours').value);
        const importance = parseInt(document.getElementById('taskImportance').value);
        const dependenciesInput = document.getElementById('taskDependencies').value.trim();

        // Validation
        if (!title || !dueDate || !hours || hours <= 0) {
            this.showError('Please fill in all required fields with valid values.');
            return;
        }

        // Parse dependencies
        let dependencies = [];
        if (dependenciesInput) {
            dependencies = dependenciesInput.split(',')
                .map(id => parseInt(id.trim()))
                .filter(id => !isNaN(id) && id > 0);
        }

        const task = {
            id: this.taskIdCounter++,
            title: title,
            due_date: dueDate,
            estimated_hours: hours,
            importance: importance,
            dependencies: dependencies
        };

        this.tasks.push(task);
        this.renderTasks();
        this.updateTaskCount();
        this.clearIndividualForm();
    }

    loadJsonTasks() {
        const jsonInput = document.getElementById('jsonInput').value.trim();
        
        if (!jsonInput) {
            this.showError('Please enter JSON data.');
            return;
        }

        try {
            const jsonTasks = JSON.parse(jsonInput);
            
            if (!Array.isArray(jsonTasks)) {
                this.showError('JSON must be an array of tasks.');
                return;
            }

            // Validate each task
            const requiredFields = ['title', 'due_date', 'estimated_hours', 'importance', 'dependencies'];
            let validTasks = [];

            jsonTasks.forEach((task, index) => {
                const missingFields = requiredFields.filter(field => !(field in task));
                if (missingFields.length > 0) {
                    this.showError(`Task ${index + 1} is missing fields: ${missingFields.join(', ')}`);
                    return;
                }

                // Ensure dependencies is an array
                if (!Array.isArray(task.dependencies)) {
                    task.dependencies = [];
                }

                // Add ID if not present
                if (!task.id) {
                    task.id = this.taskIdCounter++;
                }

                validTasks.push(task);
            });

            this.tasks.push(...validTasks);
            this.renderTasks();
            this.updateTaskCount();
            document.getElementById('jsonInput').value = '';

        } catch (error) {
            this.showError('Invalid JSON format: ' + error.message);
        }
    }

    renderTasks() {
        const tasksList = document.getElementById('tasksList');
        
        if (this.tasks.length === 0) {
            tasksList.innerHTML = `
                <div class="text-center text-gray-500 py-8">
                    <i class="fas fa-tasks text-4xl mb-2"></i>
                    <p>No tasks added yet. Add some tasks to get started!</p>
                </div>
            `;
            return;
        }

        tasksList.innerHTML = this.tasks.map(task => `
            <div class="border rounded-lg p-4 bg-gray-50">
                <div class="flex justify-between items-start">
                    <div class="flex-1">
                        <h3 class="font-semibold text-gray-800">${task.title}</h3>
                        <div class="text-sm text-gray-600 mt-1">
                            <span class="mr-4">
                                <i class="fas fa-calendar mr-1"></i>
                                Due: ${new Date(task.due_date).toLocaleDateString()}
                            </span>
                            <span class="mr-4">
                                <i class="fas fa-clock mr-1"></i>
                                ${task.estimated_hours}h
                            </span>
                            <span class="mr-4">
                                <i class="fas fa-star mr-1"></i>
                                Importance: ${task.importance}/10
                            </span>
                        </div>
                        ${task.dependencies.length > 0 ? `
                            <div class="text-sm text-gray-600 mt-1">
                                <i class="fas fa-link mr-1"></i>
                                Dependencies: ${task.dependencies.join(', ')}
                            </div>
                        ` : ''}
                    </div>
                    <button onclick="taskAnalyzer.removeTask(${task.id})" 
                            class="text-red-600 hover:text-red-800 ml-2">
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            </div>
        `).join('');
    }

    removeTask(taskId) {
        this.tasks = this.tasks.filter(task => task.id !== taskId);
        this.renderTasks();
        this.updateTaskCount();
    }

    clearAllTasks() {
        if (this.tasks.length === 0) return;
        
        if (confirm('Are you sure you want to clear all tasks?')) {
            this.tasks = [];
            this.taskIdCounter = 1;
            this.renderTasks();
            this.updateTaskCount();
            this.hideResults();
        }
    }

    updateTaskCount() {
        document.getElementById('taskCount').textContent = this.tasks.length;
    }

    clearIndividualForm() {
        document.getElementById('taskTitle').value = '';
        document.getElementById('taskHours').value = '';
        document.getElementById('taskDependencies').value = '';
        document.getElementById('taskImportance').value = 5;
        document.getElementById('importanceValue').textContent = '5';
        this.setDefaultDate();
    }

    getSelectedStrategy() {
        const selected = document.querySelector('input[name="strategy"]:checked');
        return selected ? selected.value : 'smart_balance';
    }

    async analyzeTasks() {
        if (this.tasks.length === 0) {
            this.showError('No tasks to analyze. Please add some tasks first.');
            return;
        }

        this.showLoading();

        try {
            const response = await fetch('/api/tasks/analyze/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    tasks: this.tasks,
                    strategy: this.getSelectedStrategy()
                })
            });

            const result = await response.json();

            if (result.success) {
                this.displayAnalysisResults(result.data);
            } else {
                this.showError(result.error || 'Analysis failed.');
            }
        } catch (error) {
            this.showError('Network error: ' + error.message);
        } finally {
            this.hideLoading();
        }
    }

    async suggestTasks() {
        if (this.tasks.length === 0) {
            this.showError('No tasks to analyze. Please add some tasks first.');
            return;
        }

        this.showLoading();

        try {
            const response = await fetch('/api/tasks/suggest/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    tasks: this.tasks,
                    strategy: this.getSelectedStrategy()
                })
            });

            const result = await response.json();

            if (result.success) {
                this.displaySuggestionsResults(result.data);
            } else {
                this.showError(result.error || 'Suggestions failed.');
            }
        } catch (error) {
            this.showError('Network error: ' + error.message);
        } finally {
            this.hideLoading();
        }
    }

    displayAnalysisResults(data) {
        const analysisResults = document.getElementById('analysisResults');
        const analysisContent = document.getElementById('analysisContent');

        // Show circular dependency warnings
        let warningsHtml = '';
        if (data.circular_dependencies && data.circular_dependencies.length > 0) {
            warningsHtml = `
                <div class="circular-dep-warning rounded-lg p-4 mb-4">
                    <div class="flex items-center mb-2">
                        <i class="fas fa-exclamation-triangle text-yellow-600 mr-2"></i>
                        <span class="font-semibold">Circular Dependencies Detected</span>
                    </div>
                    <div class="text-sm">
                        ${data.circular_dependencies.map(dep => `<div>• ${dep}</div>`).join('')}
                    </div>
                </div>
            `;
        }

        // Display sorted tasks
        const tasksHtml = data.tasks.map((item, index) => `
            <div class="border rounded-lg p-4 mb-3 ${this.getPriorityClass(item.priority_score)}">
                <div class="flex justify-between items-start mb-2">
                    <div class="flex-1">
                        <div class="flex items-center mb-1">
                            <span class="bg-gray-200 text-gray-700 px-2 py-1 rounded text-sm mr-2">#${index + 1}</span>
                            <h3 class="font-semibold">${item.task.title}</h3>
                        </div>
                        <div class="text-sm text-gray-600">
                            Score: <span class="font-bold text-blue-600">${item.priority_score}</span> |
                            Due: ${new Date(item.task.due_date).toLocaleDateString()} |
                            ${item.task.estimated_hours}h |
                            Importance: ${item.task.importance}/10
                        </div>
                    </div>
                    <div class="text-right">
                        <div class="text-sm font-medium ${this.getPriorityColor(item.priority_score)}">
                            ${this.getPriorityLabel(item.priority_score)}
                        </div>
                    </div>
                </div>
                
                <!-- Score Breakdown -->
                <div class="bg-gray-50 rounded p-3 mt-2">
                    <div class="text-sm font-medium mb-1">Score Breakdown:</div>
                    <div class="grid grid-cols-2 md:grid-cols-4 gap-2 text-xs">
                        <div>Urgency: ${item.breakdown.urgency}</div>
                        <div>Importance: ${item.breakdown.importance}</div>
                        <div>Effort: ${item.breakdown.effort}</div>
                        <div>Dependencies: ${item.breakdown.dependencies}</div>
                    </div>
                </div>
                
                <!-- Explanation -->
                <div class="text-sm text-gray-600 mt-2">
                    <i class="fas fa-info-circle mr-1"></i>
                    ${item.explanation}
                </div>
            </div>
        `).join('');

        analysisContent.innerHTML = warningsHtml + tasksHtml;
        analysisResults.classList.remove('hidden');
        document.getElementById('resultsSection').classList.remove('hidden');
    }

    displaySuggestionsResults(data) {
        const suggestionsResults = document.getElementById('suggestionsResults');
        const suggestionsContent = document.getElementById('suggestionsContent');

        if (data.suggestions.length === 0) {
            suggestionsContent.innerHTML = `
                <div class="text-center text-gray-500 py-8">
                    <i class="fas fa-tasks text-4xl mb-2"></i>
                    <p>No task suggestions available.</p>
                </div>
            `;
        } else {
            suggestionsContent.innerHTML = data.suggestions.map((item, index) => `
                <div class="border rounded-lg p-4 mb-3 ${this.getPriorityClass(item.priority_score)}">
                    <div class="flex items-center mb-2">
                        <div class="bg-yellow-400 text-yellow-900 rounded-full w-8 h-8 flex items-center justify-center font-bold mr-3">
                            ${index + 1}
                        </div>
                        <div class="flex-1">
                            <h3 class="font-semibold text-lg">${item.task.title}</h3>
                            <div class="text-sm text-gray-600">
                                Priority Score: <span class="font-bold text-blue-600">${item.priority_score}</span> |
                                Due: ${new Date(item.task.due_date).toLocaleDateString()} |
                                ${item.task.estimated_hours}h
                            </div>
                        </div>
                        <div class="text-right">
                            <div class="text-sm font-medium ${this.getPriorityColor(item.priority_score)}">
                                ${this.getPriorityLabel(item.priority_score)}
                            </div>
                        </div>
                    </div>
                    <div class="bg-blue-50 rounded p-3 mt-2">
                        <div class="text-sm">
                            <strong>Why this task?</strong> ${item.explanation}
                        </div>
                    </div>
                </div>
            `).join('');
        }

        suggestionsResults.classList.remove('hidden');
        document.getElementById('resultsSection').classList.remove('hidden');
    }

    getPriorityClass(score) {
        if (score >= 0.7) return 'priority-high';
        if (score >= 0.4) return 'priority-medium';
        return 'priority-low';
    }

    getPriorityColor(score) {
        if (score >= 0.7) return 'text-red-600';
        if (score >= 0.4) return 'text-yellow-600';
        return 'text-green-600';
    }

    getPriorityLabel(score) {
        if (score >= 0.7) return 'HIGH';
        if (score >= 0.4) return 'MEDIUM';
        return 'LOW';
    }

    showLoading() {
        document.getElementById('loadingOverlay').classList.remove('hidden');
    }

    hideLoading() {
        document.getElementById('loadingOverlay').classList.add('hidden');
    }

    showError(message) {
        document.getElementById('errorMessage').textContent = message;
        document.getElementById('errorModal').classList.remove('hidden');
    }

    hideErrorModal() {
        document.getElementById('errorModal').classList.add('hidden');
    }

    hideResults() {
        document.getElementById('resultsSection').classList.add('hidden');
        document.getElementById('analysisResults').classList.add('hidden');
        document.getElementById('suggestionsResults').classList.add('hidden');
    }
}

// Initialize the application
const taskAnalyzer = new TaskAnalyzer();