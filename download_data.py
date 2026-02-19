from huggingface_hub import snapshot_download
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

print("Downloading Medicaid Provider Spending dataset from Hugging Face...")
print(f"Target directory: {DATA_DIR}")
print("This is ~3.6 GB -- it may take several minutes.\n")

path = snapshot_download(
    repo_id="HHS-Official/medicaid-provider-spending",
    repo_type="dataset",
    local_dir=os.path.join(DATA_DIR, "medicaid-provider-spending"),
)

print(f"\nDownload complete! Files saved to: {path}")

for root, dirs, files in os.walk(path):
    for f in files:
        full = os.path.join(root, f)
        size_mb = os.path.getsize(full) / (1024 * 1024)
        rel = os.path.relpath(full, path)
        print(f"  {rel}: {size_mb:.1f} MB")
