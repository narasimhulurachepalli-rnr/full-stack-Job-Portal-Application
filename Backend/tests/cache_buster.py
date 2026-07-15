import os

frontend_dir = r"c:\Users\Sivalakshmi\Documents\full stack\Job potral Application\Frontend"

for filename in os.listdir(frontend_dir):
    if filename.endswith(".html"):
        filepath = os.path.join(frontend_dir, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Replace stylesheet link
        new_content = content.replace('href="style.css"', 'href="style.css?v=1.0"')
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(new_content)
        print(f"Updated cache-busting link in {filename}")
