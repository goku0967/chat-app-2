#!/usr/bin/env python3
"""
Quick setup script for Chat App
This script will help you set up the project automatically
"""

import os
import sys
import subprocess

def create_directory(path):
    """Create directory if it doesn't exist"""
    if not os.path.exists(path):
        os.makedirs(path)
        print(f"✓ Created directory: {path}")
    else:
        print(f"✓ Directory already exists: {path}")

def create_file(path, content=""):
    """Create file with content"""
    with open(path, 'w') as f:
        f.write(content)
    print(f"✓ Created file: {path}")

def main():
    print("=" * 50)
    print("Chat App - Quick Setup Script")
    print("=" * 50)
    print()
    
    # Create directories
    print("Creating directory structure...")
    directories = [
        "models",
        "routes",
        "static/css",
        "static/js",
        "static/images",
        "static/uploads",
        "templates"
    ]
    
    for directory in directories:
        create_directory(directory)
    
    print()
    
    # Create __init__.py files
    print("Creating Python package files...")
    create_file("models/__init__.py")
    create_file("routes/__init__.py")
    
    print()
    
    # Check if virtual environment exists
    print("Checking Python environment...")
    venv_exists = os.path.exists("venv") or os.path.exists(".venv")
    
    if not venv_exists:
        print("⚠ Virtual environment not found!")
        create_venv = input("Would you like to create a virtual environment? (y/n): ")
        
        if create_venv.lower() == 'y':
            print("Creating virtual environment...")
            try:
                subprocess.run([sys.executable, "-m", "venv", "venv"], check=True)
                print("✓ Virtual environment created successfully!")
                print()
                print("Please activate it with:")
                if os.name == 'nt':  # Windows
                    print("  venv\\Scripts\\activate")
                else:  # Unix/MacOS
                    print("  source venv/bin/activate")
                print()
            except subprocess.CalledProcessError as e:
                print(f"✗ Error creating virtual environment: {e}")
    else:
        print("✓ Virtual environment found!")
    
    print()
    
    # Install dependencies
    install_deps = input("Would you like to install dependencies now? (y/n): ")
    if install_deps.lower() == 'y':
        print("Installing dependencies...")
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
            print("✓ Dependencies installed successfully!")
        except subprocess.CalledProcessError as e:
            print(f"✗ Error installing dependencies: {e}")
    
    print()
    
    # Create default avatar
    print("Setting up default avatar...")
    default_avatar_path = "static/images/default-avatar.png"
    if not os.path.exists(default_avatar_path):
        print("⚠ Please add a default avatar image to: static/images/default-avatar.png")
        print("  You can use any PNG image (recommended size: 200x200px)")
    else:
        print("✓ Default avatar found!")
    
    print()
    
    # Check API keys
    print("Checking configuration...")
    if os.path.exists("config.py"):
        with open("config.py", 'r') as f:
            config_content = f.read()
            if "your-secret-key" in config_content:
                print("⚠ Please update SECRET_KEY in config.py for security!")
            if "AIzaSy" in config_content:
                print("✓ API keys found in config.py")
    else:
        print("⚠ config.py not found! Please create it using the provided template.")
    
    print()
    print("=" * 50)
    print("Setup Complete!")
    print("=" * 50)
    print()
    print("Next steps:")
    print("1. Make sure you've activated the virtual environment")
    print("2. Ensure all source files are in place (app.py, config.py, etc.)")
    print("3. Add a default avatar image to static/images/")
    print("4. Run the application with: python app.py")
    print()
    print("The app will be available at: http://localhost:5000")
    print()
    print("For detailed instructions, see INSTALLATION_GUIDE.md")
    print()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n✗ An error occurred: {e}")
        sys.exit(1)