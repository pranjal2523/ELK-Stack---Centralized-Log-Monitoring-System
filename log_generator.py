import json
import random
import time
from datetime import datetime
import uuid

# Configuration
LOG_FILE = "logs/app.log"
NUM_LOGS = 500
DELAY_BETWEEN_LOGS = 0.1

LOG_LEVELS = ["DEBUG", "INFO", "WARN", "ERROR", "FATAL"]
SERVICES = ["auth-service", "payment-service", "user-service", "notification-service", "api-gateway"]
ENDPOINTS = [
    "/api/v1/users/login",
    "/api/v1/users/register",
    "/api/v1/payments/process",
    "/api/v1/orders/create",
    "/api/v1/products/search",
    "/api/v1/cart/checkout",
    "/api/v1/profile/update"
]
USER_IDS = [f"user_{i:04d}" for i in range(1, 51)]
ERROR_MESSAGES = [
    "Database connection timeout",
    "Invalid authentication token",
    "Payment gateway unreachable",
    "Null pointer exception in order processing",
    "Memory limit exceeded",
    "Rate limit exceeded for API key",
    "Failed to parse JSON request body",
    "Service dependency unavailable"
]
STATUS_CODES = [200, 201, 400, 401, 403, 404, 500, 502, 503]
COUNTRIES = ["US", "UK", "IN", "CA", "AU", "DE", "FR", "JP"]
BROWSERS = ["Chrome/119.0", "Firefox/120.0", "Safari/17.0", "Edge/119.0"]


def generate_log_entry():
    level = random.choice(LOG_LEVELS)
    service_name = random.choice(SERVICES)
    endpoint = random.choice(ENDPOINTS)

    log_entry = {
        "@timestamp": datetime.utcnow().isoformat() + "Z",
        "log_level": level,
        "service": {
            "name": service_name,
            "environment": "production",
            "version": f"v{random.randint(1,3)}.{random.randint(0,9)}.{random.randint(0,20)}"
        },
        "trace": {"id": str(uuid.uuid4())},
        "span": {"id": str(uuid.uuid4())[:16]},
        "message": "",
        
        "http": {
            "request": {
                "method": random.choice(["GET", "POST", "PUT", "DELETE"]),
                "body": "",
                "client": {
                    "ip": f"{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}"
                },
                "user_agent": {
                    "original": f"Mozilla/5.0 ({random.choice(BROWSERS)})"
                }
            },
            "response": {
                "status_code": random.choice(STATUS_CODES)
            }
        },

        "url": {
            "path": endpoint
        },

        "user": {
            "id": random.choice(USER_IDS),
            "domain": random.choice(COUNTRIES),
            "session_id": str(uuid.uuid4())
        },

        "cloud": {
            "instance": {
                "name": f"app-server-{random.randint(1,10)}"
            }
        },

        "kubernetes": {
            "pod": {
                "name": f"pod-{random.randint(1,20)}"
            }
        }
    }

    # ERROR / FATAL
    if level in ["ERROR", "FATAL"]:
        log_entry["message"] = random.choice(ERROR_MESSAGES)
        log_entry["error"] = {
            "message": log_entry["message"],
            "type": random.choice([
                "DatabaseException",
                "AuthenticationException",
                "TimeoutException",
                "NullPointerException",
                "ServiceUnavailableException"
            ]),
            "stack_trace": generate_stack_trace(),
            "code": f"ERR_{random.randint(1000, 9999)}"
        }
        log_entry["http"]["response"]["status_code"] = random.choice([400, 401, 403, 404, 500, 502, 503])

    # WARN
    elif level == "WARN":
        log_entry["message"] = random.choice([
            "High memory usage detected",
            "Slow database query detected",
            "Cache miss rate exceeding threshold",
            "Retry attempt for failed operation"
        ])
        log_entry["warning"] = {
            "threshold": random.randint(70, 90),
            "current_value": random.randint(75, 95)
        }

    # INFO
    elif level == "INFO":
        log_entry["message"] = random.choice([
            "Request processed successfully",
            "User authenticated",
            "Payment processed",
            "Order created successfully",
            "Cache refreshed"
        ])

        if service_name == "payment-service":
            log_entry["transaction"] = {
                "amount": round(random.uniform(10, 5000), 2),
                "currency": random.choice(["USD", "EUR", "GBP", "INR"]),
                "method": random.choice(["credit_card", "debit_card", "paypal", "bank_transfer"])
            }

    # DEBUG
    else:
        log_entry["message"] = random.choice([
            "Executing SQL query",
            "Entering function call",
            "Cache lookup performed",
            "Validating request"
        ])
        log_entry["debug"] = {
            "request_size": random.randint(100, 10000),
            "cache_hit": random.choice([True, False]),
            "retry_count": random.randint(0, 3)
        }

    return log_entry


def generate_stack_trace():
    stack = []
    modules = ["main.py", "service.py", "database.py", "utils.py", "handler.py"]
    functions = ["process_request", "validate_input", "execute_query", "handle_error", "parse_response"]
    
    for _ in range(random.randint(3, 7)):
        stack.append(f"  at {random.choice(functions)} ({random.choice(modules)}:{random.randint(10, 500)})")
    
    return "\n".join(stack)


def write_logs():
    print(f"Generating {NUM_LOGS} logs into {LOG_FILE}")
    print("-" * 60)

    with open(LOG_FILE, "a") as f:
        for i in range(NUM_LOGS):
            entry = generate_log_entry()
            f.write(json.dumps(entry) + "\n")
            print(f"[{i+1}/{NUM_LOGS}] {entry['log_level']} | {entry['service']['name']} | {entry['message'][:40]}")
            time.sleep(DELAY_BETWEEN_LOGS)

    print("-" * 60)
    print("✓ Logs generated successfully")


if __name__ == "__main__":
    write_logs()
