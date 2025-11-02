FullStack Onboarding Project

🚀 Quick Start Guide for Teammates

1. Prerequisites & Installation

Before starting, ensure you have the Polytope CLI installed and configured.

Polytope CLI Installation: Follow the official installation guide here:
https://docs.bluetext.io/polytope

2. Get the Code

Clone the repository and switch to the develop branch.

# Clone the repository
git clone [https://github.com/exikoz/fullsnack-onboarding.git](https://github.com/exikoz/fullsnack-onboarding.git)

# Navigate into the project directory
cd fullsnack-onboarding

# Switch to the development branch
git checkout develop


3. Run the Services (Polytope)

This is the single command that starts all core infrastructure services (Postgres, Temporal Server, etc.) in your local container environment.

pt run default --mcp


4. Next Step

The next Pull Request will introduce the Temporal Worker code (worker/main.go, workflow.go, activity.go) and the frontend/index.html client.

Contribution Guidelines

All new features and fixes must be developed on a dedicated feature branch and submitted via a Pull Request targeting the develop branch.