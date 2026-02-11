import boto3
import botocore.exceptions


def start_batch5():
    batch = boto3.client('batch', region_name='ap-northeast-1')

    try:
        response = batch.submit_job(
            jobName='db-importer-job',
            jobQueue='arn:aws:batch:ap-northeast-1:109736156248:job-queue/fargate-job-queue',
            jobDefinition='arn:aws:batch:ap-northeast-1:109736156248:job-definition/fargate-job-db-importer:2'
        )
        job_id = response['jobId']
        print(f"[✅] db-importer job started: {job_id}")
        return job_id

    except botocore.exceptions.ClientError as e:
        print(f"[❌] AWS Batch job submission failed: {e.response['Error']['Message']}")
        return None
    except Exception as e:
        print(f"[❌] Unexpected error: {str(e)}")
        return None

if __name__ == "__main__":
    start_batch5()
