from minio import Minio
from minio.error import S3Error
from datetime import timedelta
import mimetypes
import os

def main():
    client = Minio(
        "minio.ebilpaul.store",
        access_key="admin",
        secret_key="supersecret",
        secure=True
    )

    source_file = "test-file.txt"           # Local file to upload
    bucket_name = "python-test-bucket"   # Bucket name (all lowercase)
    destination_file = os.path.basename(source_file)  # Use the original file name

    # Automatically detect MIME type
    content_type, _ = mimetypes.guess_type(source_file)
    if content_type is None:
        content_type = "application/octet-stream"  # Fallback

    try:
        # Create bucket if it doesn't exist
        if not client.bucket_exists(bucket_name):
            client.make_bucket(bucket_name)
            print(f"Created bucket '{bucket_name}'")
        else:
            print(f"Bucket '{bucket_name}' already exists")

        # Upload file
        client.fput_object(bucket_name, destination_file, source_file)
        print(f"{source_file} uploaded as '{destination_file}'")

        # Generate a presigned URL valid for 1 hour, inline display
        presigned_url = client.get_presigned_url(
            "GET",
            bucket_name,
            destination_file,
            expires=timedelta(hours=1),
            response_headers={
                "response-content-disposition": "inline",
                "response-content-type": content_type
            }
        )
        print("Presigned URL (inline display):", presigned_url)

    except S3Error as e:
        print("Error:", e)

if __name__ == "__main__":
    main()
