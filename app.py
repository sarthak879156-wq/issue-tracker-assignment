from flask import Flask, jsonify, request
from flask_cors import CORS
import uuid
from datetime import datetime

app = Flask(__name__)
CORS(app) # Enable CORS for frontend communication

# Simple in-memory "database"
issues = [
    {
        "id": "1",
        "title": "Fix login button alignment on mobile",
        "description": "The 'Log In' button is slightly off-center on small screens.",
        "status": "Open",
        "priority": "High",
        "assignee": "Alice",
        "createdAt": "2025-10-01T10:00:00Z",
        "updatedAt": "2025-10-01T10:00:00Z"
    },
    {
        "id": "2",
        "title": "Implement dark mode feature toggle",
        "description": "Add a toggle switch for users to select dark theme.",
        "status": "In Progress",
        "priority": "Medium",
        "assignee": "Bob",
        "createdAt": "2025-10-02T11:30:00Z",
        "updatedAt": "2025-10-03T09:15:00Z"
    },
    # ... Add a few more sample issues
]

# Helper function for current time
def get_current_time():
    return datetime.utcnow().isoformat() + 'Z'


@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "ok"})


@app.route('/issues', methods=['GET'])
def get_issues():
    # 1. Start with a copy of all issues
    filtered_issues = issues

    # 2. Search (by title)
    search_term = request.args.get('search', '').lower()
    if search_term:
        filtered_issues = [
            issue for issue in filtered_issues
            if search_term in issue.get('title', '').lower()
        ]

    # 3. Filter (by status, priority, assignee)
    status_filter = request.args.get('status')
    priority_filter = request.args.get('priority')
    assignee_filter = request.args.get('assignee')

    if status_filter:
        filtered_issues = [issue for issue in filtered_issues if issue.get('status') == status_filter]
    if priority_filter:
        filtered_issues = [issue for issue in filtered_issues if issue.get('priority') == priority_filter]
    if assignee_filter:
        filtered_issues = [issue for issue in filtered_issues if issue.get('assignee') == assignee_filter]

    # 4. Sorting
    sort_by = request.args.get('sort_by', 'id')
    sort_dir = request.args.get('sort_dir', 'asc') # 'asc' or 'desc'

    if sort_by in filtered_issues[0] if filtered_issues else []:
        reverse = sort_dir == 'desc'
        filtered_issues.sort(key=lambda x: x.get(sort_by, ''), reverse=reverse)

    # 5. Pagination
    try:
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('pageSize', 10))
    except ValueError:
        page, page_size = 1, 10
    
    start_index = (page - 1) * page_size
    end_index = start_index + page_size
    
    paginated_issues = filtered_issues[start_index:end_index]
    total_issues = len(filtered_issues)

    return jsonify({
        "data": paginated_issues,
        "total": total_issues,
        "page": page,
        "pageSize": page_size
    })


@app.route('/issues/<string:issue_id>', methods=['GET'])
def get_issue(issue_id):
    issue = next((i for i in issues if i['id'] == issue_id), None)
    if issue:
        return jsonify(issue)
    return jsonify({"message": "Issue not found"}), 404


@app.route('/issues', methods=['POST'])
def create_issue():
    new_data = request.json
    now = get_current_time()
    
    # Auto-generate fields
    new_issue = {
        "id": str(uuid.uuid4())[:8], # Short unique ID
        "title": new_data.get('title'),
        "description": new_data.get('description'),
        "status": new_data.get('status', 'Open'),
        "priority": new_data.get('priority', 'Medium'),
        "assignee": new_data.get('assignee', 'Unassigned'),
        "createdAt": now,
        "updatedAt": now
    }
    
    issues.append(new_issue)
    return jsonify(new_issue), 201

@app.route('/issues/<string:issue_id>', methods=['PUT'])
def update_issue(issue_id):
    global issues # Need global to modify the list content (in-place update)
    update_data = request.json
    
    issue_index = next((i for i, issue in enumerate(issues) if issue['id'] == issue_id), -1)
    
    if issue_index != -1:
        issue_to_update = issues[issue_index]
        
        # Update fields (excluding 'id' and 'createdAt')
        issue_to_update.update({
            k: v for k, v in update_data.items() 
            if k not in ['id', 'createdAt', 'updatedAt']
        })
        
        # Refresh updatedAt
        issue_to_update['updatedAt'] = get_current_time()
        
        issues[issue_index] = issue_to_update
        return jsonify(issue_to_update)
        
    return jsonify({"message": "Issue not found"}), 404

if __name__ == '__main__':
    # Run on port 5000, which Angular can easily communicate with
    app.run(debug=True, port=5000)

    