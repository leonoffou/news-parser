"""Scheduler wrapper using APScheduler to run the worker periodically."""
import os
import time
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.executors.pool import ThreadPoolExecutor
from apscheduler.triggers.interval import IntervalTrigger
from worker import run_once


def start_scheduler():
    interval = int(os.getenv('WORKER_INTERVAL', '3600'))
    executors = {'default': ThreadPoolExecutor(1)}
    scheduler = BackgroundScheduler(executors=executors)
    scheduler.add_job(run_once, IntervalTrigger(seconds=interval), next_run_time=None)
    scheduler.start()
    print(f'Scheduler started, interval={interval}s')
    try:
        # keep the main thread alive
        while True:
            time.sleep(3600)
    except (KeyboardInterrupt, SystemExit):
        scheduler.shutdown()


if __name__ == '__main__':
    start_scheduler()
