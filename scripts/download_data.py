import boto3
from dotenv import load_dotenv
import os
import tqdm

class S3Downloader:
    def __init__(self, bucket_name, prefix, local_dir):
        load_dotenv()

        # Initialize the S3 client with credentials from environment variables
        self.s3 = boto3.client(
            's3',
            aws_access_key_id=os.environ["AWS_ACCESS_KEY_ID"],
            aws_secret_access_key=os.environ['AWS_SECRET_ACCESS_KEY'],
            region_name=os.environ['AWS_DEFAULT_REGION']
        )

        self.bucket_name = bucket_name
        self.prefix = prefix
        self.local_dir = local_dir

        # Ensure the local directory exists
        self._ensure_local_directory(self.local_dir)

    def _ensure_local_directory(self, local_dir):
        """Ensure the local directory exists."""
        if not os.path.exists(local_dir):
            os.makedirs(local_dir)

    def list_objects(self):
        """List objects in the S3 bucket with the given prefix."""
        response = self.s3.list_objects_v2(Bucket=self.bucket_name, Prefix=self.prefix)
        return response.get('Contents', [])

    def download_file(self, file_key, local_file_path):
        """Download a single file from S3 to a local directory using download_fileobj."""
        # Ensure the directory for this file exists
        os.makedirs(os.path.dirname(local_file_path), exist_ok=True)
        
        with open(local_file_path, 'wb') as f:
            self.s3.download_fileobj(self.bucket_name, file_key, f)
        print(f"Downloaded {file_key} to {local_file_path}")

    def download_all_files(self):
        """Download all files from the S3 bucket with the given prefix."""
        objects = self.list_objects()

        for obj in tqdm.tqdm(objects):
            file_key = obj['Key']
            
            # Skip if the object is a directory (ends with a slash)
            if file_key.endswith('/'):
                continue
            
            relative_path = os.path.relpath(file_key, self.prefix)
            local_file_path = os.path.join(self.local_dir, relative_path)
            
            self.download_file(file_key, local_file_path)

# Usage
if __name__ == "__main__":
    bucket_name = 'pcloudy-training-s3-bucket'
    prefix = 'Processed Training Data/Pretraining Data/Markdowns_Text'
    local_dir = 'rawdata'

    downloader = S3Downloader(bucket_name, prefix, local_dir)
    downloader.download_all_files()