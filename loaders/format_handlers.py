import os, tqdm
import pandas as pd
import subprocess

def load_markdown_documents(dir_name: str) -> list[str]:
    documents = []
    for filename in tqdm.tqdm(os.listdir(dir_name), desc="Loading Markdown documents"):
        if not filename.endswith(".md"):
            continue
        with open(os.path.join(dir_name, filename), 'r') as f:
            documents.append(f.read())
    return documents

def load_parquet_documents(dir_name: str) ->list[str]:
    documents = []
    for filename in tqdm.tqdm(os.listdir(dir_name), desc="Loading Parquet documents"):
        if not filename.endswith(".parquet"):
            continue

        df = pd.read_parquet(os.path.join(dir_name, filename))
        docs = list(df["content"])
        docs = [str(doc) for doc in docs if doc]

        documents.extend(docs)

    return documents

def load_pdf_documents(dir_name: str) ->list[str]:
    documents = []

    for filename in tqdm.tqdm(os.listdir(dir_name), desc="Loading PDF documents"):
        if not filename.endswith(".pdf"):
            continue
        
        filename_without_ext = filename[:-4]
        
        filepath = os.path.join(dir_name, filename)

        curr_dir = os.getcwd()
        tmp_dir = os.path.join(curr_dir, "temp")
        os.makedirs(tmp_dir, exist_ok=True)

        try:
            subprocess.run(f"marker_single {filepath} {tmp_dir}", shell=True, capture_output=True, text=True)
            output_md = os.path.join(tmp_dir, filename_without_ext, f"{filename_without_ext}.md")
            print(f"output markdown file is {output_md}")

            with open(output_md, "r") as f:
                markdown = f.read()
                documents.append(markdown)
        finally:
            subprocess.run(f"rm -rf {tmp_dir}", shell=True, capture_output=True, text=True)


    return documents




    return documents

    
