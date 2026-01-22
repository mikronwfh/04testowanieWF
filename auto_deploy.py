import os
import shutil
import subprocess
import re

def run_cmd(cmd):
    result = subprocess.run(cmd, shell=True, text=True, capture_output=True)
    return result

def clean_and_fix_files():
    print("\n🛠️  Naprawiam strukturę plików (v3 - services fix)...")
    os.makedirs("src", exist_ok=True)

    # Lista folderów do przeniesienia do src
    folders_to_move = ["components", "services"]
    
    for folder in folders_to_move:
        if os.path.exists(folder):
            dest = os.path.join("src", folder)
            if os.path.exists(dest):
                shutil.rmtree(dest)
            shutil.copytree(folder, dest)
            print(f"✅ Folder '{folder}' przeniesiony do 'src'")

    # Przenoszenie kluczowych plików
    files_to_move = ["App.tsx", "index.tsx", "types.ts", "index.css"]
    for f in files_to_move:
        if os.path.exists(f):
            shutil.copy2(f, os.path.join("src", f))
            print(f"✅ Plik {f} przeniesiony do src")

    # Naprawa index.html
    if os.path.exists("index.html"):
        with open("index.html", "r", encoding="utf-8") as f:
            html = f.read()
        html = re.sub(r'<script type="importmap">.*?</script>', '', html, flags=re.DOTALL)
        if 'src="/src/index.tsx"' not in html:
            html = html.replace('src="/index.tsx"', 'src="/src/index.tsx"')
        with open("index.html", "w", encoding="utf-8") as f:
            f.write(html)
        print("✅ Plik index.html zaktualizowany")

    # Tworzenie pustego CSS w src, jeśli go brakuje
    if not os.path.exists("src/index.css"):
        with open("src/index.css", "w") as f: f.write("/* build fix */")

def handle_git_logic():
    default_name = os.path.basename(os.getcwd())
    print(f"\n--- KONFIGURACJA GITHUB ---")
    repo_name = input(f"Podaj nazwę repo (aktualne: {default_name}): ").strip() or default_name
    
    if not os.path.exists(".git"):
        run_cmd("git init")
        run_cmd("git branch -M main")

    # Sprawdzenie czy repo istnieje na GH
    check_repo = run_cmd(f"gh repo view {repo_name}")
    if check_repo.returncode != 0:
        run_cmd(f"gh repo create {repo_name} --public --source=. --remote=origin")
    
    run_cmd("git add .")
    run_cmd('git commit -m "Fix: Added services folder to src structure"')
    print(f"📤 Wysyłam poprawki na GitHub...")
    push_result = run_cmd("git push -u origin main --force")
    
    if push_result.returncode == 0:
        print(f"✅ SUKCES! Sprawdź teraz build na Vercel.")
    else:
        print(f"❌ Błąd wysyłki: {push_result.stderr}")

if __name__ == "__main__":
    clean_and_fix_files()
    handle_git_logic()
