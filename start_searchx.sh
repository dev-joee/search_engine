#!/bin/bash
# SearchX Startup Script

echo "=== Starting Hadoop services ==="
start-dfs.sh
start-yarn.sh

echo ""
echo "=== Waiting for Hadoop... ==="
sleep 5

echo ""
echo "=== Starting HiveServer2 ==="
if ! ss -tlnp 2>/dev/null | grep -q 10000; then
    nohup hive --service hiveserver2 > /tmp/hiveserver2.log 2>&1 &
    echo "Waiting for HiveServer2 to start (60s)..."
    sleep 60
else
    echo "HiveServer2 already running."
fi

echo ""
echo "=== Status ==="
jps
echo ""
ss -tlnp 2>/dev/null | grep 10000

echo ""
echo "=== Starting FastAPI ==="
cd ~/Downloads/big_data/BigDataProject/backend
source .venv/bin/activate
uvicorn app:app --host 0.0.0.0 --port 5000 --reload
