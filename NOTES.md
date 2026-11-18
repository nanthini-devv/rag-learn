python3 -m venv venv                                                                                         16:21:50
source venv/bin/activate                                                                                     16:21:54
pip install fastapi "uvicorn[standard]"  
brew install uv
uv --version
uv init
uv add fastapi "uvicorn[standard]"
uv sync
# uv sync is similar to running bundle install in Ruby on Rails.
It synchronizes your Python virtual environment with the dependencies declared in pyproject.toml and uv.lock.
What happens when you execute uv sync?
1. Reads pyproject.toml – Checks which packages your project needs.
2. Reads uv.lock – Checks the exact versions of packages to install.
3. Creates .venv/ – Creates a virtual environment if it doesn't exist.
4. Installs packages – Installs the required dependencies.
5. Synchronizes dependencies – Removes packages that aren't required by the project.

## uv add → Add a package.
## uv sync → Install and synchronize packages.
## uv run → Execute commands inside your project's environment.

uv run uvicorn app.main:app --reload  

# app.main → Refers to the main.py file inside the app/ directory.
# app → Refers to the FastAPI instance (app = FastAPI()) defined inside main.py.

uv run python app/main.py

# Runs the Python file directly and executes the main() function, but does not start the FastAPI server.