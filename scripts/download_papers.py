import urllib.request
import os
from pathlib import Path

def download_papers():
    docs_dir = Path(__file__).parent.parent / "data" / "documents"
    docs_dir.mkdir(parents=True, exist_ok=True)
    
    papers = {
        "Attention_Is_All_You_Need.pdf": "https://arxiv.org/pdf/1706.03762.pdf",
        "BERT.pdf": "https://arxiv.org/pdf/1810.04805.pdf",
        "RAG.pdf": "https://arxiv.org/pdf/2005.11401.pdf",
        "FAISS.pdf": "https://arxiv.org/pdf/1702.08734.pdf"
    }
    
    print(f"Downloading {len(papers)} authoritative AI papers to {docs_dir}...\n")
    
    for filename, url in papers.items():
        filepath = docs_dir / filename
        if filepath.exists():
            print(f"[SKIP] {filename} already exists.")
            continue
            
        print(f"[DOWNLOADING] {filename}...")
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req) as response:
                with open(filepath, 'wb') as out_file:
                    out_file.write(response.read())
            print(f"[SUCCESS] Saved {filename}")
        except Exception as e:
            print(f"[ERROR] Failed to download {filename}: {e}")
            
    print("\nDownload complete! You can now run 'python main.py build' to embed these documents.")

if __name__ == "__main__":
    download_papers()
