import json
import os
from datetime import datetime
from typing import List, Dict, Optional

class TodoManager:
    def __init__(self, filename: str = "todos.json"):
        """
        Initialize TodoManager with a JSON file for storage
        """
        self.filename = filename
        self.todos = self.load_todos()
    
    def load_todos(self) -> List[Dict]:
        """
        Load todos from JSON file
        """
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                return []
        return []
    
    def save_todos(self):
        """
        Save todos to JSON file
        """
        with open(self.filename, 'w', encoding='utf-8') as f:
            json.dump(self.todos, f, indent=2, ensure_ascii=False)
    
    def add_todo(self, title: str, description: str = "", priority: int = 3) -> Dict:
        """
        Add a new todo item
        """
        if priority not in [1, 2, 3]:
            priority = 3
        
        todo = {
            "id": len(self.todos) + 1,
            "title": title,
            "description": description,
            "priority": priority,
            "completed": False,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "completed_at": None
        }
        
        self.todos.append(todo)
        self.save_todos()
        return todo
    
    def list_todos(self, show_completed: bool = False) -> List[Dict]:
        """
        List all todos (optionally include completed ones)
        """
        if show_completed:
            return self.todos
        return [todo for todo in self.todos if not todo["completed"]]
    
    def complete_todo(self, todo_id: int) -> Optional[Dict]:
        """
        Mark a todo as completed
        """
        for todo in self.todos:
            if todo["id"] == todo_id:
                todo["completed"] = True
                todo["completed_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                self.save_todos()
                return todo
        return None
    
    def delete_todo(self, todo_id: int) -> bool:
        """
        Delete a todo by ID
        """
        initial_length = len(self.todos)
        self.todos = [todo for todo in self.todos if todo["id"] != todo_id]
        
        if len(self.todos) < initial_length:
            # Reassign IDs
            for i, todo in enumerate(self.todos, 1):
                todo["id"] = i
            self.save_todos()
            return True
        return False
    
    def search_todos(self, keyword: str) -> List[Dict]:
        """
        Search todos by keyword in title or description
        """
        keyword = keyword.lower()
        results = []
        for todo in self.todos:
            if (keyword in todo["title"].lower() or 
                keyword in todo["description"].lower()):
                results.append(todo)
        return results
    
    def get_statistics(self) -> Dict:
        """
        Get statistics about todos
        """
        total = len(self.todos)
        completed = sum(1 for todo in self.todos if todo["completed"])
        pending = total - completed
        
        return {
            "total": total,
            "completed": completed,
            "pending": pending,
            "completion_rate": (completed / total * 100) if total > 0 else 0
        }


def display_todo(todo: Dict):
    """
    Display a single todo in a formatted way
    """
    status = "✓" if todo["completed"] else "○"
    priority_map = {1: "HIGH", 2: "MEDIUM", 3: "LOW"}
    
    print(f"\n{'='*50}")
    print(f"ID: {todo['id']} | {status} {todo['title']}")
    print(f"Priority: {priority_map[todo['priority']]}")
    print(f"Description: {todo['description']}")
    print(f"Created: {todo['created_at']}")
    if todo["completed"]:
        print(f"Completed: {todo['completed_at']}")
    print(f"{'='*50}")


def main():
    """
    Main CLI interface
    """
    manager = TodoManager()
    
    print("="*50)
    print("📝 TODO LIST MANAGER")
    print("="*50)
    
    while True:
        print("\n" + "="*50)
        print("MENU:")
        print("1. Add new todo")
        print("2. List todos")
        print("3. Mark todo as completed")
        print("4. Delete todo")
        print("5. Search todos")
        print("6. Show statistics")
        print("7. Exit")
        print("="*50)
        
        choice = input("\nSelect an option (1-7): ").strip()
        
        if choice == "1":
            print("\n" + "="*50)
            print("ADD NEW TODO")
            print("="*50)
            title = input("Title: ").strip()
            description = input("Description: ").strip()
            
            while True:
                try:
                    priority = int(input("Priority (1=High, 2=Medium, 3=Low): ").strip())
                    if priority in [1, 2, 3]:
                        break
                    print("Please enter 1, 2, or 3")
                except ValueError:
                    print("Please enter a valid number")
            
            todo = manager.add_todo(title, description, priority)
            print(f"\n✅ Todo added successfully (ID: {todo['id']})")
        
        elif choice == "2":
            print("\n" + "="*50)
            print("YOUR TODOS")
            print("="*50)
            
            show_all = input("Show completed todos? (y/n): ").strip().lower() == 'y'
            todos = manager.list_todos(show_completed)
            
            if not todos:
                print("No todos found!")
            else:
                for todo in todos:
                    display_todo(todo)
        
        elif choice == "3":
            print("\n" + "="*50)
            print("MARK TODO AS COMPLETED")
            print("="*50)
            
            try:
                todo_id = int(input("Enter todo ID to mark as completed: ").strip())
                todo = manager.complete_todo(todo_id)
                
                if todo:
                    print(f"\n✅ Todo '{todo['title']}' marked as completed!")
                else:
                    print(f"\n❌ Todo with ID {todo_id} not found!")
            except ValueError:
                print("Please enter a valid number!")
        
        elif choice == "4":
            print("\n" + "="*50)
            print("DELETE TODO")
            print("="*50)
            
            try:
                todo_id = int(input("Enter todo ID to delete: ").strip())
                if manager.delete_todo(todo_id):
                    print(f"\n✅ Todo with ID {todo_id} deleted successfully!")
                else:
                    print(f"\n❌ Todo with ID {todo_id} not found!")
            except ValueError:
                print("Please enter a valid number!")
        
        elif choice == "5":
            print("\n" + "="*50)
            print("SEARCH TODOS")
            print("="*50)
            
            keyword = input("Enter search keyword: ").strip()
            results = manager.search_todos(keyword)
            
            if not results:
                print(f"No todos found with keyword '{keyword}'")
            else:
                print(f"Found {len(results)} todo(s):")
                for todo in results:
                    display_todo(todo)
        
        elif choice == "6":
            print("\n" + "="*50)
            print("STATISTICS")
            print("="*50)
            
            stats = manager.get_statistics()
            print(f"Total todos: {stats['total']}")
            print(f"Completed: {stats['completed']}")
            print(f"Pending: {stats['pending']}")
            print(f"Completion rate: {stats['completion_rate']:.1f}%")
        
        elif choice == "7":
            print("\n" + "="*50)
            print("Goodbye! 👋")
            print("="*50)
            break
        
        else:
            print("Invalid choice! Please select 1-7")


if __name__ == "__main__":
    main()