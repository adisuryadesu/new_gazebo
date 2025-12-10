#!/bin/bash

# Script to push unitree-go2-ros2 to GitHub
# Run this in your WSL terminal: bash push_to_github.sh

set -e  # Exit on error

echo "=== Setting up Git repository ==="

# Navigate to workspace root
cd "$(dirname "$0")"

# Initialize git if not already initialized
if [ ! -d .git ]; then
    echo "Initializing git repository..."
    git init
fi

# Add remote (or update if exists)
if git remote get-url origin &>/dev/null; then
    echo "Updating remote URL..."
    git remote set-url origin https://github.com/adisuryadesu/new_gazebo.git
else
    echo "Adding remote..."
    git remote add origin https://github.com/adisuryadesu/new_gazebo.git
fi

echo ""
echo "=== Adding files to git ==="

# Add files
git add README.md
git add .gitignore
git add GIT_SETUP.md
git add warehouse.world
git add src/
git add push_to_github.sh

# Show what will be committed
echo ""
echo "Files staged for commit:"
git status --short

echo ""
echo "=== Committing changes ==="
git commit -m "Initial commit: Unitree Go2 ROS2 Gazebo simulation with warehouse world and comprehensive README" || echo "No changes to commit or already committed"

echo ""
echo "=== Pushing to GitHub ==="
echo "Note: You may be prompted for GitHub credentials"
echo ""

# Set main branch and push
git branch -M main
git push -u origin main

echo ""
echo "=== Done! ==="
echo "Repository pushed to: https://github.com/adisuryadesu/new_gazebo"

