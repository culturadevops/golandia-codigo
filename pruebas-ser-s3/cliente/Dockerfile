# El mismo cliente S3 para los dos: boto3 (el SDK de AWS para Python), ni de MinIO ni de Garage.
FROM python:3.13-slim
RUN pip install --no-cache-dir boto3==1.40.* && python -c "import boto3;print(boto3.__version__)"
COPY cliente.py /cliente.py
