import os

dir_paths = [
    r"d:\Hendardinata\Basement\Project\bk-monitoring\app\templates",
    r"d:\Hendardinata\Basement\Project\bk-monitoring\app\static\design"
]

replacements = {
    "#4f46e5": "#1d4ed8",  # Indigo-600 -> Blue-700 (Primary)
    "#4338ca": "#1e3a8a",  # Indigo-700 -> Blue-900 (Dark)
    "#7c3aed": "#1e40af",  # Violet-600 -> Blue-800 (Secondary/Gradient End)
    "#8b5cf6": "#2563eb",  # Violet-500 -> Blue-600
    "#c7d2fe": "#bfdbfe",  # Indigo-200 -> Blue-200
    
    # Uppercase variants just in case
    "#4F46E5": "#1d4ed8",
    "#4338CA": "#1e3a8a",
    "#7C3AED": "#1e40af",
    "#8B5CF6": "#2563eb",
    "#C7D2FE": "#bfdbfe"
}

changed_files = 0
for dir_path in dir_paths:
    for root, dirs, files in os.walk(dir_path):
        for file in files:
            if file.endswith('.html') or file.endswith('.css'):
                path = os.path.join(root, file)
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        content = f.read()
                except Exception as e:
                    continue

                new_content = content
                for old_hex, new_hex in replacements.items():
                    new_content = new_content.replace(old_hex, new_hex)

                if new_content != content:
                    try:
                        with open(path, 'w', encoding='utf-8') as f:
                            f.write(new_content)
                        changed_files += 1
                        print(f"Updated {path}")
                    except Exception as e:
                        print(f"Error writing {path}: {e}")

print(f"Total files updated: {changed_files}")
