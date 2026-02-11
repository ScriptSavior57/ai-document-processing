output "bucket_names" {
    value = [
        aws_s3_bucket.pdf_files.id,
        aws_s3_bucket.inference_results.id,
        aws_s3_bucket.model_jsons.id
    ]
}
