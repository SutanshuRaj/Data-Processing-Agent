import boto3
import sys
import os
import logging
from botocore.exceptions import ClientError
from tqdm import tqdm
from dotenv import load_dotenv

load_dotenv()

def copy_s3_objects(bucket_name, source_prefix, destination_prefix, file_extension, dry_run=False):
    s3 = boto3.client(
        's3',
        aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
        aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY')
    )
    
    # Ensure the prefixes end with a slash
    source_prefix = source_prefix if source_prefix.endswith('/') else source_prefix + '/'
    destination_prefix = destination_prefix if destination_prefix.endswith('/') else destination_prefix + '/'
    
    # List objects in the source location
    paginator = s3.get_paginator('list_objects_v2')
    pages = paginator.paginate(Bucket=bucket_name, Prefix=source_prefix)

    # Count total objects for progress bar
    total_objects = sum(1 for page in pages for _ in page.get('Contents', []))
    
    # Reset paginator
    pages = paginator.paginate(Bucket=bucket_name, Prefix=source_prefix)

    with tqdm(total=total_objects, desc="Processing objects") as pbar:
        for page in pages:
            if 'Contents' in page:
                for obj in page['Contents']:
                    pbar.update(1)
                    old_key = obj['Key']
                    
                    if old_key.lower().endswith(file_extension.lower()):
                        relative_path = old_key[len(source_prefix):]
                        path_parts = relative_path.split('/')
                        new_filename = '-'.join(path_parts)
                        new_key = destination_prefix + new_filename
                        
                        if not dry_run:
                            try:
                                s3.copy_object(
                                    Bucket=bucket_name,
                                    CopySource={'Bucket': bucket_name, 'Key': old_key},
                                    Key=new_key
                                )
                                logging.info(f"Copied {old_key} to {new_key}")
                            except ClientError as e:
                                logging.error(f"Error copying {old_key}: {e}")
                        else:
                            logging.info(f"Would copy {old_key} to {new_key}")
                    else:
                        logging.debug(f"Skipped {old_key} (doesn't match the specified extension)")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Copy S3 objects with flattened structure")
    parser.add_argument("bucket_name", help="Name of the S3 bucket")
    parser.add_argument("source_prefix", help="Source prefix (folder) in the bucket")
    parser.add_argument("destination_prefix", help="Destination prefix (folder) in the bucket")
    parser.add_argument("file_extension", help="File extension to filter (e.g., .txt)")
    parser.add_argument("--dry-run", action="store_true", help="Perform a dry run without copying files")
    
    args = parser.parse_args()
    
    # Configure logging
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    
    # Ensure the file extension starts with a dot
    if not args.file_extension.startswith('.'):
        args.file_extension = '.' + args.file_extension
    
    copy_s3_objects(args.bucket_name, args.source_prefix, args.destination_prefix, args.file_extension, args.dry_run)


# Usage:
# python s3_flat_copy_by_extension.py my-bucket source-folder destination-folder .txt --dry-run