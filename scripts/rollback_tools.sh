#!/bin/bash
# Emergency rollback script for tools integration

echo "=== DeepSeek Tools Rollback ==="
echo "This will remove all tools integration changes."
echo ""
read -p "Continue? (yes/no): " confirm

if [ "$confirm" != "yes" ]; then
    echo "Rollback cancelled."
    exit 0
fi

echo ""
echo "Step 1: Removing tools module..."
rm -rf src/tools/

echo "Step 2: Restoring original CLI..."
git checkout backup-before-tools-integration -- src/cli/main.py

echo "Step 3: Removing question storage..."
rm -rf data/questions/

echo "Step 4: Verifying system..."
python -m src.cli.main --help > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "✓ CLI functional"
else
    echo "✗ CLI has errors - check manually"
fi

echo ""
echo "Rollback complete. Existing functionality restored."
echo "Run: python -m src.cli.main chat"
