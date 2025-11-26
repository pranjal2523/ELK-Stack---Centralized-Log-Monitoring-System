# ELK Stack Local Setup Guide

A complete guide to setting up Elasticsearch, Logstash, and Kibana (ELK Stack) locally using Docker for application log management and analysis.

## 📋 Table of Contents

- [Overview](#overview)
- [Prerequisites](#prerequisites)
- [Project Structure](#project-structure)
- [Quick Start](#quick-start)
- [Components](#components)
- [Usage Guide](#usage-guide)
- [Troubleshooting](#troubleshooting)
- [Advanced Configuration](#advanced-configuration)
- [Useful Commands](#useful-commands)

## 🎯 Overview

This setup provides a complete ELK stack for ingesting, storing, searching, and visualizing application logs. It includes:

- **Elasticsearch**: Search and analytics engine for storing logs
- **Kibana**: Visualization and dashboard interface
- **Filebeat**: Lightweight log shipper for forwarding logs to Elasticsearch
- **Log Generator**: Python script to generate realistic test logs

## ✅ Prerequisites

- Docker Desktop installed and running
- Docker Compose v2.0+
- Python 3.x (for log generator)
- Minimum 4GB RAM available (8GB recommended)
- 10-20GB free disk space

## 📁 Project Structure

```
elk-stack/
├── docker-compose.yml    # Docker services configuration
├── filebeat.yml          # Filebeat configuration
├── log_generator.py      # Python script to generate test logs
├── logs/                 # Directory for application logs
│   └── app.log          # Generated log file
└── README.md            # This file
```

## 🚀 Quick Start

### 1. Setup Project Directory

```bash
# Create project directory
mkdir elk-stack
cd elk-stack

# Create logs directory
mkdir logs
```

### 2. Create Configuration Files

Save the following files in your project directory:
- `docker-compose.yml` - Docker services configuration
- `filebeat.yml` - Filebeat configuration
- `log_generator.py` - Log generator script

### 3. Start the ELK Stack

```bash
# Start all services in detached mode
docker-compose up -d

# Check if all services are running
docker-compose ps
```

Expected output:
```
NAME            STATUS    PORTS
elasticsearch   Up        0.0.0.0:9200->9200/tcp, 0.0.0.0:9300->9300/tcp
kibana          Up        0.0.0.0:5601->5601/tcp
filebeat        Up
```

### 4. Verify Elasticsearch

```bash
curl http://localhost:9200
```

You should see Elasticsearch version info and the tagline "You Know, for Search".

### 5. Generate Test Logs

```bash
python log_generator.py
```

This generates 100 realistic application log entries in `logs/app.log`.

### 6. Access Kibana

Open your browser and navigate to: **http://localhost:5601**

Wait 1-2 minutes for Kibana to fully initialize on first launch.

## 🔧 Components

### Elasticsearch (Port 9200)

The core search and analytics engine that stores and indexes your logs.

**Key Settings:**
- Single-node cluster (suitable for development)
- 512MB heap memory
- Security disabled for easier local development

### Kibana (Port 5601)

Web interface for visualizing and exploring your data.

**Features:**
- Discover: Search and filter logs
- Visualizations: Create charts and graphs
- Dashboards: Build comprehensive monitoring dashboards
- Dev Tools: Run Elasticsearch queries directly

### Filebeat

Lightweight agent that monitors log files and ships them to Elasticsearch.

**Configuration:**
- Monitors: `/var/log/app/*.log` (maps to `./logs/` on host)
- Output: Elasticsearch at `http://elasticsearch:9200`
- Index pattern: `application-logs-YYYY.MM.DD`
- JSON parsing enabled

## 📖 Usage Guide

### Setting Up Kibana Index Pattern

1. Open Kibana at http://localhost:5601
2. Navigate to **Management** → **Stack Management** → **Index Patterns**
3. Click **Create index pattern**
4. Enter pattern: `application-logs-*`
5. Select **@timestamp** as the time field
6. Click **Create index pattern**

### Viewing Logs in Kibana

1. Go to **Discover** from the main menu
2. Select your index pattern: `application-logs-*`
3. You should see your logs with all fields
4. Use the search bar to filter logs (e.g., `level: ERROR`)

### Sample Kibana Queries

**Find all error logs:**
```
level: "ERROR" OR level: "FATAL"
```

**Find logs from specific service:**
```
service: "payment-service"
```

**Find slow requests (>1000ms):**
```
response.duration_ms > 1000
```

**Find logs for specific user:**
```
user.id: "user_0042"
```

### Generating Continuous Logs

To simulate real-time logging:

```bash
# Generate logs every 10 seconds
while true; do python log_generator.py; sleep 10; done
```

Or modify `log_generator.py` to run continuously.

### Checking Indexed Data

**View all indexes:**
```bash
curl http://localhost:9200/_cat/indices?v
```

**Count documents in index:**
```bash
curl http://localhost:9200/application-logs-*/_count?pretty
```

**Search for recent ERROR logs:**
```bash
curl -X GET "http://localhost:9200/application-logs-*/_search?pretty" -H 'Content-Type: application/json' -d'
{
  "query": {
    "bool": {
      "must": [
        { "match": { "level": "ERROR" }}
      ]
    }
  },
  "size": 10,
  "sort": [{ "@timestamp": "desc" }]
}
'
```

## 🐛 Troubleshooting

### Services Not Starting

**Check service status:**
```bash
docker-compose ps
```

**View logs for specific service:**
```bash
docker-compose logs elasticsearch
docker-compose logs kibana
docker-compose logs filebeat
```

### No Logs Appearing in Elasticsearch

**1. Check if log file exists:**
```bash
ls -lh logs/app.log
cat logs/app.log | head -5
```

**2. Check Filebeat is harvesting:**
```bash
docker-compose logs filebeat | grep -i harvester
```

**3. Verify Filebeat can access logs:**
```bash
docker-compose exec filebeat ls -la /var/log/app/
```

**4. Reset Filebeat registry:**
```bash
docker-compose down
docker volume rm elk_filebeat_data
docker-compose up -d
```

### Elasticsearch Health Issues

**Check cluster health:**
```bash
curl http://localhost:9200/_cluster/health?pretty
```

**Yellow status** is normal for single-node setups (replicas can't be allocated).

### Kibana Not Loading

- Wait 2-3 minutes after starting (Kibana takes time to initialize)
- Check Kibana logs: `docker-compose logs kibana`
- Verify Elasticsearch is running: `curl http://localhost:9200`

### Out of Memory Errors

Increase Docker Desktop memory allocation:
- Docker Desktop → Settings → Resources → Memory
- Allocate at least 4GB (8GB recommended)

## ⚙️ Advanced Configuration

### Customizing Log Generation

Edit `log_generator.py` to customize:

```python
NUM_LOGS = 100              # Number of logs to generate
DELAY_BETWEEN_LOGS = 0.1    # Delay between logs (seconds)
LOG_FILE = "logs/app.log"   # Output file path
```

### Adjusting Elasticsearch Memory

Edit `docker-compose.yml`:

```yaml
environment:
  - "ES_JAVA_OPTS=-Xms1g -Xmx1g"  # Change from 512m to 1g
```

### Adding More Log Inputs

Edit `filebeat.yml` to monitor additional files:

```yaml
filebeat.inputs:
  - type: log
    enabled: true
    paths:
      - /var/log/app/*.log
      - /var/log/app/error/*.log
      - /var/log/nginx/*.log
```

### Index Lifecycle Management

To automatically delete old indexes after 7 days, add to `filebeat.yml`:

```yaml
setup.ilm.enabled: true
setup.ilm.rollover_alias: "application-logs"
setup.ilm.pattern: "{now/d}-000001"
setup.ilm.policy_name: "application-logs-policy"
```

### Enabling Elasticsearch Security

For production use, enable security in `docker-compose.yml`:

```yaml
environment:
  - xpack.security.enabled=true
  - ELASTIC_PASSWORD=your_password
```

## 🛠️ Useful Commands

### Docker Compose Commands

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# Stop and remove volumes (deletes all data)
docker-compose down -v

# View logs
docker-compose logs -f

# Restart specific service
docker-compose restart filebeat

# Rebuild containers
docker-compose up -d --build
```

### Elasticsearch API Commands

```bash
# Get cluster info
curl http://localhost:9200

# List all indexes
curl http://localhost:9200/_cat/indices?v

# Delete specific index
curl -X DELETE http://localhost:9200/application-logs-2025.11.25

# Delete all application logs
curl -X DELETE http://localhost:9200/application-logs-*

# Get index mapping
curl http://localhost:9200/application-logs-*/_mapping?pretty

# Get cluster health
curl http://localhost:9200/_cluster/health?pretty
```

### Log Management

```bash
# Generate logs
python log_generator.py

# Clear log file
> logs/app.log

# View last 10 log entries
tail -10 logs/app.log

# Count log entries
wc -l logs/app.log

# Monitor logs in real-time
tail -f logs/app.log
```

## 📊 Creating Dashboards

### Sample Visualizations

1. **Error Rate Over Time**
   - Type: Line chart
   - Y-axis: Count
   - X-axis: @timestamp
   - Filter: level is ERROR

2. **Top Services by Log Volume**
   - Type: Pie chart
   - Slice by: service.keyword
   - Size: Count

3. **Response Time Distribution**
   - Type: Histogram
   - Field: response.duration_ms
   - Interval: 100ms

4. **Geographic Distribution**
   - Type: Coordinate map
   - Field: user.country.keyword

## 🔒 Security Notes

⚠️ **This setup is for development/learning only!**

For production use:
- Enable Elasticsearch security
- Use strong passwords
- Enable HTTPS/TLS
- Restrict network access
- Enable audit logging
- Regular backups

## 📚 Learning Resources

- [Elasticsearch Documentation](https://www.elastic.co/guide/en/elasticsearch/reference/current/index.html)
- [Kibana Documentation](https://www.elastic.co/guide/en/kibana/current/index.html)
- [Filebeat Documentation](https://www.elastic.co/guide/en/beats/filebeat/current/index.html)
- [Query DSL](https://www.elastic.co/guide/en/elasticsearch/reference/current/query-dsl.html)

## 🤝 Contributing

Feel free to customize this setup for your needs. Common modifications:
- Add Logstash for advanced log processing
- Configure multiple Filebeat inputs
- Add alert rules for critical errors
- Integrate with APM for application monitoring

## 📝 License

This setup is provided as-is for educational and development purposes.

---

**Happy Log Hunting! 🔍**