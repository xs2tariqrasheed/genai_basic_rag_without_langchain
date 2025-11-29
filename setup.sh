#!/bin/bash

echo "Setting up RAG Chat App..."

# Backend setup
echo "Setting up backend..."
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Frontend setup
echo "Setting up frontend..."
cd client
npm install
cd ..

echo "Setup complete!"
echo ""
echo "To start the backend:"
echo "  source venv/bin/activate"
echo "  python main.py"
echo ""
echo "To start the frontend (in a new terminal):"
echo "  cd client"
echo "  npm run dev"
echo ""
echo "Optional: Create a .env file with your OPENAI_API_KEY for better responses"

