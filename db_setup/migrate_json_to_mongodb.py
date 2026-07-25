"""
Migrate existing JSON course files to MongoDB k2_course collection

Usage:
    python migrate_json_to_mongodb.py

This script will:
1. Read all JSON course files in the root directory
2. Transform them to MongoDB format
3. Insert them into k2_course collection
"""

import os
import sys
import json
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from business.course_handler import create_course


async def migrate_course_from_json(json_file_path, course_slug):
    """
    Migrate a single course from JSON file to MongoDB
    
    Args:
        json_file_path: Path to the JSON file
        course_slug: Course identifier (slug)
    """
    try:
        with open(json_file_path, 'r') as f:
            course_data = json.load(f)
        
        # Transform to MongoDB format
        mongodb_course = {
            "course": course_slug,
            "title": course_data.get("title", course_data.get("course", course_slug)),
            "description": course_data.get("description", ""),
            "thumbnail": course_data.get("thumbnail", "/static/images/courses/default.png"),
            "chapters": course_data.get("chapters", [])
        }
        
        # Create course in MongoDB
        result = await create_course(mongodb_course)
        
        if result:
            print(f"✓ Successfully migrated: {course_slug}")
            return True
        else:
            print(f"✗ Failed to migrate: {course_slug} (may already exist)")
            return False
            
    except FileNotFoundError:
        print(f"✗ File not found: {json_file_path}")
        return False
    except json.JSONDecodeError:
        print(f"✗ Invalid JSON in file: {json_file_path}")
        return False
    except Exception as e:
        print(f"✗ Error migrating {course_slug}: {e}")
        return False


async def migrate_all_courses():
    """
    Migrate all JSON course files found in the root directory
    """
    print("=" * 60)
    print("JSON to MongoDB Course Migration")
    print("=" * 60)
    print()
    
    # Get all JSON files in root directory (excluding courses.json)
    root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    json_files = [f for f in os.listdir(root_dir) 
                  if f.endswith('.json') and f != 'courses.json' and f != 'course-template.json']
    
    if not json_files:
        print("No course JSON files found in root directory.")
        return
    
    print(f"Found {len(json_files)} course file(s) to migrate:")
    for f in json_files:
        print(f"  - {f}")
    print()
    
    # Confirm migration
    response = input("Proceed with migration? (yes/no): ").strip().lower()
    if response not in ['yes', 'y']:
        print("Migration cancelled.")
        return
    
    print()
    print("Starting migration...")
    print("-" * 60)
    
    success_count = 0
    fail_count = 0
    
    for json_file in json_files:
        # Extract course slug from filename (remove .json extension)
        course_slug = json_file[:-5]
        json_path = os.path.join(root_dir, json_file)
        
        if await migrate_course_from_json(json_path, course_slug):
            success_count += 1
        else:
            fail_count += 1
    
    print("-" * 60)
    print()
    print("Migration Summary:")
    print(f"  ✓ Successful: {success_count}")
    print(f"  ✗ Failed: {fail_count}")
    print(f"  Total: {len(json_files)}")
    print()
    
    if success_count > 0:
        print("✓ Migration completed successfully!")
        print()
        print("Next steps:")
        print("  1. Verify courses at: http://localhost:8000/admin/courses")
        print("  2. Test course viewing as a regular user")
        print("  3. Backup and remove old JSON files if everything works")
    else:
        print("✗ No courses were migrated. Check the errors above.")


if __name__ == '__main__':
    import asyncio
    asyncio.run(migrate_all_courses())
