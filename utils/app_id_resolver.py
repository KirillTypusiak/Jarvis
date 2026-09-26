import subprocess

def resolve_app(app_name):
    app_id = subprocess.run(
        ["osascript", "-e", f'id of application "{app_name}"'],
        capture_output=True,
        text=True,
        check=True
    )
    return app_id.stdout.strip()
