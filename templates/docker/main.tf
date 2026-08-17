terraform{
    required_providers{
        docker = {
            source = "kreuzwerker/docker"
        }
    }
}

variable "container_name"{
    type = string
}
variable "image_name"{
    type = string
}
variable "internal_port"{
    type = number
    default = 80
}
variable "external_port"{
    type = number
    default = 8080
}

variable "env_vars" {
  type    = list(string)
  default = []
}
variable "volumes" {
  type = list(object({
    host_path      = string
    container_path = string
  }))
  default = []
}
variable "build_path" {
  type    = string
  default = ""
}


resource "docker_image" "app_image" {
  name         = var.image_name
  keep_locally = true

  dynamic "build" {
    for_each = var.build_path != "" ? [var.build_path] : []
    content {
      context = build.value
    }
  }
}



resource "docker_container" "app_container"{
    name = var.container_name
    image = docker_image.app_image.image_id
    env   = var.env_vars

    ports{
        internal = var.internal_port
        external = var.external_port
    }
    dynamic "volumes" {
    for_each = var.volumes
    content {
      host_path      = volumes.value.host_path
      container_path = volumes.value.container_path
    }
  }
}

output "container_id" {
  value = docker_container.app_container.id
}

output "container_name" {
  value = docker_container.app_container.name
}

output "external_port" {
  value = var.external_port
}


