#!/usr/bin/env bash
set -euo pipefail

hostname="your-db-host.example.com"
cluster_name="webservice-cluster"
task_id="<TASK_ID>"
container_name="dbdebug"
# NOTE: do NOT commit real passwords. Replace with a secret injection mechanism.
password="CHANGE_ME"

# DROP TABLES
echo "Dropping tables..."
# Escape password carefully so parentheses and special chars stay intact
escaped_pass=$(printf '%q' "$password")

# SQL to execute
sql="USE app_database; \
SET FOREIGN_KEY_CHECKS = 0; \
DROP TABLE IF EXISTS alembic_version, building_project_relation, buildings, \
diagram_element_relation, diagram_figure_relation, diagram_floor_relation, \
diagram_room_relation, diagrams, drawings, element_figure_relation, \
element_room_relation, elements, figures, files, floor_room_relation, floors, \
folders, generations, project_user_relation, projects, rooms, user_folder_relation, users; \
SET FOREIGN_KEY_CHECKS = 1;"

aws ecs execute-command \
  --cluster "$cluster_name" \
  --task "$task_id" \
  --container "$container_name" \
  --interactive \
  --command "/bin/sh -c 'mysql -h \"$hostname\" -u app_user -p$escaped_pass -e \"$sql\"'"

echo "Done."