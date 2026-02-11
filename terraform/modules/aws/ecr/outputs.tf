output "batch_repos" {
    value = {
        for repo in aws_ecr_repository.batch_repositories:
        repo.id => repo
    }
}

output "cicd_target_repo" {
    value = [
        aws_ecr_repository.frontend_repository.arn,
        aws_ecr_repository.backend_repository.arn,
        aws_ecr_repository.batch_repositories["db-importer"].arn
    ]
}

output "frontend_repo_url" {
    value = aws_ecr_repository.frontend_repository.repository_url
}

output "backend_repo_url" {
    value = aws_ecr_repository.backend_repository.repository_url
}