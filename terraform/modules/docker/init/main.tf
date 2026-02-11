# 初期イメージとしてhello world webserverコンテナをpushする
# (Cloud Runで動作するコンテナが必須であるため)

resource "docker_image" "hello_world" {
  name = "crccheck/hello-world:latest"

  lifecycle {
    ignore_changes = all
  }
}

##############
# Frontend Repository Setup
##############
resource "docker_tag" "frontend_tag_latest" {
  source_image = docker_image.hello_world.image_id
  target_image = "${var.frontend_repo_url}:latest"

  lifecycle {
    ignore_changes = all
  }
}

resource "docker_tag" "frontend_tag_init" {
  source_image = docker_image.hello_world.image_id
  target_image = "${var.frontend_repo_url}:init"

  lifecycle {
    ignore_changes = all
  }
}

resource "docker_registry_image" "frontend_push_latest" {
  name          = docker_tag.frontend_tag_latest.target_image
  keep_remotely = true

  lifecycle {
    ignore_changes = all
  }
}

resource "docker_registry_image" "frontend_push_init" {
  name          = docker_tag.frontend_tag_init.target_image
  keep_remotely = true

  lifecycle {
    ignore_changes = all
  }
}

##############
# Backend Repository Setup
##############
resource "docker_tag" "backend_tag_latest" {
  source_image = docker_image.hello_world.image_id
  target_image = "${var.backend_repo_url}:latest"

  lifecycle {
    ignore_changes = all
  }
}

resource "docker_tag" "backend_tag_init" {
  source_image = docker_image.hello_world.image_id
  target_image = "${var.backend_repo_url}:init"

  lifecycle {
    ignore_changes = all
  }
}

resource "docker_registry_image" "backend_push_latest" {
  name          = docker_tag.backend_tag_latest.target_image
  keep_remotely = true

  lifecycle {
    ignore_changes = all
  }
}

resource "docker_registry_image" "backend_push_init" {
  name          = docker_tag.backend_tag_init.target_image
  keep_remotely = true

  lifecycle {
    ignore_changes = all
  }
}
