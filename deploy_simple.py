#!/usr/bin/env python3

import sys
import os

# Add the backend directory to Python path
backend_dir = os.path.join(os.path.dirname(__file__), 'backend')
sys.path.insert(0, backend_dir)

# Now import and run the deploy function
from scripts.deploy import deploy

if __name__ == "__main__":
    try:
        deploy()
        print("Contract deployed successfully!")
    except Exception as e:
        print(f"Deployment failed: {e}")
        sys.exit(1)
