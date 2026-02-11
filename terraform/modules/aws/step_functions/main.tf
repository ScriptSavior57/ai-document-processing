## CloudWatch Log Group for Step Functions
resource "aws_cloudwatch_log_group" "step_functions_log_group" {
  name              = "/aws/stepfunctions/batch-workflow"
  retention_in_days = 30

  #tags = var.tags
}

# Step Functions状態マシン定義
resource "aws_sfn_state_machine" "batch_workflow" {
  name     = "batch-workflow"
  role_arn = var.step_functions_role_arn

  definition = jsonencode({
    Comment = "AWS Batch workflow with all state management issues fixed"
    StartAt = "Set Variable"
    States = {
      "Set Variable" = {
        Type = "Pass"
        Next = "ParallelBatchJobs"
        Parameters = {
          "job_id.$"       = "$.job_id"
          "generation_id.$" = "$.generation_id"
        }
      }
      ParallelBatchJobs = {
        Type       = "Parallel"
        Next       = "SQS send Batch04 Execution"
        ResultPath = "$.parallel_output"
        Branches = [
          ################
          # Parallel job Batch01
          ################
          {
            StartAt = "SQS send Batch01 Execution"
            States = {
              "SQS send Batch01 Execution" = {
                Type     = "Task"
                Resource = "arn:aws:states:::sqs:sendMessage"
                Parameters = {
                  QueueUrl = var.sqs_main_queue_url
                  MessageBody = {
                    type            = "TRIGGERED"
                    batch_code      = "batch_1"
                    message         = "バッチ処理を開始しました"
                    "generate_id.$" = "$.generation_id"
                  }
                }
                Next       = "Batch01-${local.batch_container_info["1"].name}"
                ResultPath = null
              }
              "Batch01-${local.batch_container_info["1"].name}" = {
                Type     = "Task"
                Resource = "arn:aws:states:::batch:submitJob.sync"
                Parameters = {
                  "JobName.$"   = "States.Format('batch01-job-{}', $$.Execution.Name)"
                  JobDefinition = local.batch_container_info["1"].job_def_arn
                  JobQueue      = local.batch_container_info["1"].job_queue_arn
                  ContainerOverrides = {
                    "Command.$" = "States.Array('uv', 'run', 'run.py', '-i', $.job_id)"
                  }
                }
                Next       = "SQS send Batch01 Succeed"
                ResultPath = null
                Catch = [
                  {
                    ErrorEquals = ["States.ALL"]
                    Next        = "SQS send Batch01 Failed"
                    ResultPath  = "$.error_info"
                  }
                ]
              }
              "SQS send Batch01 Succeed" = {
                Type     = "Task"
                Resource = "arn:aws:states:::sqs:sendMessage"
                Parameters = {
                  QueueUrl = var.sqs_main_queue_url
                  MessageBody = {
                    type            = "success"
                    batch_code      = "batch_1"
                    message         = "バッチの実行に成功しました"
                    "generate_id.$" = "$.generation_id"
                  }
                }
                End        = true
                ResultPath = null
              }
              "SQS send Batch01 Failed" = {
                Type     = "Task"
                Resource = "arn:aws:states:::sqs:sendMessage"
                Parameters = {
                  QueueUrl = var.sqs_main_queue_url
                  MessageBody = {
                    type            = "fail"
                    batch_code      = "batch_1"
                    "message.$"     = "$.error_info.Cause"
                    "generate_id.$" = "$.generation_id"
                  }
                }
                Next       = "FailInBranch1"
                ResultPath = null
              }
              "FailInBranch1" = {
                Type  = "Fail"
                Error = "BatchJobFailedInBranch1"
                Cause = "A batch job in parallel branch 1 failed."
              }
            }
          },
          ################
          # Parallel job Batch02
          ################
          {
            StartAt = "SQS send Batch02 Execution"
            States = {
              "SQS send Batch02 Execution" = {
                Type     = "Task"
                Resource = "arn:aws:states:::sqs:sendMessage"
                Parameters = {
                  QueueUrl = var.sqs_main_queue_url
                  MessageBody = {
                    type            = "TRIGGERED"
                    batch_code      = "batch_2"
                    message         = "バッチ処理を開始しました"
                    "generate_id.$" = "$.generation_id"
                  }
                }
                Next       = "Batch02-${local.batch_container_info["2"].name}"
                ResultPath = null
              }
              "Batch02-${local.batch_container_info["2"].name}" = {
                Type     = "Task"
                Resource = "arn:aws:states:::batch:submitJob.sync"
                Parameters = {
                  "JobName.$"   = "States.Format('batch02-job-{}', $$.Execution.Name)"
                  JobDefinition = local.batch_container_info["2"].job_def_arn
                  JobQueue      = local.batch_container_info["2"].job_queue_arn
                  ContainerOverrides = {
                    "Command.$" = "States.Array('uv', 'run', 'run.py', '-i', $.job_id)"
                  }
                }
                Next       = "SQS send Batch02 Succeed"
                ResultPath = null
                Catch = [
                  {
                    ErrorEquals = ["States.ALL"]
                    Next        = "SQS send Batch02 Failed"
                    ResultPath  = "$.error_info"
                  }
                ]
              }
              "SQS send Batch02 Succeed" = {
                Type     = "Task"
                Resource = "arn:aws:states:::sqs:sendMessage"
                Parameters = {
                  QueueUrl = var.sqs_main_queue_url
                  MessageBody = {
                    type            = "success"
                    batch_code      = "batch_2"
                    message         = "バッチの実行に成功しました"
                    "generate_id.$" = "$.generation_id"
                  }
                }
                End        = true
                ResultPath = null
              }
              "SQS send Batch02 Failed" = {
                Type     = "Task"
                Resource = "arn:aws:states:::sqs:sendMessage"
                Parameters = {
                  QueueUrl = var.sqs_main_queue_url
                  MessageBody = {
                    type            = "fail"
                    batch_code      = "batch_2"
                    "message.$"     = "$.error_info.Cause"
                    "generate_id.$" = "$.generation_id"
                  }
                }
                Next       = "FailInBranch2"
                ResultPath = null
              }
              "FailInBranch2" = {
                Type  = "Fail"
                Error = "BatchJobFailedInBranch2"
                Cause = "A batch job in parallel branch 2 failed."
              }
            }
          },
          ################
          # Parallel job Batch03
          ################
          {
            StartAt = "SQS send Batch03 Execution"
            States = {
              "SQS send Batch03 Execution" = {
                Type     = "Task"
                Resource = "arn:aws:states:::sqs:sendMessage"
                Parameters = {
                  QueueUrl = var.sqs_main_queue_url
                  MessageBody = {
                    type            = "TRIGGERED"
                    batch_code      = "batch_3"
                    message         = "バッチ処理を開始しました"
                    "generate_id.$" = "$.generation_id"
                  }
                }
                Next       = "Batch03-${local.batch_container_info["3"].name}"
                ResultPath = null
              }
              "Batch03-${local.batch_container_info["3"].name}" = {
                Type     = "Task"
                Resource = "arn:aws:states:::batch:submitJob.sync"
                Parameters = {
                  "JobName.$"   = "States.Format('batch03-job-{}', $$.Execution.Name)"
                  JobDefinition = local.batch_container_info["3"].job_def_arn
                  JobQueue      = local.batch_container_info["3"].job_queue_arn
                  ContainerOverrides = {
                    "Command.$" = "States.Array('uv', 'run', 'run.py', '-i', $.job_id)"
                  }
                }
                Next       = "SQS send Batch03 Succeed"
                ResultPath = null
                Catch = [
                  {
                    ErrorEquals = ["States.ALL"]
                    Next        = "SQS send Batch03 Failed"
                    ResultPath  = "$.error_info"
                  }
                ]
              }
              "SQS send Batch03 Succeed" = {
                Type     = "Task"
                Resource = "arn:aws:states:::sqs:sendMessage"
                Parameters = {
                  QueueUrl = var.sqs_main_queue_url
                  MessageBody = {
                    type            = "success"
                    batch_code      = "batch_3"
                    message         = "バッチの実行に成功しました"
                    "generate_id.$" = "$.generation_id"
                  }
                }
                End        = true
                ResultPath = null
              }
              "SQS send Batch03 Failed" = {
                Type     = "Task"
                Resource = "arn:aws:states:::sqs:sendMessage"
                Parameters = {
                  QueueUrl = var.sqs_main_queue_url
                  MessageBody = {
                    type            = "fail"
                    batch_code      = "batch_3"
                    "message.$"     = "$.error_info.Cause"
                    "generate_id.$" = "$.generation_id"
                  }
                }
                Next       = "FailInBranch3"
                ResultPath = null
              }
              "FailInBranch3" = {
                Type  = "Fail"
                Error = "BatchJobFailedInBranch3"
                Cause = "A batch job in parallel branch 3 failed."
              }
            }
          }
        ]
      }

      ################
      # Serial job Batch04
      ################
      "SQS send Batch04 Execution" = {
        Type     = "Task"
        Resource = "arn:aws:states:::sqs:sendMessage"
        Parameters = {
          QueueUrl = var.sqs_main_queue_url
          MessageBody = {
            type            = "TRIGGERED"
            batch_code      = "batch_4"
            message         = "バッチ処理を開始しました"
            "generate_id.$" = "$.generation_id"
          }
        }
        Next       = "Batch04-${local.batch_container_info["4"].name}"
        ResultPath = null
      }
      "Batch04-${local.batch_container_info["4"].name}" = {
        Type     = "Task"
        Resource = "arn:aws:states:::batch:submitJob.sync"
        Parameters = {
          "JobName.$"   = "States.Format('batch04-job-{}', $$.Execution.Name)"
          JobDefinition = local.batch_container_info["4"].job_def_arn
          JobQueue      = local.batch_container_info["4"].job_queue_arn
          ContainerOverrides = {
            "Command.$" = "States.Array('uv', 'run', 'run.py', '-i', $.job_id)"
          }
        }
        Next       = "SQS send Batch04 Succeed"
        ResultPath = null
        Catch = [
          {
            ErrorEquals = ["States.ALL"]
            Next        = "SQS send Batch04 Failed"
            ResultPath  = "$.error_info"
          }
        ]
      }
      "SQS send Batch04 Succeed" = {
        Type     = "Task"
        Resource = "arn:aws:states:::sqs:sendMessage"
        Parameters = {
          QueueUrl = var.sqs_main_queue_url
          MessageBody = {
            type            = "success"
            batch_code      = "batch_4"
            message         = "バッチの実行に成功しました"
            "generate_id.$" = "$.generation_id"
          }
        }
        Next       = "SQS send Batch05 Execution"
        ResultPath = null
      }
      "SQS send Batch04 Failed" = {
        Type     = "Task"
        Resource = "arn:aws:states:::sqs:sendMessage"
        Parameters = {
          QueueUrl = var.sqs_main_queue_url
          MessageBody = {
            type            = "fail"
            batch_code      = "batch_4"
            "message.$"     = "$.error_info.Cause"
            "generate_id.$" = "$.generation_id"
          }
        }
        Next       = "WorkflowFailed"
        ResultPath = null
      }

      ################
      # Serial job Batch05
      ################
      "SQS send Batch05 Execution" = {
        Type     = "Task"
        Resource = "arn:aws:states:::sqs:sendMessage"
        Parameters = {
          QueueUrl = var.sqs_main_queue_url
          MessageBody = {
            type            = "TRIGGERED"
            batch_code      = "batch_5"
            message         = "バッチ処理を開始しました"
            "generate_id.$" = "$.generation_id"
          }
        }
        Next       = "Batch05-${local.batch_container_info["5"].name}"
        ResultPath = null
      }
      "Batch05-${local.batch_container_info["5"].name}" = {
        Type     = "Task"
        Resource = "arn:aws:states:::batch:submitJob.sync"
        Parameters = {
          "JobName.$"   = "States.Format('batch05-job-{}', $$.Execution.Name)"
          JobDefinition = local.batch_container_info["5"].job_def_arn
          JobQueue      = local.batch_container_info["5"].job_queue_arn
          ContainerOverrides = {
            "Command.$" = "States.Array('python', 'batch/job.py', 'batch5', $.job_id, $.generation_id)"
          }
        }
        Next       = "SQS send Batch05 Succeed"
        ResultPath = null
        Catch = [
          {
            ErrorEquals = ["States.ALL"]
            Next        = "SQS send Batch05 Failed"
            ResultPath  = "$.error_info"
          }
        ]
      }
      "SQS send Batch05 Succeed" = {
        Type     = "Task"
        Resource = "arn:aws:states:::sqs:sendMessage"
        Parameters = {
          QueueUrl = var.sqs_main_queue_url
          MessageBody = {
            type            = "success"
            batch_code      = "batch_5"
            message         = "バッチの実行に成功しました"
            "generate_id.$" = "$.generation_id"
          }
        }
        End        = true
        ResultPath = null
      }
      "SQS send Batch05 Failed" = {
        Type     = "Task"
        Resource = "arn:aws:states:::sqs:sendMessage"
        Parameters = {
          QueueUrl = var.sqs_main_queue_url
          MessageBody = {
            type            = "fail"
            batch_code      = "batch_5"
            "message.$"     = "$.error_info.Cause"
            "generate_id.$" = "$.generation_id"
          }
        }
        Next       = "WorkflowFailed"
        ResultPath = null
      }
      "WorkflowFailed" = {
        Type  = "Fail"
        Error = "BatchJobFailed"
        Cause = "A batch job failed, causing the entire workflow to fail."
      }
    }
  })

  logging_configuration {
    log_destination        = "${aws_cloudwatch_log_group.step_functions_log_group.arn}:*"
    include_execution_data = var.include_execution_data
    level                  = var.log_level
  }

  #tags = var.tags
}
