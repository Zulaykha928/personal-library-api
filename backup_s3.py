import os
import sqlite3
import tempfile
import boto3

def backup_to_s3():
    bucket = os.environ['LIBRARY_BUCKET']
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, 'library.db')
        with sqlite3.connect('library.db') as source, sqlite3.connect(path) as target:
            source.backup(target)
        boto3.client('s3').upload_file(path, bucket, 'library.db')
    print('Database backed up to S3')

if __name__ == '__main__':
    backup_to_s3()
