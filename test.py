import requests
import os
import json

url = "http://127.0.0.1:5000/predict"

# Severity level → emoji indicator
SEVERITY_ICONS = {
    0: "✅",
    1: "🟡",
    2: "🟠",
    3: "🔴"
}

def print_result(filename, data):
    """Pretty-print the prediction result with severity and treatments."""
    print(f"\n  📄 File     : {filename}")

    if "error" in data:
        print(f"  ❌ Error    : {data['error']}")
        return

    severity_level = data.get("severity_level", -1)
    icon = SEVERITY_ICONS.get(severity_level, "⚪")

    print(f"  🌿 Disease  : {data.get('disease', 'N/A')}")
    print(f"  📊 Confidence: {data.get('confidence', 'N/A')}%")
    print(f"  {icon} Severity : {data.get('severity', 'N/A')} (Level {severity_level})")
    print(f"  📝 Details  : {data.get('description', '')}")
    print(f"  ⏰ Urgency  : {data.get('urgency', '')}")
    print(f"  💊 Treatment Recommendations:")
    for i, step in enumerate(data.get("treatments", []), 1):
        print(f"      {i}. {step}")
    print("  " + "-" * 60)


def test_folder(folder_name):
    print(f"\n{'='*65}")
    print(f"📂 Testing Folder: {folder_name}")
    print(f"{'='*65}")

    folder_path = os.path.join(os.getcwd(), folder_name)
    print(f"  Path: {folder_path}")

    if not os.path.exists(folder_path):
        print(f"  ❌ Folder not found: {folder_path}")
        return

    files_list = os.listdir(folder_path)
    print(f"  Files found: {files_list}\n")

    for file in files_list:
        file_path = os.path.join(folder_path, file)
        if os.path.isfile(file_path):
            try:
                with open(file_path, "rb") as img:
                    files = {"image": img}
                    res = requests.post(url, files=files)
                    data = res.json()
                    print_result(file, data)
            except Exception as e:
                print(f"  {file} → ERROR: {e}")


# -----------------------------
# RUN TESTS
# -----------------------------
if __name__ == "__main__":
    test_folder("early")
    test_folder("late")
    test_folder("Healthy")