# Element Batch Job

This directory contains batch jobs for the document analysis application.

## Job Description

The `job.py` file is a batch job that queries all elements from the database and prints them. This can be used as a template for creating more complex batch jobs.

## Batch 5: Database Import Job

Batch 5 is the final step in the AI-based data extraction pipeline. It imports structured JSON data (output from the new directory structure) into the database and updates the generation status.

### Usage

```bash
# Using docker-compose
docker-compose -f batch/docker-compose.yml run batch batch/job.py batch5 <project_id> <generation_id>

# Using direct Python (if running locally)
python batch/job.py batch5 <project_id> <generation_id>
```

### Example

```bash
docker-compose -f batch/docker-compose.yml run batch batch/job.py batch5 "P00001" "G12345"
```

### What Batch 5 Does

1. **Updates Generation Status**: Sets batch_5_status to "TRIGGERED" at the start
2. **Imports Structured Data**: Reads JSON files from S3 paths `{project_id}/extracted/` and `{project_id}/relations/`
3. **Database Import**: Imports data into appropriate tables:
   - Drawings
   - Floors  
   - Rooms
   - Elements
   - Figures
   - Relations (drawing-floor, drawing-room, drawing-element, drawing-figure, floor-room, element-room, element-figure)
4. **Status Updates**: 
   - Sets batch_5_status to "SUCCESS" if all imports succeed
   - Sets batch_5_status to "FAIL" if any import fails

### Data Sources

Batch 5 expects structured JSON data in S3 at the following paths:
```
{project_id}/extracted/drawings/
{project_id}/extracted/figures/
{project_id}/extracted/floors/
{project_id}/extracted/rooms/
{project_id}/extracted/elements/
{project_id}/relations/drawings_to_floors/
{project_id}/relations/drawings_to_rooms/
{project_id}/relations/drawings_to_figures/
{project_id}/relations/drawings_to_elements/
{project_id}/relations/floors_to_rooms/
{project_id}/relations/rooms_to_elements/
{project_id}/relations/figures_to_elements/
```

The JSON files should contain data in the same format as used by the existing migration scripts (scriptB output).

### Error Handling

- All operations are wrapped in try-catch blocks
- Database transactions are properly committed or rolled back
- Generation status is always updated (SUCCESS or FAIL)
- Detailed logging is provided for debugging

### Integration with Batch 4

In production, Batch 4 (model-structurer) will trigger Batch 5 automatically by calling:
```
python batch/job.py batch5 <project_id> <generation_id>
```

## Environment Files

The batch jobs use environment files for configuration. The system will try to load environment variables from these files in the following order:

1. `.env.batch.local` - For local development
2. `.env.batch.dev` - For development server
3. `.env.batch` - Generic fallback
4. `.env` - Final fallback

You should create at least one of these files in the `apps/backend` directory. The recommended approach is to copy `.env.batch.example` to `.env.batch.local` and modify it for your environment:

```bash
cp .env.batch.example .env.batch.local
```

## Running the Job

### Using Docker

The batch job has its own docker-compose.yml file in this directory, but it connects to the same database as the main application using a shared Docker network.

```bash
# Make sure the main application is running first (this creates the shared network)
cd ../
docker-compose -f docker-compose.dev.yml up -d

# Then run the batch job
cd batch/
docker-compose up
```

This will:
- Connect to the existing network named "backend-network" created by the main application
- Use MySQL running in the main application's docker-compose
- Run the `job.py` script and display output in the terminal

You should see the output directly in your terminal when the job executes.

To run a different batch job, you can override the command:

```bash
docker-compose run batch batch/my_other_job.py
```

> **IMPORTANT:** Do not add `python` before the script path when using `docker-compose run`. The entrypoint script already handles this.

### Viewing Job Output

When you run the batch job using `docker-compose up`, you'll see the output directly in your terminal. The script prints information about elements found in the database.

If you want more detailed output, you can modify the job.py file to include additional print statements. Any changes to job.py will be available when you run the container.

### Running Locally

If you prefer to run the job without Docker:

1. Make sure your backend environment is set up
2. Navigate to the backend directory:

```bash
cd ../
```

3. Run the job using Poetry:

```bash
poetry run python batch/job.py
```

## Environment Variables

The job uses the following environment variables from the `.env.batch.local` file:

- `MYSQL_HOST`: Database host (default: mysql)
- `MYSQL_PORT`: Database port (default: 3306)
- `MYSQL_USER`: Database user
- `MYSQL_PASSWORD`: Database password
- `MYSQL_DATABASE`: Database name
- `AWS_ACCESS_KEY_ID`: AWS access key for S3
- `AWS_SECRET_ACCESS_KEY`: AWS secret key for S3
- `AWS_S3_BUCKET_PDF_FILES`: S3 bucket name for PDF files
- `AWS_S3_BUCKET_STRUCTURED_DATA`: S3 bucket name for structured data
- `AWS_ENDPOINT_URL`: S3 endpoint URL (for localstack)
- `AWS_REGION`: AWS region

## Creating New Batch Jobs

To create a new batch job:

1. Create a new Python file in this directory
2. Import necessary models and services
3. Run it using the docker-compose command shown above

## Scheduling Jobs

For scheduling, you can:

1. Use Kubernetes CronJobs
2. Set up cron on your server
3. Use a workflow orchestration tool like Airflow

### Running Specific Jobs

The batch system now supports multiple job types. You can specify which job to run by providing arguments:

#### Using Named Services

For convenience, the docker-compose.yml includes pre-configured services for common tasks:

```bash
# Batch 5: Database Import (db-importer)
# Import structured JSON data from batch 4 into database
docker-compose -f batch/docker-compose.yml run batch5 python batch/job.py batch5 <project_id> <generation_id>
docker-compose -f batch/docker-compose.yml run db-importer python batch/job.py batch5 <project_id> <generation_id>

# Example:
docker-compose -f batch/docker-compose.yml run batch5 python batch/job.py batch5 P00001 G12345

# Drawing upload to S3
docker-compose -f batch/docker-compose.yml up drawing-upload

# Drawing migration from S3 to database
docker-compose -f batch/docker-compose.yml up drawing-migrate

# Floor upload to S3
docker-compose -f batch/docker-compose.yml up floor-upload

# Floor migration from S3 to database
docker-compose -f batch/docker-compose.yml up floor-migrate

# Room upload to S3
docker-compose -f batch/docker-compose.yml up room-upload

# Room migration from S3 to database
docker-compose -f batch/docker-compose.yml up room-migrate

# Figure upload to S3
docker-compose -f batch/docker-compose.yml up figure-upload

# Figure migration from S3 to database
docker-compose -f batch/docker-compose.yml up figure-migrate

# Element upload to S3
docker-compose -f batch/docker-compose.yml up element-upload

# Element migration from S3 to database
docker-compose -f batch/docker-compose.yml up element-migrate

# Drawing-Floor relation upload to S3
docker-compose -f batch/docker-compose.yml up drawing-floor-upload

# Drawing-Floor relation migration from S3 to database
docker-compose -f batch/docker-compose.yml up drawing-floor-migrate

# Drawing-Room relation upload to S3
docker-compose -f batch/docker-compose.yml up drawing-room-upload

# Drawing-Room relation migration from S3 to database
docker-compose -f batch/docker-compose.yml up drawing-room-migrate

# Drawing-Element relation upload to S3
docker-compose -f batch/docker-compose.yml up drawing-element-upload

# Drawing-Element relation migration from S3 to database
docker-compose -f batch/docker-compose.yml up drawing-element-migrate

# Drawing-Figure relation upload to S3
docker-compose -f batch/docker-compose.yml up drawing-figure-upload

# Drawing-Figure relation migration from S3 to database
docker-compose -f batch/docker-compose.yml up drawing-figure-migrate

# Drawing-Element relation upload to S3
docker-compose -f batch/docker-compose.yml up drawing-element-upload

# Drawing-Element relation migration from S3 to database
docker-compose -f batch/docker-compose.yml up drawing-element-migrate

# Floor-Room relation upload to S3
docker-compose -f batch/docker-compose.yml up floor-room-upload

# Floor-Room relation migration from S3 to database
docker-compose -f batch/docker-compose.yml up floor-room-migrate

# Element-Figure relation upload to S3
docker-compose -f batch/docker-compose.yml up element-figure-upload

# Element-Figure relation migration from S3 to database
docker-compose -f batch/docker-compose.yml up element-figure-migrate

# Element-Room relation upload to S3
docker-compose -f batch/docker-compose.yml up element-room-upload

# Element-Room relation migration from S3 to database
docker-compose -f batch/docker-compose.yml up element-room-migrate
```

#### Using the General Batch Service

You can also use the main batch service and specify the job type and operation:

```bash
# Batch 5: Database Import
docker-compose -f batch/docker-compose.yml run batch batch/job.py batch5 <project_id> <generation_id>

# Example:
docker-compose -f batch/docker-compose.yml run batch batch/job.py batch5 P00001 G12345

# Drawing upload
docker-compose -f batch/docker-compose.yml run batch batch/job.py drawing upload

# Drawing migration
docker-compose -f batch/docker-compose.yml run batch batch/job.py drawing migrate

# Floor upload
docker-compose -f batch/docker-compose.yml run batch batch/job.py floor upload

# Floor migration
docker-compose -f batch/docker-compose.yml run batch batch/job.py floor migrate

# Room upload
docker-compose -f batch/docker-compose.yml run batch batch/job.py room upload

# Room migration
docker-compose -f batch/docker-compose.yml run batch batch/job.py room migrate

# Figure upload
docker-compose -f batch/docker-compose.yml run batch batch/job.py figure upload

# Figure migration
docker-compose -f batch/docker-compose.yml run batch batch/job.py figure migrate

# Element upload
docker-compose -f batch/docker-compose.yml run batch batch/job.py element upload

# Element migration
docker-compose -f batch/docker-compose.yml run batch batch/job.py element migrate

# Drawing-Floor relation upload
docker-compose -f batch/docker-compose.yml run batch batch/job.py drawing-floor upload

# Drawing-Floor relation migration
docker-compose -f batch/docker-compose.yml run batch batch/job.py drawing-floor migrate

# Drawing-Room relation upload
docker-compose -f batch/docker-compose.yml run batch batch/job.py drawing-room upload

# Drawing-Room relation migration
docker-compose -f batch/docker-compose.yml run batch batch/job.py drawing-room migrate

# Drawing-Figure relation upload
docker-compose -f batch/docker-compose.yml run batch batch/job.py drawing-figure upload

# Drawing-Figure relation migration
docker-compose -f batch/docker-compose.yml run batch batch/job.py drawing-figure migrate

# Drawing-Element relation upload
docker-compose -f batch/docker-compose.yml run batch batch/job.py drawing-element upload

# Drawing-Element relation migration
docker-compose -f batch/docker-compose.yml run batch batch/job.py drawing-element migrate

# Floor-Room relation upload
docker-compose -f batch/docker-compose.yml run batch batch/job.py floor-room upload

# Floor-Room relation migration
docker-compose -f batch/docker-compose.yml run batch batch/job.py floor-room migrate

# Element-Room relation upload
docker-compose -f batch/docker-compose.yml run batch batch/job.py element-room upload

# Element-Room relation migration
docker-compose -f batch/docker-compose.yml run batch batch/job.py element-room migrate
```

> **IMPORTANT:** Notice that we don't include `python` in the command when using `docker-compose run`. The entrypoint script in the Docker container already handles adding the Python interpreter.

By default, if you just run a job type without a second argument, it will perform the migration operation:

```bash
docker-compose -f batch/docker-compose.yml run batch batch/job.py drawing
# Equivalent to: batch/job.py drawing migrate
```

## Figure Migration

The figure migration process consists of two scripts:

1. **scriptA.py**: Uploads figure JSON files from local to S3
   - Located in `batch/figure/scriptA.py`
   - Takes figure JSON files from `batch/files/extracted/figures/` directory
   - Uploads them to S3 following the pattern: `{DATE_PREFIX}/{PROJECT_ID}/extracted/figures/{figure_id}.json`

2. **scriptB.py**: Migrates figures from S3 to the database
   - Located in `batch/figure/scriptB.py`
   - Fetches figure JSON files from S3
   - Converts non-UUID IDs to UUIDs if needed
   - Creates or updates figure records in the database
   
The figure JSON files contain structured data with columns, records, and other metadata that are stored in the database using JSON fields. 

## Drawing-Floor Relation Migration

The drawing-floor relation migration process consists of two scripts:

1. **scriptA.py**: Uploads drawing-to-floor relation JSON files from local to S3
   - Located in `batch/drawing_floor/scriptA.py`
   - Takes relation JSON files from `batch/files/relations/drawings_to_floors/` directory
   - Uploads them to S3 following the pattern: `{DATE_PREFIX}/{PROJECT_ID}/relations/drawings_to_floors/relations.json`

2. **scriptB.py**: Migrates drawing-floor relations from S3 to the database
   - Located in `batch/drawing_floor/scriptB.py`
   - Fetches relation JSON files from S3
   - Creates or updates drawing-floor relation records in the database

## Drawing-Room Relation Migration

The drawing-room relation migration process consists of two scripts:

1. **scriptA.py**: Uploads drawing-to-room relation JSON files from local to S3
   - Located in `batch/drawing_room/scriptA.py`
   - Takes relation JSON files from `batch/files/relations/drawings_to_rooms/` directory
   - Uploads them to S3 following the pattern: `{DATE_PREFIX}/{PROJECT_ID}/relations/drawings_to_rooms/relations.json`

2. **scriptB.py**: Migrates drawing-room relations from S3 to the database
   - Located in `batch/drawing_room/scriptB.py`
   - Fetches relation JSON files from S3
   - Creates or updates drawing-room relation records in the database

### Running Drawing-Room Relation Jobs

You can run the drawing-room relation jobs using the dedicated services in docker-compose.yml:

```bash
# Upload drawing-room relations to S3
docker-compose -f apps/backend/batch/docker-compose.yml up drawing-room-upload

# Migrate drawing-room relations from S3 to database
docker-compose -f apps/backend/batch/docker-compose.yml up drawing-room-migrate
```

The drawing-room relation JSON files should follow this format:

```json
{
  "relation_type": "drawings_to_rooms",
  "created_at": "2025-05-08T10:30:00+09:00",
  "relations": [
    {
      "drawing_id": "D001",
      "room_id": "R001"
    },
    {
      "drawing_id": "D001",
      "room_id": "R002"
    }
  ]
}
```

## Drawing-Figure Relation Migration

The drawing-figure relation migration process consists of two scripts:

1. **scriptA.py**: Uploads drawing-to-figure relation JSON files from local to S3
   - Located in `batch/drawing_figure/scriptA.py`
   - Takes relation JSON files from `batch/files/relations/drawings_to_figures/` directory
   - Uploads them to S3 following the pattern: `{DATE_PREFIX}/{PROJECT_ID}/relations/drawings_to_figures/relations.json`

2. **scriptB.py**: Migrates drawing-figure relations from S3 to the database
   - Located in `batch/drawing_figure/scriptB.py`
   - Fetches relation JSON files from S3
   - Creates or updates drawing-figure relation records in the database

### Running Drawing-Figure Relation Jobs

You can run the drawing-figure relation jobs using the dedicated services in docker-compose.yml:

```bash
# Upload drawing-figure relations to S3
docker-compose -f apps/backend/batch/docker-compose.yml up drawing-figure-upload

# Migrate drawing-figure relations from S3 to database
docker-compose -f apps/backend/batch/docker-compose.yml up drawing-figure-migrate
```

The drawing-figure relation JSON files should follow this format:

```json
{
  "relation_type": "drawings_to_figures",
  "created_at": "2025-05-08T10:30:00+09:00",
  "relations": [
    {
      "drawing_id": "D001",
      "figure_id": "F001",
      "bbox": {
        "topleft": {
          "x": 100,
          "y": 100
        },
        "bottomright": {
          "x": 300,
          "y": 200
        }
      },
      "thumbnail_img_path": "/thumbnails/D001_F001.png"
    },
    {
      "drawing_id": "D001",
      "figure_id": "F002",
      "bbox": {
        "topleft": {
          "x": 400,
          "y": 100
        },
        "bottomright": {
          "x": 600,
          "y": 200
        }
      },
      "thumbnail_img_path": "/thumbnails/D001_F002.png"
    }
  ]
}
```

## Drawing-Element Relation Migration

The drawing-element relation migration process consists of two scripts:

1. **scriptA.py**: Uploads drawing-to-element relation JSON files from local to S3
   - Located in `batch/drawing_element/scriptA.py`
   - Takes relation JSON files from `batch/files/relations/drawings_to_elements/` directory
   - Uploads them to S3 following the pattern: `{DATE_PREFIX}/{PROJECT_ID}/relations/drawings_to_elements/relations.json`

2. **scriptB.py**: Migrates drawing-element relations from S3 to the database
   - Located in `batch/drawing_element/scriptB.py`
   - Fetches relation JSON files from S3
   - Creates or updates drawing-element relation records in the database

### Running Drawing-Element Relation Jobs

You can run the drawing-element relation jobs using the dedicated services in docker-compose.yml:

```bash
# Upload drawing-element relations to S3
docker-compose -f apps/backend/batch/docker-compose.yml up drawing-element-upload

# Migrate drawing-element relations from S3 to database
docker-compose -f apps/backend/batch/docker-compose.yml up drawing-element-migrate
```

The drawing-element relation JSON files should follow this format:

```json
{
  "relation_type": "drawings_to_elements",
  "created_at": "2025-05-08T10:30:00+09:00",
  "relations": [
    {
      "drawing_id": "D001",
      "element_id": "E001",
      "bbox": {
        "topleft": {
          "x": 100,
          "y": 100
        },
        "bottomright": {
          "x": 300,
          "y": 200
        }
      },
      "thumbnail_img_path": "/thumbnails/D001_E001.png"
    },
    {
      "drawing_id": "D001",
      "element_id": "E002",
      "bbox": {
        "topleft": {
          "x": 400,
          "y": 100
        },
        "bottomright": {
          "x": 600,
          "y": 200
        }
      },
      "thumbnail_img_path": "/thumbnails/D001_E002.png"
    }
  ]
}

```

## Floor-Room Relation Migration

The floor-room relation migration process consists of two scripts:

1. **scriptA.py**: Uploads floor-to-room relation JSON files from local to S3
   - Located in `batch/floor_room/scriptA.py`
   - Takes relation JSON files from `batch/files/relations/floors_to_rooms/` directory
   - Uploads them to S3 following the pattern: `{DATE_PREFIX}/{PROJECT_ID}/relations/floors_to_rooms/relations.json`

2. **scriptB.py**: Migrates floor-room relations from S3 to the database
   - Located in `batch/floor_room/scriptB.py`
   - Fetches relation JSON files from S3
   - Creates or updates floor-room relation records in the database

### Running Floor-Room Relation Jobs

You can run the floor-room relation jobs using the dedicated services in docker-compose.yml:

```bash
# Upload floor-room relations to S3
docker-compose -f apps/backend/batch/docker-compose.yml up floor-room-upload

# Migrate floor-room relations from S3 to database
docker-compose -f apps/backend/batch/docker-compose.yml up floor-room-migrate
```

The floor-room relation JSON files should follow this format:

```json
{
  "relation_type": "floors_to_rooms",
  "created_at": "2025-05-29T10:30:00+09:00",
  "relations": [
    {
      "floor_id": "F001",
      "room_id": "R001"
    },
    {
      "floor_id": "F001",
      "room_id": "R002"
    },
    {
      "floor_id": "F002",
      "room_id": "R003"
    }
  ]
}
```

## Element-Figure Relation Migration

The element-figure relation migration process consists of two scripts:

1. **scriptA.py**: Uploads element-to-figure relation JSON files from local to S3
   - Located in `batch/element_figure/scriptA.py`
   - Takes relation JSON files from `batch/files/relations/elements_to_figures/` directory
   - Uploads them to S3 following the pattern: `{DATE_PREFIX}/{PROJECT_ID}/relations/elements_to_figures/relations.json`

2. **scriptB.py**: Migrates element-figure relations from S3 to the database
   - Located in `batch/element_figure/scriptB.py`
   - Fetches relation JSON files from S3
   - Creates or updates element-figure relation records in the database

### Running Element-Figure Relation Jobs

You can run the element-figure relation jobs using the dedicated services in docker-compose.yml:

```bash
# Upload element-figure relations to S3
docker-compose -f apps/backend/batch/docker-compose.yml up element-figure-upload

# Migrate element-figure relations from S3 to database
docker-compose -f apps/backend/batch/docker-compose.yml up element-figure-migrate
```

The element-figure relation JSON files should follow this format:

```json
{
  "relation_type": "elements_to_figures",
  "created_at": "2025-05-30T10:30:00+09:00",
  "relations": [
    {
      "element_id": "E001",
      "figure_id": "F001",
      "bbox": {
        "topleft": {
          "x": 100,
          "y": 100
        },
        "bottomright": {
          "x": 300,
          "y": 200
        }
      },
      "thumbnail_img_path": "/thumbnails/E001_F001.png"
    },
    {
      "element_id": "E002",
      "figure_id": "F002",
      "bbox": {
        "topleft": {
          "x": 400,
          "y": 100
        },
        "bottomright": {
          "x": 600,
          "y": 200
        }
      },
      "thumbnail_img_path": "/thumbnails/E002_F002.png"
    }
  ]
}
``` 
