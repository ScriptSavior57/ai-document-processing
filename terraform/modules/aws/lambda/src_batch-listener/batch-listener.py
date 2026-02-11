import json
import os
import pymysql
from datetime import datetime

DB_HOST = os.environ['MYSQL_HOST']
DB_USER = os.environ['MYSQL_USER']
DB_PASSWORD = os.environ['MYSQL_PASSWORD']
DB_NAME = os.environ['DB_NAME']
PORT = int(os.environ['MYSQL_PORT'])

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
        print(f"❌ Error connecting to DB: {e}")
        raise

def lambda_handler(event, context):
    try:
        connection = connect_to_db()
    except Exception as e:
        print(f"❌ DB connection error: {e}")
        raise

    now = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')

    try:
        with connection.cursor() as cursor:
            for record in event.get('Records', []):
                body_str = record.get('body', '{}')
                try:
                    body = json.loads(body_str)
                except json.JSONDecodeError as e:
                    print(f"❌ JSON decode error for message body: {body_str} | Error: {e}")
                    continue

                record_id = body.get('generate_id') or body.get('id')
                batch_code = body.get('batch_code')
                status = body.get('type') or body.get('status')  # support either key

                if not record_id or not batch_code or not status:
                    print(f"❌ Missing required fields in message: {body}")
                    continue

                try:
                    batch_index = int(batch_code.split('_')[1]) - 1
                    if batch_index < 0 or batch_index >= len(BATCH_COLUMNS):
                        print(f"❌ Invalid batch_code: {batch_code}")
                        continue
                except Exception as e:
                    print(f"❌ Error parsing batch_code '{batch_code}': {e}")
                    continue

                sql_update = f"""
                    UPDATE {TABLE_NAME}
                    SET {BATCH_COLUMNS[batch_index]} = %s,
                        {BATCH_UPDATED_AT_COLUMNS[batch_index]} = %s
                    WHERE id = %s
                """

                params = [status.upper(), now, record_id]
                cursor.execute(sql_update, params)
                print(f"✅ Updated {batch_code} status for generation {record_id} to {status.upper()} at {now}")

        connection.commit()

    except Exception as e:
        print(f"❌ Error processing event: {e}")
        raise

    finally:
        connection.close()

    return {
        'statusCode': 200,
        'body': json.dumps('Success')
    }

if __name__ == "__main__":
    test_event = {
        "Records": [
            {
                "body": json.dumps({
                    "generate_id": "123",
                    "batch_code": "batch_1",
                    "status": "SUCCESS"
                })
            }
        ]
    }
    result = lambda_handler(test_event, None)
    print("Result:", result)