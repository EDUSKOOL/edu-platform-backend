import os
import boto3
from botocore.exceptions import BotoCoreError, NoCredentialsError
from app.core.config import settings

_session = None

def _get_client():
    global _session
    if _session is None:
        _session = boto3.session.Session(
            aws_access_key_id=settings.aws_access_key_id or os.getenv('AWS_ACCESS_KEY_ID'),
            aws_secret_access_key=settings.aws_secret_access_key or os.getenv('AWS_SECRET_ACCESS_KEY'),
            region_name=settings.aws_region or os.getenv('AWS_REGION', 'us-east-1')
        )
    return _session.client('s3')


def upload_fileobj(fileobj, key: str) -> str | None:
    bucket = settings.s3_bucket or os.getenv('S3_BUCKET')
    if not bucket:
        return None
    client = _get_client()
    try:
        client.upload_fileobj(fileobj, bucket, key, ExtraArgs={'ACL': 'public-read'})
        return f"https://{bucket}.s3.amazonaws.com/{key}"
    except (BotoCoreError, NoCredentialsError):
        return None
