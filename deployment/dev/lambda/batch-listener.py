import json
from modulefinder import test
import os
import pymysql
import uuid
from datetime import datetime, timezone, timedelta
import logging


jst = timezone(timedelta(hours=9))
now = datetime.now(jst).strftime('%Y-%m-%d %H:%M:%S')

logging.basicConfig(level=logging.INFO)

DB_HOST = os.environ['MYSQL_HOST']
DB_USER = os.environ['MYSQL_USER']
DB_PASSWORD = os.environ['MYSQL_PASSWORD']
DB_NAME = os.environ['DB_NAME']
PORT = int(os.environ['MYSQL_PORT'])
# DB_HOST = "localhost"
# DB_USER = "user"
# DB_PASSWORD = "password"
# DB_NAME = "app_database"
# PORT = 3306

# MYSQL_USER=user
# MYSQL_PASSWORD=password
# MYSQL_DATABASE=app_database
# MYSQL_HOST=db
# MYSQL_PORT=3306


TABLE_NAME = "generations"

BATCH_COLUMNS = [
    "batch_1_status",
    "batch_2_status",
    "batch_3_status",
    "batch_4_status",
    "batch_5_status"
]

BATCH_UPDATED_AT_COLUMNS = [
    "batch_1_updated_at",
    "batch_2_updated_at",
    "batch_3_updated_at",
    "batch_4_updated_at",
    "batch_5_updated_at"
]

import logging
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

def check_job_completion_status(cursor, generation_id):
    """Check if job is complete and return its final status.
    
    Returns:
        tuple: (is_complete, final_status, error_details)
        - is_complete: bool indicating if job processing is complete
        - final_status: 'SUCCESS' or 'FAIL' if complete, None otherwise
        - error_details: any error details if failed
    """
    try:
        # Get all batch statuses for this generation
        get_statuses_query = """
            SELECT batch_1_status, batch_2_status, batch_3_status, batch_4_status, batch_5_status
            FROM generations 
            WHERE id = %s
        """
        cursor.execute(get_statuses_query, [generation_id])
        result = cursor.fetchone()
        
        if not result:
            logger.error(f"❌ No generation found for ID: {generation_id}")
            return False, None, None
            
        batch_statuses = [
            result['batch_1_status'],
            result['batch_2_status'], 
            result['batch_3_status'],
            result['batch_4_status'],
            result['batch_5_status']
        ]
        
        # Check if any batch has failed
        if any(status == 'FAIL' for status in batch_statuses):
            return True, 'FAIL', 'One or more batch processes failed'
            
        # Check if all batches are successful
        if all(status == 'SUCCESS' for status in batch_statuses):
            return True, 'SUCCESS', None
            
        # Job is not yet complete
        return False, None, None
        
    except Exception as e:
        logger.error(f"❌ Error checking job completion status: {e}")
        return False, None, None

def has_job_notification(cursor, generation_id):
    """Check if a notification already exists for this job.
    
    Returns:
        bool: True if notification exists, False otherwise
    """
    try:
        check_notification_query = """
            SELECT COUNT(*) as count
            FROM notifications 
            WHERE generation_id = %s 
            AND type IN ('CONVERSION_SUCCESS', 'CONVERSION_ERROR')
        """
        cursor.execute(check_notification_query, [generation_id])
        result = cursor.fetchone()
        return result['count'] > 0
        
    except Exception as e:
        logger.error(f"❌ Error checking existing notifications: {e}")
        return False

def create_job_notification(cursor, generation_id, final_status, error_details=None):
    """Create a single notification when job processing completes (success or failure)."""
    try:
        # Check if required tables exist first
        cursor.execute("SHOW TABLES LIKE 'jobs'")
        if not cursor.fetchone():
            logger.warning(f"⚠️ Jobs table doesn't exist, skipping notification creation")
            return
            
        cursor.execute("SHOW TABLES LIKE 'notifications'")
        if not cursor.fetchone():
            logger.warning(f"⚠️ Notifications table doesn't exist, skipping notification creation")
            return
        
        # Get the job_id for this generation (no need for user_id anymore)
        get_generation_query = """
            SELECT g.job_id 
            FROM generations g 
            JOIN jobs j ON g.job_id = j.id 
            WHERE g.id = %s
            LIMIT 1
        """
        cursor.execute(get_generation_query, [generation_id])
        generation_data = cursor.fetchone()
        
        if not generation_data:
            logger.error(f"❌ No generation found for ID: {generation_id}")
            return
            
        job_id = generation_data['job_id']
        
        # Create notification
        notification_id = str(uuid.uuid4())
        
        # Set notification content based on status
        if final_status.upper() == "SUCCESS":
            notification_type = "CONVERSION_SUCCESS"
            title = "Job Conversion Completed"
            message = "The conversion process has completed successfully for all batches."
        else:  # FAIL case
            notification_type = "CONVERSION_ERROR"
            title = "Job Conversion Failed"
            message = "The conversion process failed. Please check the project and retry the conversion."
        
        actual_url = f"/jobs/{job_id}"
        # Japan Standard Time (JST) is UTC+9
        jst = timezone(timedelta(hours=9))
        now = datetime.now(jst).strftime('%Y-%m-%d %H:%M:%S')
        
        # Updated query to match new schema (removed user_id and auto_dismiss, changed action_url to actual_url)
        notification_query = """
            INSERT INTO notifications (
                id, job_id, generation_id, type, title, message, 
                status, batch_number, error_details, actual_url,
                created_at, updated_at
            ) VALUES (
                %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
            )
        """
        
        notification_params = [
            notification_id,
            job_id,
            generation_id,
            notification_type,  # NotificationType (CONVERSION_SUCCESS or CONVERSION_ERROR)
            title,
            message,
            "UNREAD",  # NotificationStatus.UNREAD
            None,  # batch_number - set to None for job-level notifications
            error_details,
            actual_url,
            now,
            now
        ]
        
        cursor.execute(notification_query, notification_params)
        logger.info(f"✅ Created job notification {notification_id} for job {job_id} with status {final_status.lower()}")
        
    except Exception as e:
        logger.error(f"❌ Error creating job notification for {final_status.lower()}: {e}")
        # Don't raise - we don't want notification creation failures to break the main process

def connect_to_db():
    try:
        return pymysql.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            db=DB_NAME,
            port=PORT,
            cursorclass=pymysql.cursors.DictCursor
        )
    except Exception as e:
        logger.error(f"❌ Error connecting to DB: {e}")
        raise

def lambda_handler(event, context):
    logger.info(f"🚀 Starting batch listener")
    logger.info(f"🔍 Event: {event}")
    logger.info(f"🔍 Context: {context}")

    try:
        connection = connect_to_db()
        logger.info(f"✅ Connected to DB")
    except Exception as e:
        logger.error(f"❌ DB connection error: {e}")
        raise

    # Japan Standard Time (JST) is UTC+9
    jst = timezone(timedelta(hours=9))
    now = datetime.now(jst).strftime('%Y-%m-%d %H:%M:%S')
    logger.info(f"🕒 Current time: {now}")

    try:
        with connection.cursor() as cursor:
            for record in event.get('Records', []):
                body_str = record.get('body', '{}')
                logger.info(f"🔍 Body: {body_str}")
                try:
                    body = json.loads(body_str)
                    logger.info(f"✅ Body: {body}")
                except json.JSONDecodeError as e:
                    logger.error(f"❌ JSON decode error for message body: {body_str} | Error: {e}")
                    continue

                record_id = body.get('generate_id') or body.get('id')
                logger.info(f"🔍 Record ID: {record_id}")
                batch_code = body.get('batch_code')
                logger.info(f"🔍 Batch Code: {batch_code}")
                status = body.get('type') or body.get('status')  # support either key
                logger.info(f"🔍 Status: {status}")

                if not record_id or not batch_code or not status:
                    logger.error(f"❌ Missing required fields in message: {body}")
                    continue

                try:
                    batch_index = int(batch_code.split('_')[1]) - 1
                    logger.info(f"🔍 Batch Index: {batch_index}")
                    if batch_index < 0 or batch_index >= len(BATCH_COLUMNS):
                        logger.error(f"❌ Invalid batch_code: {batch_code}")
                        continue
                except Exception as e:
                    logger.error(f"❌ Error parsing batch_code '{batch_code}': {e}")
                    continue

                sql_update = f"""
                    UPDATE {TABLE_NAME}
                    SET {BATCH_COLUMNS[batch_index]} = %s,
                        {BATCH_UPDATED_AT_COLUMNS[batch_index]} = %s
                    WHERE id = %s
                """
                logger.info(f"🔍 SQL Update: {sql_update}")

                params = [status.upper(), now, record_id]
                try:
                    result = cursor.execute(sql_update, params)
                    logger.info(f"✅ Executed SQL Update")
                    if result == 0:
                        logger.error(f"❌ No rows updated for {batch_code} status for generation {record_id} to {status.upper()} at {now}")
                        continue
                    else:
                        logger.info(f"✅ Updated {batch_code} status for generation {record_id} to {status.upper()} at {now}")
                        
                        # Check if we should create a job-level notification
                        if status.upper() in ["SUCCESS", "FAIL"]:
                            # Check if we already have a notification for this job
                            if not has_job_notification(cursor, record_id):
                                # Check if the job is now complete
                                is_complete, final_status, job_error_details = check_job_completion_status(cursor, record_id)
                                
                                if is_complete:
                                    # Use error details from the message if this is a FAIL, otherwise use job-level error details
                                    error_details = body.get('error_details', body.get('error_message')) if status.upper() == "FAIL" else job_error_details
                                    create_job_notification(cursor, record_id, final_status, error_details)
                                    logger.info(f"🔔 Job completed with status {final_status} - notification created")
                                else:
                                    logger.info(f"📝 Job not yet complete - no notification created")
                            else:
                                logger.info(f"🔕 Notification already exists for this job - skipping")
                            
                except Exception as e:
                    logger.error(f"❌ Error updating {batch_code} status for generation {record_id} to {status.upper()} at {now}: {e}")
                    continue

            connection.commit()
            logger.info(f"✅ Committed changes to DB")

    except Exception as e:
        logger.error(f"❌ Error processing event: {e}")
        raise

    finally:
        connection.close()
        logger.info(f"✅ Closed connection to DB")

    return {
        'statusCode': 200,
        'body': json.dumps('Success')
    }
