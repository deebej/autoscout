#!/bin/bash

echo "Setting up environment for AutoScout project..."

# Check if Homebrew is installed
if ! command -v brew &> /dev/null; then
    echo "Homebrew not found. Installing Homebrew..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
else
    echo "Homebrew already installed. Updating..."
    brew update
fi

# Install Python 3.9
echo "Installing Python 3.9..."
brew install python@3.9

# Install Node.js 16 (LTS)
echo "Installing Node.js 16..."
brew install node@16

# Add Node.js 16 to PATH
echo "Adding Node.js 16 to PATH..."
echo 'export PATH="/usr/local/opt/node@16/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc

# Setup Backend
echo "Setting up backend..."
cd "$(dirname "$0")/backend"
python3.9 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Setup Frontend
echo "Setting up frontend..."
cd "$(dirname "$0")/frontend"
npm install

echo "Environment setup complete!"
echo "To start the backend server: cd backend && source venv/bin/activate && uvicorn app.main:app --reload"
echo "To start the frontend server: cd frontend && npm run dev"