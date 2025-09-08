import os
import subprocess
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CONTRACTS_DIR = os.path.join(BASE_DIR, 'contracts', 'contracts')
HARDHAT_DIR = os.path.join(BASE_DIR, 'contracts')
SCRIPT_DIR = os.path.dirname(__file__)
DEPLOY_SCRIPT = os.path.join(SCRIPT_DIR, 'deploy.py')

class ContractChangeHandler(FileSystemEventHandler):
    def on_modified(self, event):
        if event.is_directory:
            return
        if event.src_path.endswith('.sol'):
            print(f"[Watcher] Detected change in {event.src_path}. Recompiling and redeploying...")
            redeploy()

    def on_created(self, event):
        self.on_modified(event)


def run(cmd, cwd=None):
    print(f"[Watcher] Running: {cmd}")
    result = subprocess.run(cmd, cwd=cwd, shell=True)
    if result.returncode != 0:
        print(f"[Watcher] Command failed: {cmd}")
    return result.returncode == 0


def redeploy():
    # Recompile contracts with Hardhat
    if not run('npx hardhat compile', cwd=HARDHAT_DIR):
        return
    # Run deploy script (Python) to write new deployed_contract.json
    if not run(f'python "{DEPLOY_SCRIPT}"'):
        return
    print('[Watcher] Redeploy complete.')


def main():
    print(f"[Watcher] Monitoring Solidity contracts in: {CONTRACTS_DIR}")
    event_handler = ContractChangeHandler()
    observer = Observer()
    observer.schedule(event_handler, CONTRACTS_DIR, recursive=True)
    observer.start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()

if __name__ == '__main__':
    main()
