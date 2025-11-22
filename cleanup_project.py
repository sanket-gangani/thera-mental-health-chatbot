#!/usr/bin/env python3
"""
Cleanup script to remove files not needed by run.py
"""
import os
import shutil

# Files and directories to DELETE (not needed by run.py)
files_to_delete = [
    'app.py',           # Duplicate app file
    'app_basic.py',     # Basic version not used
    'app_simple.py',    # Simple version not used
    'emotion_detection.py',  # Separate emotion file (functionality in app_enhanced.py)
    'speech_to_text.py',     # Separate speech file (functionality in app_enhanced.py)
    'requirements.txt',      # Generic requirements (use requirements_enhanced.txt)
    'requirements_basic.txt', # Basic requirements not needed
    'requirements_minimal.txt', # Minimal requirements not needed
    'server.log',           # Log file
    'speech_test.html',     # Test file
    'templates/index.html', # Old template
    'templates/mic_test.html', # Test template
    'templates/modern_chat.html', # Old version (use enhanced)
    'uploads/',             # Upload directory if not needed
    '__pycache__/',         # Python cache
    '.DS_Store',           # macOS system file
]

# Directories to completely remove
dirs_to_delete = [
    'clean_env/',          # Clean environment (use venv)
    # Note: Keep 'venv/' as it contains dependencies
]

def cleanup_project():
    """Remove unnecessary files and directories"""
    project_root = "/Users/sanketgangani/Downloads/comp/Main mp - Copy"
    
    print("🧹 Starting project cleanup...")
    print("Files that will be KEPT for run.py:")
    print("✅ run.py")
    print("✅ app_enhanced.py") 
    print("✅ depression_detector.py")
    print("✅ templates/modern_chat_enhanced.html")
    print("✅ static/ (directory)")
    print("✅ *.csv (data files)")
    print("✅ requirements_enhanced.txt")
    print("✅ venv/ (dependencies)")
    print("✅ README.md")
    print("✅ .python-version")
    print()
    
    deleted_count = 0
    
    # Delete individual files
    for file_path in files_to_delete:
        full_path = os.path.join(project_root, file_path)
        try:
            if os.path.isfile(full_path):
                os.remove(full_path)
                print(f"🗑️  Deleted file: {file_path}")
                deleted_count += 1
            elif os.path.isdir(full_path):
                shutil.rmtree(full_path)
                print(f"🗑️  Deleted directory: {file_path}")
                deleted_count += 1
        except Exception as e:
            print(f"❌ Error deleting {file_path}: {e}")
    
    # Delete directories
    for dir_path in dirs_to_delete:
        full_path = os.path.join(project_root, dir_path)
        try:
            if os.path.exists(full_path):
                shutil.rmtree(full_path)
                print(f"🗑️  Deleted directory: {dir_path}")
                deleted_count += 1
        except Exception as e:
            print(f"❌ Error deleting {dir_path}: {e}")
    
    print(f"\n✨ Cleanup complete! Removed {deleted_count} items.")
    print("\n📁 Remaining project structure:")
    print("├── run.py")
    print("├── app_enhanced.py")
    print("├── depression_detector.py")
    print("├── requirements_enhanced.txt")
    print("├── README.md")
    print("├── .python-version")
    print("├── templates/")
    print("│   └── modern_chat_enhanced.html")
    print("├── static/")
    print("├── venv/")
    print("└── *.csv (data files)")

if __name__ == "__main__":
    # Ask for confirmation
    response = input("⚠️  This will delete unnecessary files. Continue? (y/N): ")
    if response.lower() == 'y':
        cleanup_project()
    else:
        print("Cleanup cancelled.")
