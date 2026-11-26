name: Live app health check

on:
  schedule:
    # Every 6 hours: checks the deployed apps load (they sleep after ~12 hours without visitors)
    - cron: "17 */6 * * *"
    # Once a week: a small commit so GitHub never pauses this schedule
    - cron: "0 3 * * 1"
  workflow_dispatch: {}   # lets you click "Run workflow" by hand

permissions:
  contents: write

jobs:
  wake:
    runs-on: ubuntu-latest
    timeout-minutes: 30
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Install Playwright
        run: |
          pip install playwright
          python -m playwright install --with-deps chromium

      - name: Check every live app
        run: python keep_awake.py

      - name: Weekly keep-alive commit
        if: github.event.schedule == '0 3 * * 1'
        run: |
          date -u > last_weekly_run.txt
          git config user.name "keep-awake-bot"
          git config user.email "keep-awake-bot@users.noreply.github.com"
          git add last_weekly_run.txt
          git commit -m "Weekly keep-alive" || echo "Nothing to commit"
          git push
