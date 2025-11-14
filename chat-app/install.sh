#!/bin/bash

echo "=================================="
echo "Chat App - Installation Script"
echo "=================================="
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python
echo -e "${YELLOW}Checking Python installation...${NC}"
if command -v python3 &> /dev/null; then
    PYTHON_CMD=python3
    echo -e "${GREEN}✓ Python3 found${NC}"
elif command -v python &> /dev/null; then
    PYTHON_CMD=python
    echo -e "${GREEN}✓ Python found${NC}"
else
    echo -e "${RED}✗ Python not found. Please install Python 3.8+${NC}"
    exit 1
fi

# Check pip
echo -e "${YELLOW}Checking pip installation...${NC}"
if command -v pip3 &> /dev/null; then
    PIP_CMD=pip3
    echo -e "${GREEN}✓ pip3 found${NC}"
elif command -v pip &> /dev/null; then
    PIP_CMD=pip
    echo -e "${GREEN}✓ pip found${NC}"
else
    echo -e "${RED}✗ pip not found. Please install pip${NC}"
    exit 1
fi

# Create directories
echo -e "${YELLOW}Creating directory structure...${NC}"
mkdir -p models routes static/css static/js static/images static/uploads templates
echo -e "${GREEN}✓ Directories created${NC}"

# Create __init__.py files
echo -e "${YELLOW}Creating package files...${NC}"
touch models/__init__.py
touch routes/__init__.py
echo -e "${GREEN}✓ Package files created${NC}"

# Create virtual environment
echo -e "${YELLOW}Creating virtual environment...${NC}"
$PYTHON_CMD -m venv venv
echo -e "${GREEN}✓ Virtual environment created${NC}"

# Activate virtual environment
echo -e "${YELLOW}Activating virtual environment...${NC}"
source venv/bin/activate
echo -e "${GREEN}✓ Virtual environment activated${NC}"

# Install dependencies
echo -e "${YELLOW}Installing dependencies...${NC}"
$PIP_CMD install -r requirements.txt
echo -e "${GREEN}✓ Dependencies installed${NC}"

# Check for default avatar
echo -e "${YELLOW}Checking for default avatar...${NC}"
if [ ! -f "static/images/default-avatar.png" ]; then
    echo -e "${YELLOW}⚠ Warning: default-avatar.png not found${NC}"
    echo -e "${YELLOW}  Please add a PNG image to static/images/default-avatar.png${NC}"
else
    echo -e "${GREEN}✓ Default avatar found${NC}"
fi

echo ""
echo -e "${GREEN}=================================="
echo "Installation Complete!"
echo "==================================${NC}"
echo ""
echo "Next steps:"
echo "1. Activate virtual environment: source venv/bin/activate"
echo "2. Add default-avatar.png to static/images/ (if not done)"
echo "3. Run the app: python app.py"
echo "4. Open http://localhost:5000"
echo ""
echo -e "${YELLOW}Happy coding! 🚀${NC}"