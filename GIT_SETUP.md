# Git Setup Instructions

This guide will help you push this repository to your GitHub repository.

## Initial Setup

### 1. Initialize Git (if not already initialized)

```bash
cd ~/unitree-go2-ros2
git init
```

### 2. Add Remote Repository

```bash
git remote add origin https://github.com/adisuryadesu/new_gazebo.git
```

Or if you want to replace an existing remote:

```bash
git remote set-url origin https://github.com/adisuryadesu/new_gazebo.git
```

### 3. Check Current Status

```bash
git status
```

### 4. Add Files to Git

```bash
# Add all files (respecting .gitignore)
git add .

# Or add specific files
git add README.md
git add .gitignore
git add src/
git add warehouse.world
```

### 5. Commit Changes

```bash
git commit -m "Initial commit: Unitree Go2 ROS2 Gazebo simulation"
```

### 6. Push to GitHub

**For the first push:**

```bash
git branch -M main
git push -u origin main
```

**For subsequent pushes:**

```bash
git push
```

## If Repository Already Has Content

If the GitHub repository already has files (like a README), you may need to pull first:

```bash
# Pull and merge
git pull origin main --allow-unrelated-histories

# Resolve any conflicts, then:
git add .
git commit -m "Merge with remote repository"
git push origin main
```

## Alternative: Force Push (Use with Caution)

⚠️ **Warning**: Only use this if you're sure you want to overwrite the remote repository:

```bash
git push -u origin main --force
```

## Verify

After pushing, verify on GitHub:
- Go to https://github.com/adisuryadesu/new_gazebo
- Check that all files are present
- Verify README.md is visible

## Common Issues

### Authentication Required

If you're asked for credentials:
- Use a Personal Access Token instead of password
- Or set up SSH keys for authentication

### Large Files

If you encounter issues with large files:
- Ensure build/, install/, and log/ are in .gitignore
- Use Git LFS for large binary files if needed

