
name: NikaSoft checker

on:
  schedule:
    - cron: "0 */5 * * *"
  workflow_dispatch:

permissions:
  contents: read

jobs:
  check:
    runs-on: ubuntu-latest

    steps:
      - name: Download repository
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Get schedule data
        run: |
          set -o pipefail
          python scripts/get_schedule.py 2>&1 | tee result.txt
          echo "=== SCHEDULE ==="
          cat output/schedule.json

      - name: Save schedule
        uses: actions/upload-artifact@v4
        with:
          name: megaschedule-data
          path: output/schedule.json
          retention-days: 7
