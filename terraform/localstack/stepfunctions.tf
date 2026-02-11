# Step Functions IAMロール
resource "aws_iam_role" "stepfunctions_role" {
  name = "${var.step_function_name}-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "states.amazonaws.com"
        }
      }
    ]
  })

  tags = {
    Name        = "${var.step_function_name}-role"
    Environment = local.environment
    Project     = local.project
    ManagedBy   = "terraform"
  }
}

# Step Functions実行ポリシー
resource "aws_iam_role_policy" "stepfunctions_policy" {
  name = "${var.step_function_name}-policy"
  role = aws_iam_role.stepfunctions_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "sqs:SendMessage"
        ]
        Resource = aws_sqs_queue.batch_sqs.arn
      },
      {
        Effect = "Allow"
        Action = [
          "batch:SubmitJob",
          "batch:DescribeJobs",
          "batch:TerminateJob"
        ]
        Resource = "*"
      }
    ]
  })
}

# Batch5 Processing Pipeline
resource "aws_sfn_state_machine" "batch5_pipeline" {
  name     = "${var.step_function_name}-batch5"
  role_arn = aws_iam_role.stepfunctions_role.arn

  definition = jsonencode({
    Comment = "Batch 5 processing pipeline with SQS notifications"
    StartAt = "SendStartNotification"
    
    States = {
      SendStartNotification = {
        Type = "Task"
        Resource = "arn:aws:states:::sqs:sendMessage"
        Parameters = {
          QueueUrl = aws_sqs_queue.batch_sqs.url
          MessageBody = {
            "generate_id.$" = "$.generation_id"
            "batch_code" = "batch_5"
            "type" = "start"
            "message" = "Batch 5 processing started"
          }
        }
        Next = "RunBatch5"
        ResultPath = "$.sqs_result"
      }
      
      RunBatch5 = {
        Type = "Task"
        Resource = "arn:aws:states:::batch:submitJob.sync"
        Parameters = {
          JobName = "batch5-job"
          JobQueue = aws_batch_job_queue.main.arn
          JobDefinition = aws_batch_job_definition.batch5.arn
          Parameters = {
            "project_id.$" = "$.project_id"
            "generation_id.$" = "$.generation_id"
          }
          ContainerOverrides = {
            Command = [
              "python",
              "batch/job.py",
              "batch5",
              "Ref::project_id",
              "Ref::generation_id"
            ]
          }
        }
        Catch = [{
          ErrorEquals = ["States.ALL"]
          Next = "SendFailNotification"
          ResultPath = "$.error_info"
        }]
        Next = "SendSuccessNotification"
        ResultPath = "$.batch_result"
      }
      
      SendSuccessNotification = {
        Type = "Task"
        Resource = "arn:aws:states:::sqs:sendMessage"
        Parameters = {
          QueueUrl = aws_sqs_queue.batch_sqs.url
          MessageBody = {
            "generate_id.$" = "$.generation_id"
            "batch_code" = "batch_5"
            "type" = "success"
            "message" = "Batch 5 processing completed successfully"
          }
        }
        End = true
      }
      
      SendFailNotification = {
        Type = "Task"
        Resource = "arn:aws:states:::sqs:sendMessage"
        Parameters = {
          QueueUrl = aws_sqs_queue.batch_sqs.url
          MessageBody = {
            "generate_id.$" = "$.generation_id"
            "batch_code" = "batch_5"
            "type" = "fail"
            "message.$" = "$.error_info.Cause"
          }
        }
        End = true
      }
    }
  })

  tags = {
    Name        = "${var.step_function_name}-batch5"
    Environment = local.environment
    Project     = local.project
    ManagedBy   = "terraform"
  }
}

# Output Step Function ARN for backend use
output "batch5_pipeline_arn" {
  value = aws_sfn_state_machine.batch5_pipeline.arn
  description = "ARN of the Batch 5 processing pipeline"
} 